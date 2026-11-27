import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("accounts", "0001_initial"),
        ("inventory", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(name="MaterialRequest", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("quantidade", models.PositiveIntegerField()),
            ("justificativa", models.TextField()),
            ("criado_em", models.DateTimeField(auto_now_add=True)),
            ("status", models.CharField(choices=[("PENDENTE", "Pendente"), ("ATENDIDO", "Atendido"), ("RECUSADO", "Recusado")], default="PENDENTE", max_length=10)),
            ("decidido_em", models.DateTimeField(blank=True, null=True)),
            ("motivo_recusa", models.TextField(blank=True)),
            ("decisor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="pedidos_decididos", to=settings.AUTH_USER_MODEL)),
            ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="pedidos", to="inventory.material")),
            ("setor", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="pedidos", to="accounts.sector")),
            ("solicitante", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="pedidos", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ["-criado_em"]}),
    ]
