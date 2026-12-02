from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, ProtectedError, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import LoginForm, LoteForm, ProductoForm, ProductorForm
from .models import Lote, Producto, Productor


# login y logout quedan como funciones, igual que en el ejemplo

def log_in(request):
    if request.user.is_authenticated:
        return redirect('cosechas:home')
    form = LoginForm(request.POST or None)
    context = {'message': None, 'form': form, 'boton': 'Ingresar'}
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, **form.cleaned_data)
        if user is not None and user.is_active:
            login(request, user)
            return redirect('cosechas:home')
        context['message'] = 'Usuario o contraseña incorrecta'
    return render(request, 'cosechas/login.html', context)


@login_required
def log_out(request):
    logout(request)
    return redirect('cosechas:log-in')


# mixins para no repetir lo mismo en los 3 crud

class CrudMixin(LoginRequiredMixin, SuccessMessageMixin):
    titulo = ''

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = self.titulo
        ctx['volver'] = self.success_url
        return ctx


class FormMixin(CrudMixin):
    template_name = 'cosechas/form.html'
    boton = 'Guardar'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['boton'] = self.boton
        return ctx


class ProtectedDeleteMixin(CrudMixin):
    template_name = 'cosechas/confirmar_eliminar.html'

    def form_valid(self, form):
        nombre = str(self.object)
        try:
            self.object.delete()
            messages.success(self.request, nombre + ' eliminado.')
        except ProtectedError:
            # salta por el on_delete=PROTECT del modelo
            messages.error(self.request, 'No se puede eliminar ' + nombre + ' porque tiene lotes de cosecha asociados.')
        return redirect(self.success_url)


# ----- Lotes (antes Peliculas) -----

class LoteList(LoginRequiredMixin, ListView):
    template_name = 'cosechas/lote_list.html'
    context_object_name = 'lotes'
    paginate_by = 10

    def get_queryset(self):
        qs = Lote.objects.select_related('producto', 'productor')
        estado = self.request.GET.get('estado')
        q = self.request.GET.get('q', '').strip()
        if estado:
            qs = qs.filter(estado=estado)
        if q:
            qs = qs.filter(Q(producto__name__icontains=q) | Q(productor__name__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['estados'] = Lote.ESTADOS
        ctx['estado_actual'] = self.request.GET.get('estado', '')
        ctx['q'] = self.request.GET.get('q', '')
        ctx['pendientes'] = Lote.objects.filter(estado='pendiente').count()
        return ctx


class LoteDetail(LoginRequiredMixin, DetailView):
    model = Lote
    template_name = 'cosechas/lote_detail.html'
    context_object_name = 'lote'


class LoteCreate(FormMixin, CreateView):
    model = Lote
    form_class = LoteForm
    success_url = reverse_lazy('cosechas:home')
    titulo = 'Registrar lote de cosecha'
    success_message = 'Lote registrado. Queda pendiente de validación.'


class LoteUpdate(FormMixin, UpdateView):
    model = Lote
    form_class = LoteForm
    success_url = reverse_lazy('cosechas:home')
    titulo = 'Editar lote de cosecha'
    success_message = 'Lote actualizado.'


class LoteDelete(ProtectedDeleteMixin, DeleteView):
    model = Lote
    success_url = reverse_lazy('cosechas:home')
    titulo = 'Eliminar lote de cosecha'


@require_POST
@login_required
def lote_validar(request, pk, estado):
    # solo el admin puede validar o rechazar
    lote = get_object_or_404(Lote, pk=pk)
    if not request.user.is_staff:
        messages.error(request, 'Solo un administrador puede validar lotes.')
        return redirect('cosechas:lote-detail', pk=pk)

    if estado == 'validado' or estado == 'rechazado':
        lote.estado = estado
        lote.save()
        messages.success(request, 'El lote ' + lote.codigo + ' quedó ' + estado)
    return redirect('cosechas:lote-detail', pk=pk)


# ----- Productos (antes Categorias) -----

class ProductoList(LoginRequiredMixin, ListView):
    template_name = 'cosechas/producto_list.html'
    context_object_name = 'productos'

    def get_queryset(self):
        # el stock solo cuenta lotes validados, lo pendiente se muestra aparte
        return Producto.objects.annotate(
            stock=Sum('lotes__cantidad', filter=Q(lotes__estado='validado')),
            pendiente=Sum('lotes__cantidad', filter=Q(lotes__estado='pendiente'))
        )


class ProductoCreate(FormMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    success_url = reverse_lazy('cosechas:producto-list')
    titulo = 'Nuevo producto'
    success_message = 'Producto "%(name)s" creado.'


class ProductoUpdate(FormMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    success_url = reverse_lazy('cosechas:producto-list')
    titulo = 'Editar producto'
    success_message = 'Producto "%(name)s" actualizado.'


class ProductoDelete(ProtectedDeleteMixin, DeleteView):
    model = Producto
    success_url = reverse_lazy('cosechas:producto-list')
    titulo = 'Eliminar producto'


# ----- Productores -----

class ProductorList(LoginRequiredMixin, ListView):
    template_name = 'cosechas/productor_list.html'
    context_object_name = 'productores'

    def get_queryset(self):
        return Productor.objects.annotate(total_lotes=Count('lotes'))


class ProductorCreate(FormMixin, CreateView):
    model = Productor
    form_class = ProductorForm
    success_url = reverse_lazy('cosechas:productor-list')
    titulo = 'Nuevo productor'
    success_message = 'Productor "%(name)s" creado.'


class ProductorUpdate(FormMixin, UpdateView):
    model = Productor
    form_class = ProductorForm
    success_url = reverse_lazy('cosechas:productor-list')
    titulo = 'Editar productor'
    success_message = 'Productor "%(name)s" actualizado.'


class ProductorDelete(ProtectedDeleteMixin, DeleteView):
    model = Productor
    success_url = reverse_lazy('cosechas:productor-list')
    titulo = 'Eliminar productor'
