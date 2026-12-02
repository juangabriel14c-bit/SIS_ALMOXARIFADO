from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.shortcuts import render, redirect

from .models import Profile, Sector

User = get_user_model()


class CadastroUsuarioForm(UserCreationForm):
    first_name = forms.CharField(
        label="Nome",
        max_length=150,
        required=True
    )

    last_name = forms.CharField(
        label="Sobrenome",
        max_length=150,
        required=False
    )

    setor = forms.ModelChoiceField(
        queryset=Sector.objects.all().order_by("nome"),
        label="Setor"
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "setor")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Nome de usuario"
        self.fields["username"].help_text = ""
        self.fields["password1"].label = "Senha"
        self.fields["password2"].label = "Confirmar senha"

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = False
        user.is_superuser = False

        if commit:
            with transaction.atomic():
                user.save()
                Profile.objects.create(
                    user=user,
                    setor=self.cleaned_data["setor"],
                    is_manager=False
                )

        return user


def cadastro(request):
    form = CadastroUsuarioForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        if not Sector.objects.exists():
            messages.error(request, "Nao existem setores cadastrados.")
        else:
            form.save()
            messages.success(
                request,
                "Cadastro realizado com sucesso! Entre com sua conta."
            )
            return redirect("login")

    return render(request, "accounts/cadastro.html", {
        "form": form,
        "sem_setores": not Sector.objects.exists()
    })
