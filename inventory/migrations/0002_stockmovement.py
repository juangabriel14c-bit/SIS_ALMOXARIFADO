import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ("inventory", "0001_initial"),
        ("requests_app", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(name="StockMovement", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("quantidade", models.PositiveIntegerField()),
            ("data", models.DateTimeField(auto_now_add=True)),
            ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="movimentacoes", to="inventory.material")),
            ("pedido", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="saida", to="requests_app.materialrequest")),
            ("responsavel", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="saidas_registradas", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ["-data"]}),
    ]
