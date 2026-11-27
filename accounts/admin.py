from django.contrib import admin
from .models import Sector, Profile
admin.site.register(Sector)
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "setor", "is_manager")
    list_filter = ("setor", "is_manager")
