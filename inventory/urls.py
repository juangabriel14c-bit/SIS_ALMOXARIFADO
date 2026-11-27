from django.urls import path
from . import views
urlpatterns = [
    path("materiais/", views.material_list, name="materiais"),
    path("materiais/novo/", views.material_create, name="material_novo"),
    path("materiais/<int:pk>/editar/", views.material_edit, name="material_editar"),
    path("entradas/nova/", views.entry_create, name="entrada_nova"),
]
