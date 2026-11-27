from django.urls import path
from . import views
urlpatterns = [
    path("", views.my_requests, name="meus_pedidos"),
    path("novo/", views.request_create, name="pedido_novo"),
    path("gerencia/", views.manager_requests, name="analise_pedidos"),
    path("gerencia/<int:pk>/decidir/", views.decide_request, name="decidir_pedido"),
]
