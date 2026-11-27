from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from .models import Material, StockEntry
from .forms import MaterialForm, MaterialEditForm, StockEntryForm


def is_manager(user):
    return (
        user.is_authenticated
        and hasattr(user, "profile")
        and user.profile.is_manager
    )


def manager_required(view):
    from functools import wraps

    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_manager(request.user):
            raise PermissionDenied("Acesso exclusivo da gerência.")
        return view(request, *args, **kwargs)

    return wrapper


@login_required
def catalog(request):
    termo = request.GET.get("q", "").strip()
    materiais = Material.objects.filter(ativo=True)

    if termo:
        materiais = materiais.filter(
            Q(nome__icontains=termo) |
            Q(codigo__icontains=termo)
        )

    return render(request, "inventory/catalog.html", {
        "materiais": materiais,
        "termo": termo
    })


@manager_required
def material_list(request):
    return render(request, "inventory/material_list.html", {
        "materiais": Material.objects.all()
    })


@manager_required
def material_create(request):
    form = MaterialForm(request.POST or None)

    if form.is_valid():
        quantidade = form.cleaned_data.get("quantidade_inicial") or 0

        with transaction.atomic():
            material = form.save()

            if quantidade > 0:
                StockEntry.objects.create(
                    material=material,
                    quantidade=quantidade,
                    responsavel=request.user,
                    observacao="Estoque inicial do cadastro"
                )

        messages.success(
            request,
            f"Material cadastrado! Estoque inicial: "
            f"{quantidade} {material.unidade}."
        )

        return redirect("materiais")

    return render(request, "form.html", {
        "form": form,
        "titulo": "Cadastrar material"
    })


@manager_required
def material_edit(request, pk):
    material = get_object_or_404(Material, pk=pk)

    form = MaterialEditForm(
        request.POST or None,
        instance=material
    )

    if form.is_valid():
        form.save()

        messages.success(
            request,
            "Material atualizado com sucesso."
        )

        return redirect("materiais")

    return render(request, "form.html", {
        "form": form,
        "titulo": "Editar material"
    })


@manager_required
def entry_create(request):
    form = StockEntryForm(request.POST or None)

    if form.is_valid():
        with transaction.atomic():
            entry = form.save(commit=False)
            entry.responsavel = request.user
            entry.save()

        messages.success(
            request,
            "Entrada registrada e saldo atualizado."
        )

        return redirect("catalogo")

    return render(request, "form.html", {
        "form": form,
        "titulo": "Registrar entrada"
    })
