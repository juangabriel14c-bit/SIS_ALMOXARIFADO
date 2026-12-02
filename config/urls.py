from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from inventory import views as inventory_views
from inventory import history_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(
        template_name="registration/login.html"
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("conta/", include("accounts.urls")),
    path("historico/", history_views.historico, name="historico"),
    path("", inventory_views.catalog, name="catalogo"),
    path("gerencia/", include("inventory.urls")),
    path("pedidos/", include("requests_app.urls")),
]

