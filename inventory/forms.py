from django import forms
from .models import Material, StockEntry

UNIDADE_CHOICES = [
    ("unidade", "Unidade"),
    ("resma", "Resma"),
    ("caixa", "Caixa"),
    ("pacote", "Pacote"),
    ("rolo", "Rolo"),
    ("litro", "Litro"),
    ("kg", "Quilograma (kg)"),
    ("metro", "Metro"),
    ("par", "Par"),
    ("frasco", "Frasco"),
    ("fardo", "Fardo"),
    ("saco", "Saco"),
    ("kit", "Kit"),
    ("folha", "Folha"),
]

class MaterialForm(forms.ModelForm):
    unidade = forms.ChoiceField(
        choices=UNIDADE_CHOICES,
        label="Unidade de medida"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["quantidade_inicial"] = forms.IntegerField(
            required=False,
            initial=0,
            min_value=0,
            label="Quantidade inicial em estoque",
            help_text="Informe a quantidade inicial disponível."
        )

        self.order_fields([
            "codigo", "nome", "categoria",
            "unidade", "quantidade_inicial", "ativo"
        ])

    class Meta:
        model = Material
        fields = ["codigo", "nome", "categoria", "unidade", "ativo"]


class MaterialEditForm(forms.ModelForm):
    unidade = forms.ChoiceField(
        choices=UNIDADE_CHOICES,
        label="Unidade de medida"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        atual = self.instance.unidade
        if atual and atual not in dict(UNIDADE_CHOICES):
            self.fields["unidade"].choices = (
                [(atual, atual)] + UNIDADE_CHOICES
            )

    class Meta:
        model = Material
        fields = ["codigo", "nome", "categoria", "unidade", "ativo"]


class StockEntryForm(forms.ModelForm):
    class Meta:
        model = StockEntry
        fields = ["material", "quantidade", "observacao"]

    def clean_quantidade(self):
        quantidade = self.cleaned_data["quantidade"]

        if quantidade <= 0:
            raise forms.ValidationError(
                "A quantidade deve ser maior que zero."
            )

        return quantidade
