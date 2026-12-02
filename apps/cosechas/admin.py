from django.contrib import admin
from .models import Lote, Producto, Productor


@admin.register(Producto, Productor)
class BaseAdminRegister(admin.ModelAdmin):  # igual que en el ejemplo
    pass


@admin.register(Lote)
class LoteAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'producto', 'productor', 'cantidad', 'calidad', 'fecha_cosecha', 'estado')
    list_filter = ('estado', 'calidad', 'producto')
