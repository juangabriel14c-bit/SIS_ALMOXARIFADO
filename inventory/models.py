from django.conf import settings
from django.db import models
from django.db.models import Sum

class Material(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    nome = models.CharField(max_length=140)
    categoria = models.CharField(max_length=80)
    unidade = models.CharField(max_length=30)
    ativo = models.BooleanField(default=True)
    @property
    def saldo(self):
        entradas = self.entradas.aggregate(total=Sum("quantidade"))["total"] or 0
        saidas = self.movimentacoes.aggregate(total=Sum("quantidade"))["total"] or 0
        return entradas - saidas
    @property
    def disponibilidade(self):
        return "Disponível" if self.saldo > 0 else "Sem estoque"
    def __str__(self):
        return f"{self.codigo} — {self.nome}"

class StockEntry(models.Model):
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="entradas")
    quantidade = models.PositiveIntegerField()
    data = models.DateTimeField(auto_now_add=True)
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="entradas_registradas")
    observacao = models.CharField(max_length=250, blank=True)
    class Meta:
        ordering = ["-data"]

class StockMovement(models.Model):
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="movimentacoes")
    quantidade = models.PositiveIntegerField()
    data = models.DateTimeField(auto_now_add=True)
    responsavel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="saidas_registradas")
    pedido = models.OneToOneField("requests_app.MaterialRequest", on_delete=models.PROTECT, related_name="saida")
    class Meta:
        ordering = ["-data"]
