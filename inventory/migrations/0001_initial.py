import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Material", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("codigo", models.CharField(max_length=30, unique=True)),
            ("nome", models.CharField(max_length=140)),
            ("categoria", models.CharField(max_length=80)),
            ("unidade", models.CharField(max_length=30)),
            ("ativo", models.BooleanField(default=True)),
        ]),
        migrations.CreateModel(name="StockEntry", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("quantidade", models.PositiveIntegerField()),
            ("data", models.DateTimeField(auto_now_add=True)),
            ("observacao", models.CharField(blank=True, max_length=250)),
            ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="entradas", to="inventory.material")),
            ("responsavel", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="entradas_registradas", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ["-data"]}),
    ]
