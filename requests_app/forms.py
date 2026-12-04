from django import forms
from django.core.exceptions import ValidationError
from django.db.models import OuterRef, Subquery, Sum, IntegerField, Value, F
from django.db.models.functions import Coalesce

from inventory.models import Material, StockEntry, StockMovement
from .models import MaterialRequest


class RequestForm(forms.ModelForm):
    class Meta:
        model = MaterialRequest
        fields = ["material", "quantidade", "justificativa"]
        widgets = {
            "quantidade": forms.NumberInput(attrs={
                "min": 1,
                "step": 1,
                "placeholder": "Informe a quantidade"
            }),
            "justificativa": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Soma as entradas de cada material
        entradas = (
            StockEntry.objects
            .filter(material_id=OuterRef("pk"))
            .order_by()
            .values("material_id")
            .annotate(total=Sum("quantidade"))
            .values("total")[:1]
        )

        # Soma as saidas de cada material
        saidas = (
            StockMovement.objects
            .filter(material_id=OuterRef("pk"))
            .order_by()
            .values("material_id")
            .annotate(total=Sum("quantidade"))
            .values("total")[:1]
        )

        # Calcula o saldo diretamente na consulta ao banco
        materiais_disponiveis = (
            Material.objects
            .filter(ativo=True)
            .annotate(
                total_entradas=Coalesce(
                    Subquery(entradas, output_field=IntegerField()),
                    Value(0)
                ),
                total_saidas=Coalesce(
                    Subquery(saidas, output_field=IntegerField()),
                    Value(0)
                )
            )
            .annotate(
                saldo_calculado=F("total_entradas") - F("total_saidas")
            )
            .filter(saldo_calculado__gt=0)
            .order_by("nome")
        )

        self.fields["material"].queryset = materiais_disponiveis
        self.fields["material"].label = "Material desejado"
        self.fields["quantidade"].label = "Quantidade desejada"
        self.fields["justificativa"].label = "Justificativa"

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]

        if quantidade <= 0:
            raise ValidationError(
                "A quantidade deve ser maior que zero."
            )

        return quantidade

    def clean(self):
        dados = super().clean()
        material = dados.get("material")
        quantidade = dados.get("quantidade")

        if material and quantidade is not None:
            saldo = material.saldo

            if saldo <= 0:
                self.add_error(
                    "material",
                    "Este material esta sem estoque."
                )
            elif quantidade > saldo:
                self.add_error(
                    "quantidade",
                    f"Quantidade indisponivel. Existem apenas "
                    f"{saldo} {material.unidade} no estoque."
                )

        return dados


class DecisionForm(forms.Form):
    acao = forms.ChoiceField(choices=[
        ("atender", "Atender"),
        ("recusar", "Recusar"),
    ])

    motivo = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            "rows": 2,
            "placeholder": "Informe o motivo, se recusar."
        })
    )

    def clean(self):
        dados = super().clean()

        if dados.get("acao") == "recusar" and not dados.get("motivo", "").strip():
            self.add_error("motivo", "Informe o motivo da recusa.")

        return dados