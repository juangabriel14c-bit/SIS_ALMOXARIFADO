from django.conf import settings
from django.db import models

class Sector(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.nome

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    setor = models.ForeignKey(Sector, on_delete=models.PROTECT, related_name="usuarios")
    is_manager = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.setor}"
