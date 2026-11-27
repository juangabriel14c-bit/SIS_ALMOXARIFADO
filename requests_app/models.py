from django.conf import settings
from django.db import models
from inventory.models import Material

class MaterialRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDENTE", "Pendente"
        APPROVED = "ATENDIDO", "Atendido"
        REJECTED = "RECUSADO", "Recusado"
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="pedidos")
    solicitante = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="pedidos")
    setor = models.ForeignKey("accounts.Sector", on_delete=models.PROTECT, related_name="pedidos")
    quantidade = models.PositiveIntegerField()
    justificativa = models.TextField()
    criado_em = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    decisor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="pedidos_decididos")
    decidido_em = models.DateTimeField(null=True, blank=True)
    motivo_recusa = models.TextField(blank=True)
    class Meta:
        ordering = ["-criado_em"]
    def __str__(self):
        return f"Pedido #{self.pk} — {self.material}"
