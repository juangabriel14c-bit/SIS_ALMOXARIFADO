from django.db import migrations

def criar_setores(apps, schema_editor):
    Sector = apps.get_model("accounts", "Sector")
    banco = schema_editor.connection.alias

    nomes = [
        "Almoxarifado",
        "Coordenação de Informática",
        "Laboratório de Ciências",
    ]

    for nome in nomes:
        Sector.objects.using(banco).get_or_create(nome=nome)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            criar_setores,
            migrations.RunPython.noop
        ),
    ]
