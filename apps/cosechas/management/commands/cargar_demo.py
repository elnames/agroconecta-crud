# comando para cargar datos de prueba
# uso: python manage.py cargar_demo
import io
import random
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image

from apps.cosechas.models import Lote, Producto, Productor


def crear_foto(color):
    # no teniamos fotos reales asi que se genera una imagen de un color
    img = Image.new('RGB', (640, 400), color)
    buffer = io.BytesIO()
    img.save(buffer, 'JPEG')
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = 'Carga usuarios y datos de ejemplo'

    def handle(self, *args, **options):
        # usuarios
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'agro2026')
        if not User.objects.filter(username='productor').exists():
            User.objects.create_user('productor', password='cosecha2026')

        if Lote.objects.exists():
            self.asociar_usuario()
            print('Ya hay datos cargados')
            return

        # productos
        tomate = Producto.objects.create(name='Tomate limachino', unidad='caja', precio_referencia=9500)
        lechuga = Producto.objects.create(name='Lechuga costina', unidad='unidad', precio_referencia=650)
        palta = Producto.objects.create(name='Palta Hass', unidad='kg', precio_referencia=3200)
        choclo = Producto.objects.create(name='Choclo', unidad='saco', precio_referencia=14000)
        frutilla = Producto.objects.create(name='Frutilla', unidad='kg', precio_referencia=2800)
        productos = [tomate, lechuga, palta, choclo, frutilla]
        colores = [(205, 55, 45), (110, 170, 70), (70, 100, 45), (230, 200, 70), (220, 40, 70)]

        # productores
        maria = Productor.objects.create(name='María Soto', rut='12.345.678-5', comuna='Quillota', telefono='+56 9 8765 4321')
        juan = Productor.objects.create(name='Juan Pérez', rut='9.876.543-3', comuna='Limache', telefono='+56 9 1234 5678')
        rosa = Productor.objects.create(name='Rosa Contreras', rut='15.222.333-K', comuna='La Cruz')
        productores = [maria, juan, rosa]

        # 9 lotes: 5 validados, 3 pendientes y 1 rechazado
        estados = ['validado', 'validado', 'validado', 'validado', 'validado',
                   'pendiente', 'pendiente', 'pendiente', 'rechazado']
        for i in range(9):
            lote = Lote()
            lote.producto = productos[i % 5]
            lote.productor = productores[i % 3]
            lote.cantidad = random.randint(10, 120)
            lote.calidad = random.choice(['primera', 'segunda'])
            lote.fecha_cosecha = date.today() - timedelta(days=i)
            # coordenadas cerca de Quillota
            lote.latitud = round(-32.88 + random.random() / 10, 6)
            lote.longitud = round(-71.25 + random.random() / 10, 6)
            lote.estado = estados[i]
            if estados[i] == 'rechazado':
                lote.calidad = 'descarte'
                lote.observaciones = 'Fruta con daño por granizo'
            lote.foto.save('lote_demo_' + str(i + 1) + '.jpg', crear_foto(colores[i % 5]), save=False)
            lote.save()

        self.asociar_usuario()
        print('Listo. Usuarios: admin/agro2026 y productor/cosecha2026')

    def asociar_usuario(self):
        # el usuario productor entra a la app movil como Juan Pérez
        juan = Productor.objects.filter(name='Juan Pérez').first()
        user = User.objects.filter(username='productor').first()
        if juan and user and juan.usuario_id is None:
            juan.usuario = user
            juan.save()
