from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from accounts.models import Sector, Profile
from inventory.models import Material, StockEntry
from requests_app.models import MaterialRequest

class StockFlowTests(TestCase):
    def setUp(self):
        sector = Sector.objects.create(nome="Setor de teste")
        self.manager = User.objects.create_user("gestor", password="senha123")
        Profile.objects.create(user=self.manager, setor=sector, is_manager=True)
        self.user = User.objects.create_user("solicitante", password="senha123")
        Profile.objects.create(user=self.user, setor=sector)
        self.material = Material.objects.create(codigo="PAP", nome="Papel A4", categoria="Papel", unidade="resma")
        StockEntry.objects.create(material=self.material, quantidade=1, responsavel=self.manager)

    def test_pending_does_not_reduce_stock_and_approval_does(self):
        self.client.login(username="solicitante", password="senha123")
        response = self.client.post(reverse("pedido_novo"), {
            "material": self.material.pk, "quantidade": 1, "justificativa": "Uso no setor"
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.material.saldo, 1)
        pedido = MaterialRequest.objects.get()
        self.client.logout()
        self.client.login(username="gestor", password="senha123")
        response = self.client.post(reverse("decidir_pedido", args=[pedido.pk]), {"acao": "atender"})
        self.assertEqual(response.status_code, 302)
        self.material.refresh_from_db()
        self.assertEqual(self.material.saldo, 0)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, MaterialRequest.Status.APPROVED)
