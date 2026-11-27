from django.contrib import admin
from .models import MaterialRequest
@admin.register(MaterialRequest)
class RequestAdmin(admin.ModelAdmin):
    list_display = ("id", "material", "solicitante", "setor", "quantidade", "status", "criado_em")
    list_filter = ("status", "setor")
    search_fields = ("solicitante__username", "material__nome", "material__codigo")
