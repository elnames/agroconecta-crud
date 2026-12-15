from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse_lazy


class BaseName(models.Model):
    # este viene del crud original, lo dejamos para productor y producto
    name = models.CharField(max_length=150, verbose_name='Nombre')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Creado')
    updated = models.DateTimeField(auto_now=True, verbose_name='Actualizado')

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class Productor(BaseName):
    rut = models.CharField(max_length=12, unique=True, verbose_name='RUT')
    telefono = models.CharField(max_length=20, blank=True, verbose_name='Teléfono')
    comuna = models.CharField(max_length=80, verbose_name='Comuna')
    # sumativa 4: el usuario con el que el productor entra a la app movil
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='productor',
                                   verbose_name='Usuario de la app')

    class Meta:
        verbose_name = 'Productor'
        verbose_name_plural = 'Productores'
        ordering = ['name']


class Producto(BaseName):
    # antes era Categories
    UNIDADES = [('kg', 'Kilogramo'), ('caja', 'Caja'), ('unidad', 'Unidad'), ('saco', 'Saco')]
    unidad = models.CharField(max_length=10, choices=UNIDADES, default='kg', verbose_name='Unidad de medida')
    precio_referencia = models.PositiveIntegerField(verbose_name='Precio de referencia (CLP por unidad)')

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['name']


class Lote(models.Model):
    # antes era Movies
    CALIDADES = [('primera', 'Primera'), ('segunda', 'Segunda'), ('descarte', 'Descarte')]
    PENDIENTE = 'pendiente'
    VALIDADO = 'validado'
    RECHAZADO = 'rechazado'
    ESTADOS = [
        (PENDIENTE, 'Pendiente'),
        (VALIDADO, 'Validado'),
        (RECHAZADO, 'Rechazado'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='lotes', verbose_name='Producto')
    productor = models.ForeignKey(Productor, on_delete=models.PROTECT, related_name='lotes', verbose_name='Productor')
    cantidad = models.DecimalField(max_digits=10, decimal_places=2,
                                   validators=[MinValueValidator(0.01)], verbose_name='Cantidad')
    calidad = models.CharField(max_length=10, choices=CALIDADES, default='primera', verbose_name='Calidad')
    fecha_cosecha = models.DateField(verbose_name='Fecha de cosecha')
    foto = models.ImageField(upload_to='lotes', verbose_name='Foto del lote')
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True,
                                  validators=[MinValueValidator(-90), MaxValueValidator(90)], verbose_name='Latitud')
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True,
                                   validators=[MinValueValidator(-180), MaxValueValidator(180)], verbose_name='Longitud')
    observaciones = models.CharField(max_length=256, blank=True, verbose_name='Observaciones')
    estado = models.CharField(max_length=10, choices=ESTADOS, default=PENDIENTE, verbose_name='Estado')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Registrado')
    updated = models.DateTimeField(auto_now=True, verbose_name='Actualizado')

    class Meta:
        verbose_name = 'Lote de cosecha'
        verbose_name_plural = 'Lotes de cosecha'
        ordering = ['-fecha_cosecha', '-id']

    def __str__(self):
        return 'Lote ' + self.codigo + ' - ' + str(self.producto)

    @property
    def codigo(self):
        # ej: L-00012
        return 'L-' + str(self.pk).zfill(5)

    @property
    def tiene_ubicacion(self):
        if self.latitud is None or self.longitud is None:
            return False
        return True

    def get_detail_url(self):
        return reverse_lazy('cosechas:lote-detail', kwargs={'pk': self.pk})

    def get_edit_url(self):
        return reverse_lazy('cosechas:lote-edit', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse_lazy('cosechas:lote-delete', kwargs={'pk': self.pk})
