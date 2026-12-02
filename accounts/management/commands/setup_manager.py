import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from accounts.models import Profile, Sector


class Command(BaseCommand):
    help = "Cria ou atualiza a conta de gerencia do sistema."

    def handle(self, *args, **options):
        username = os.environ.get("MANAGER_USERNAME", "adm").strip()
        password = os.environ.get("MANAGER_PASSWORD", "")

        if not username:
            raise CommandError("MANAGER_USERNAME nao foi configurado.")

        if len(password) < 12:
            raise CommandError(
                "Configure MANAGER_PASSWORD com pelo menos 12 caracteres."
            )

        setor, _ = Sector.objects.get_or_create(
            nome="Almoxarifado"
        )

        User = get_user_model()

        user, created = User.objects.get_or_create(
            username=username
        )

        user.is_active = True
        user.set_password(password)
        user.save()

        Profile.objects.update_or_create(
            user=user,
            defaults={
                "setor": setor,
                "is_manager": True,
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS("Conta de gerencia criada!")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("Conta de gerencia atualizada!")
            )

        self.stdout.write("Usuario: " + username)