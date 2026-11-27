from django.contrib import admin
from .models import Material, StockEntry, StockMovement
@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nome", "categoria", "unidade", "ativo")
    search_fields = ("codigo", "nome")
admin.site.register(StockEntry)
admin.site.register(StockMovement)
