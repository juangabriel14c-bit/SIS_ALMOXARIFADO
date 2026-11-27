from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Sector, Profile
from inventory.models import Material

class Command(BaseCommand):
    help = "Cria contas e dados fictícios para a demonstração."
    def handle(self, *args, **options):
        setores = {}
        for nome in ["Almoxarifado", "Coordenação de Informática", "Laboratório de Ciências"]:
            setores[nome], _ = Sector.objects.get_or_create(nome=nome)
        contas = [
            ("gerencia", "Gerência", "Almoxarifado", True),
            ("ana", "Ana Solicitante", "Coordenação de Informática", False),
            ("bruno", "Bruno Solicitante", "Laboratório de Ciências", False),
        ]
        for username, nome, setor, manager in contas:
            user, created = User.objects.get_or_create(username=username, defaults={"first_name": nome})
            user.first_name = nome
            user.set_password("123456")
            user.is_staff = manager
            user.is_superuser = False
            user.save()
            Profile.objects.update_or_create(user=user, defaults={"setor": setores[setor], "is_manager": manager})
        Material.objects.get_or_create(codigo="CAN-001", defaults={
            "nome": "Caneta azul", "categoria": "Papelaria", "unidade": "unidade"
        })
        Material.objects.get_or_create(codigo="PAP-A4", defaults={
            "nome": "Resma de papel A4", "categoria": "Papelaria", "unidade": "resma"
        })
        self.stdout.write(self.style.SUCCESS("Dados fictícios criados/atualizados. Senha: IfpiDemo2026!"))
