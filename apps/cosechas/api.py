# API que consume la app movil.
# Sumativa 3: productos y lotes de solo lectura.
# Sumativa 4: login con token, crear lotes desde el telefono y ver solo los propios.
from django.db.models import Q, Sum
from rest_framework import generics, permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from .models import Lote, Producto
from .serializers import LoteSerializer, ProductoSerializer


def productos_con_stock():
    return Producto.objects.annotate(
        stock=Sum('lotes__cantidad', filter=Q(lotes__estado=Lote.VALIDADO)))


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def productos(request):
    # catalogo publico, el stock cuenta solo lotes validados
    data = ProductoSerializer(productos_con_stock(), many=True).data
    for p in data:
        p['stock'] = p['stock'] or 0
    return Response({'productos': data})


def datos_usuario(user):
    productor = getattr(user, 'productor', None)
    return {
        'username': user.username,
        'es_admin': user.is_staff,
        'productor': productor.name if productor else None,
    }


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def token(request):
    # la app manda usuario y clave y recibe un token para las siguientes llamadas
    ser = AuthTokenSerializer(data=request.data, context={'request': request})
    ser.is_valid(raise_exception=True)
    user = ser.validated_data['user']
    tok, _ = Token.objects.get_or_create(user=user)
    return Response({'token': tok.key, **datos_usuario(user)})


@api_view(['GET'])
def yo(request):
    return Response(datos_usuario(request.user))


class LoteList(generics.ListCreateAPIView):
    """GET: el administrador ve todos los lotes. POST: el productor registra un lote."""
    serializer_class = LoteSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        qs = Lote.objects.select_related('producto', 'productor')
        user = self.request.user
        if not user.is_staff:
            qs = qs.filter(productor__usuario=user)
        estado = self.request.query_params.get('estado')
        if estado:
            qs = qs.filter(estado=estado)
        return qs

    def perform_create(self, serializer):
        productor = getattr(self.request.user, 'productor', None)
        if productor is None:
            raise PermissionDenied('Tu usuario no está asociado a un productor.')
        serializer.save(productor=productor, estado=Lote.PENDIENTE)


class MisLotes(generics.ListAPIView):
    serializer_class = LoteSerializer

    def get_queryset(self):
        return (Lote.objects.select_related('producto', 'productor')
                .filter(productor__usuario=self.request.user))


class LoteDetalle(generics.RetrieveUpdateAPIView):
    """El productor ve sus lotes y solo puede editarlos mientras sigan pendientes."""
    serializer_class = LoteSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        qs = Lote.objects.select_related('producto', 'productor')
        if self.request.user.is_staff:
            return qs
        return qs.filter(productor__usuario=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.estado != Lote.PENDIENTE:
            raise PermissionDenied('Solo se puede editar un lote pendiente.')
        serializer.save()
