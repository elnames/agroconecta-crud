from django import forms
from .models import Lote, Producto, Productor


class LoteForm(forms.ModelForm):
    class Meta:
        model = Lote
        # el estado no va en el formulario, lo cambia el administrador al validar
        fields = ['producto', 'productor', 'cantidad', 'calidad', 'fecha_cosecha',
                  'foto', 'latitud', 'longitud', 'observaciones']
        widgets = {
            'fecha_cosecha': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['name', 'unidad', 'precio_referencia']


class ProductorForm(forms.ModelForm):
    class Meta:
        model = Productor
        fields = ['name', 'rut', 'telefono', 'comuna']


class LoginForm(forms.Form):
    username = forms.CharField(label='Usuario')
    password = forms.CharField(widget=forms.PasswordInput, label='Contraseña')
