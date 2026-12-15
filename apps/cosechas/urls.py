from django.urls import include, path

from . import api, views

app_name = 'cosechas'

lote_patterns = [
    path('', views.LoteList.as_view(), name='home'),
    path('crear/', views.LoteCreate.as_view(), name='lote-create'),
    path('<int:pk>/', views.LoteDetail.as_view(), name='lote-detail'),
    path('<int:pk>/editar/', views.LoteUpdate.as_view(), name='lote-edit'),
    path('<int:pk>/eliminar/', views.LoteDelete.as_view(), name='lote-delete'),
    path('<int:pk>/estado/<str:estado>/', views.lote_validar, name='lote-validar'),
]

producto_patterns = [
    path('', views.ProductoList.as_view(), name='producto-list'),
    path('crear/', views.ProductoCreate.as_view(), name='producto-create'),
    path('<int:pk>/editar/', views.ProductoUpdate.as_view(), name='producto-edit'),
    path('<int:pk>/eliminar/', views.ProductoDelete.as_view(), name='producto-delete'),
]

productor_patterns = [
    path('', views.ProductorList.as_view(), name='productor-list'),
    path('crear/', views.ProductorCreate.as_view(), name='productor-create'),
    path('<int:pk>/editar/', views.ProductorUpdate.as_view(), name='productor-edit'),
    path('<int:pk>/eliminar/', views.ProductorDelete.as_view(), name='productor-delete'),
]

urlpatterns = [
    path('', views.log_in, name='log-in'),
    path('salir/', views.log_out, name='log-out'),
    path('lotes/', include(lote_patterns)),
    path('productos/', include(producto_patterns)),
    path('productores/', include(productor_patterns)),
    # API JSON de solo lectura, primer paso para la app movil (propuesta semana 8)
    path('api/productos/', api.productos, name='api-productos'),
    path('api/token/', api.token, name='api-token'),
    path('api/yo/', api.yo, name='api-yo'),
    path('api/lotes/', api.LoteList.as_view(), name='api-lotes'),
    path('api/lotes/<int:pk>/', api.LoteDetalle.as_view(), name='api-lote'),
    path('api/mis-lotes/', api.MisLotes.as_view(), name='api-mis-lotes'),
]
