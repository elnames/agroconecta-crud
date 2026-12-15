# python manage.py test
import io
import shutil
import tempfile
from datetime import date

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Lote, Producto, Productor

MEDIA_TMP = tempfile.mkdtemp()


def imagen():
    buf = io.BytesIO()
    Image.new('RGB', (10, 10), (0, 128, 0)).save(buf, 'JPEG')
    return SimpleUploadedFile('lote.jpg', buf.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT=MEDIA_TMP)
class CrudTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_TMP, ignore_errors=True)

    def setUp(self):
        self.admin = User.objects.create_user('admin', password='x', is_staff=True)
        self.user = User.objects.create_user('prod', password='x')
        self.producto = Producto.objects.create(name='Tomate', unidad='caja', precio_referencia=9000)
        self.productor = Productor.objects.create(name='María', rut='1-9', comuna='Quillota')

    def crear_lote(self, **kw):
        datos = dict(producto=self.producto, productor=self.productor, cantidad=10,
                     fecha_cosecha=date.today(), foto=imagen())
        datos.update(kw)
        return Lote.objects.create(**datos)

    def test_requiere_login(self):
        r = self.client.get(reverse('cosechas:home'))
        self.assertRedirects(r, '/?next=/lotes/')

    def test_login(self):
        r = self.client.post(reverse('cosechas:log-in'), {'username': 'prod', 'password': 'x'})
        self.assertRedirects(r, reverse('cosechas:home'))

    def test_crear_lote_queda_pendiente(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse('cosechas:lote-create'), {
            'producto': self.producto.pk, 'productor': self.productor.pk, 'cantidad': '25.5',
            'calidad': 'primera', 'fecha_cosecha': '2026-11-09', 'foto': imagen(),
        })
        self.assertRedirects(r, reverse('cosechas:home'))
        lote = Lote.objects.get()
        self.assertEqual(lote.estado, Lote.PENDIENTE)
        self.assertEqual(str(lote.cantidad), '25.50')

    def test_cantidad_negativa_rechazada(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse('cosechas:lote-create'), {
            'producto': self.producto.pk, 'productor': self.productor.pk, 'cantidad': '-3',
            'calidad': 'primera', 'fecha_cosecha': '2026-11-09', 'foto': imagen(),
        })
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Lote.objects.exists())

    def test_listar_detalle_editar(self):
        lote = self.crear_lote()
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse('cosechas:home')), lote.codigo)
        self.assertContains(self.client.get(lote.get_detail_url()), 'María')
        r = self.client.post(lote.get_edit_url(), {
            'producto': self.producto.pk, 'productor': self.productor.pk, 'cantidad': '40',
            'calidad': 'segunda', 'fecha_cosecha': '2026-11-08',
        })
        self.assertRedirects(r, reverse('cosechas:home'))
        lote.refresh_from_db()
        self.assertEqual(lote.calidad, 'segunda')

    def test_eliminar_requiere_post(self):
        lote = self.crear_lote()
        self.client.force_login(self.user)
        self.client.get(lote.get_delete_url())
        self.assertTrue(Lote.objects.exists())  # con GET no borra, solo pregunta
        self.client.post(lote.get_delete_url())
        self.assertFalse(Lote.objects.exists())

    def test_solo_admin_valida(self):
        lote = self.crear_lote()
        url = reverse('cosechas:lote-validar', args=[lote.pk, 'validado'])
        self.client.force_login(self.user)
        self.client.post(url)
        lote.refresh_from_db()
        self.assertEqual(lote.estado, Lote.PENDIENTE)
        self.client.force_login(self.admin)
        self.client.post(url)
        lote.refresh_from_db()
        self.assertEqual(lote.estado, Lote.VALIDADO)

    def test_stock_suma_solo_validados(self):
        self.crear_lote(cantidad=10, estado=Lote.VALIDADO)
        self.crear_lote(cantidad=5, estado=Lote.PENDIENTE)
        self.client.force_login(self.user)
        r = self.client.get(reverse('cosechas:producto-list'))
        self.assertEqual(r.context['productos'][0].stock, 10)

    def test_no_borra_producto_con_lotes(self):
        self.crear_lote()
        self.client.force_login(self.user)
        r = self.client.post(reverse('cosechas:producto-delete', args=[self.producto.pk]), follow=True)
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())
        self.assertContains(r, 'tiene lotes de cosecha asociados')

    def test_crud_productor(self):
        self.client.force_login(self.user)
        self.client.post(reverse('cosechas:productor-create'),
                         {'name': 'Juan', 'rut': '2-7', 'comuna': 'Limache'})
        p = Productor.objects.get(rut='2-7')
        self.client.post(reverse('cosechas:productor-edit', args=[p.pk]),
                         {'name': 'Juan P.', 'rut': '2-7', 'comuna': 'Limache'})
        p.refresh_from_db()
        self.assertEqual(p.name, 'Juan P.')
        self.client.post(reverse('cosechas:productor-delete', args=[p.pk]))
        self.assertFalse(Productor.objects.filter(pk=p.pk).exists())


