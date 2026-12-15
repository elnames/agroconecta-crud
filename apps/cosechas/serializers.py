# serializadores para la API que consume la app movil (sumativa 4)
from rest_framework import serializers

from .models import Lote, Producto


class ProductoSerializer(serializers.ModelSerializer):
    stock = serializers.FloatField(read_only=True)

    class Meta:
        model = Producto
        fields = ['id', 'name', 'unidad', 'precio_referencia', 'stock']


class LoteSerializer(serializers.ModelSerializer):
    codigo = serializers.CharField(read_only=True)
    producto_nombre = serializers.CharField(source='producto.name', read_only=True)
    unidad = serializers.CharField(source='producto.unidad', read_only=True)
    productor_nombre = serializers.CharField(source='productor.name', read_only=True)

    class Meta:
        model = Lote
        fields = ['id', 'codigo', 'producto', 'producto_nombre', 'unidad', 'productor_nombre',
                  'cantidad', 'calidad', 'fecha_cosecha', 'foto', 'latitud', 'longitud',
                  'observaciones', 'estado', 'created']
        # el productor sale del usuario que inicio sesion y el estado lo decide el administrador
        read_only_fields = ['estado', 'created']
