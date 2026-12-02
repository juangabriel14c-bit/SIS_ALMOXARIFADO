from django import forms
from django.core.exceptions import ValidationError
from inventory.models import Material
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
        self.fields["material"].queryset = Material.objects.filter(
            ativo=True
        ).order_by("nome")
        self.fields["material"].label = "Material desejado"
        self.fields["quantidade"].label = "Quantidade desejada"
        self.fields["justificativa"].label = "Justificativa"

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]
        if quantidade <= 0:
            raise ValidationError("A quantidade deve ser maior que zero.")
        return quantidade

    def clean(self):
        dados = super().clean()
        material = dados.get("material")
        quantidade = dados.get("quantidade")

        if material and quantidade is not None:
            saldo = material.saldo
            if quantidade > saldo:
                self.add_error(
                    "quantidade",
                    f"Quantidade indisponível. Existem apenas "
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
    