class ApiTests(TestCase):
    # pruebas de la API agregada en la sumativa 3

    def test_api_productos_publica(self):
        r = self.client.get('/api/productos/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('productos', r.json())

    def test_api_lotes_requiere_login(self):
        r = self.client.get('/api/lotes/')
        self.assertEqual(r.status_code, 401)


@override_settings(MEDIA_ROOT=MEDIA_TMP)
class AppMovilTests(TestCase):
    # pruebas de la API que usa la app movil (sumativa 4)

    def setUp(self):
        self.user = User.objects.create_user('prod', password='clave123')
        self.otro = User.objects.create_user('otro', password='clave123')
        self.producto = Producto.objects.create(name='Choclo', unidad='saco', precio_referencia=14000)
        self.juan = Productor.objects.create(name='Juan', rut='3-5', comuna='Limache', usuario=self.user)
        self.rosa = Productor.objects.create(name='Rosa', rut='4-3', comuna='La Cruz', usuario=self.otro)

    def login(self, user='prod'):
        r = self.client.post('/api/token/', {'username': user, 'password': 'clave123'})
        self.assertEqual(r.status_code, 200)
        return {'HTTP_AUTHORIZATION': 'Token ' + r.json()['token']}

    def test_token_y_datos_del_usuario(self):
        r = self.client.post('/api/token/', {'username': 'prod', 'password': 'mala'})
        self.assertEqual(r.status_code, 400)
        h = self.login()
        r = self.client.get('/api/yo/', **h)
        self.assertEqual(r.json()['productor'], 'Juan')

    def test_crear_lote_desde_la_app(self):
        h = self.login()
        r = self.client.post('/api/lotes/', {
            'producto': self.producto.pk, 'cantidad': '12', 'calidad': 'primera',
            'fecha_cosecha': date.today().isoformat(), 'foto': imagen(),
            'latitud': '-32.88', 'longitud': '-71.25', 'estado': 'validado'}, **h)
        self.assertEqual(r.status_code, 201, r.content)
        lote = Lote.objects.get()
        # queda pendiente aunque la app mande otro estado, y asociado al productor del usuario
        self.assertEqual(lote.estado, Lote.PENDIENTE)
        self.assertEqual(lote.productor, self.juan)

    def test_mis_lotes_solo_propios_y_editar_solo_pendiente(self):
        mio = Lote.objects.create(producto=self.producto, productor=self.juan, cantidad=5,
                                  fecha_cosecha=date.today(), foto=imagen(), estado=Lote.VALIDADO)
        Lote.objects.create(producto=self.producto, productor=self.rosa, cantidad=7,
                            fecha_cosecha=date.today(), foto=imagen())
        h = self.login()
        r = self.client.get('/api/mis-lotes/', **h)
        self.assertEqual([l['id'] for l in r.json()], [mio.pk])
        r = self.client.patch('/api/lotes/%d/' % mio.pk, {'cantidad': '9'},
                              content_type='application/json', **h)
        self.assertEqual(r.status_code, 403)
