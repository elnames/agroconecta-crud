# API JSON de solo lectura para la futura app movil.
# Es la base de la propuesta de mejora: la app consume estos datos
# y el registro de lotes se agrega despues con Django REST Framework.
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Lote, Producto


@require_GET
def productos(request):
    # catalogo publico con el stock calculado solo con lotes validados
    data = []
    qs = Producto.objects.annotate(
        stock=Sum('lotes__cantidad', filter=Q(lotes__estado=Lote.VALIDADO)))
    for p in qs:
        data.append({
            'id': p.id,
            'nombre': p.name,
            'unidad': p.unidad,
            'precio_referencia': p.precio_referencia,
            'stock': float(p.stock or 0),
        })
    return JsonResponse({'productos': data})


@login_required
@require_GET
def lotes(request):
    qs = Lote.objects.select_related('producto', 'productor')
    estado = request.GET.get('estado')
    if estado:
        qs = qs.filter(estado=estado)
    data = []
    for l in qs:
        data.append({
            'id': l.id,
            'codigo': l.codigo,
            'producto': l.producto.name,
            'productor': l.productor.name,
            'cantidad': float(l.cantidad),
            'calidad': l.calidad,
            'fecha_cosecha': l.fecha_cosecha.isoformat(),
            'latitud': float(l.latitud) if l.latitud is not None else None,
            'longitud': float(l.longitud) if l.longitud is not None else None,
            'estado': l.estado,
            'foto': request.build_absolute_uri(l.foto.url) if l.foto else None,
        })
    return JsonResponse({'lotes': data})
