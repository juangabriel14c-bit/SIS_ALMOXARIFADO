from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from inventory.views import is_manager
from inventory.models import Material, StockMovement
from .models import MaterialRequest
from .forms import RequestForm, DecisionForm

@login_required
def my_requests(request):
    pedidos = MaterialRequest.objects.filter(
        solicitante=request.user
    ).select_related("material", "setor")
    return render(
        request, "requests_app/my_requests.html",
        {"pedidos": pedidos}
    )

@login_required
def request_create(request):
    if is_manager(request.user):
        raise PermissionDenied("A gerência não pode solicitar materiais.")

    if not hasattr(request.user, "profile"):
        raise PermissionDenied("Usuário sem setor cadastrado.")

    form = RequestForm(request.POST or None)
    materiais = Material.objects.filter(ativo=True).order_by("nome")

    if form.is_valid():
        pedido = form.save(commit=False)
        pedido.solicitante = request.user
        pedido.setor = request.user.profile.setor
        pedido.save()

        messages.success(
            request,
            "Pedido enviado! O estoque só será atualizado quando a gerência atender."
        )
        return redirect("meus_pedidos")

    return render(request, "requests_app/request_form.html", {
        "form": form,
        "titulo": "Solicitar material",
        "materiais": materiais,
    })

@login_required
def manager_requests(request):
    if not is_manager(request.user):
        raise PermissionDenied("Acesso exclusivo da gerência.")

    pedidos = MaterialRequest.objects.select_related(
        "material", "solicitante", "setor"
    ).filter(status=MaterialRequest.Status.PENDING)

    return render(
        request, "requests_app/manager_requests.html",
        {"pedidos": pedidos}
    )

@login_required
def decide_request(request, pk):
    if not is_manager(request.user):
        raise PermissionDenied("Acesso exclusivo da gerência.")

    pedido = get_object_or_404(MaterialRequest, pk=pk)

    if request.method != "POST":
        return render(request, "requests_app/decision.html", {
            "pedido": pedido,
            "form": DecisionForm(),
        })

    form = DecisionForm(request.POST)
    if not form.is_valid():
        return render(request, "requests_app/decision.html", {
            "pedido": pedido,
            "form": form,
        })

    with transaction.atomic():
        pedido = get_object_or_404(
            MaterialRequest.objects.select_for_update(),
            pk=pk
        )

        if pedido.status != MaterialRequest.Status.PENDING:
            messages.error(request, "Este pedido já foi decidido.")
            return redirect("analise_pedidos")

        agora = timezone.now()

        if form.cleaned_data["acao"] == "atender":
            material = Material.objects.select_for_update().get(
                pk=pedido.material_id
            )

            saldo_atual = material.saldo

            if saldo_atual < pedido.quantidade:
                messages.error(
                    request,
                    f"Estoque insuficiente! Disponível: "
                    f"{saldo_atual} {material.unidade}. "
                    "O pedido continua pendente."
                )
                return redirect("analise_pedidos")

            # Protege contra registro duplicado da mesma saída.
            if StockMovement.objects.filter(pedido=pedido).exists():
                messages.error(
                    request,
                    "Já existe uma saída registrada para este pedido."
                )
                return redirect("analise_pedidos")

            # Registra a saída. Isso reduz o saldo calculado do material.
            StockMovement.objects.create(
                material=material,
                quantidade=pedido.quantidade,
                responsavel=request.user,
                pedido=pedido,
            )

            pedido.status = MaterialRequest.Status.APPROVED
            pedido.decisor = request.user
            pedido.decidido_em = agora
            pedido.save()

            # Consulta novamente o banco para mostrar o saldo atualizado.
            material_atualizado = Material.objects.get(pk=material.pk)
            saldo_novo = material_atualizado.saldo

            messages.success(
                request,
                f"Pedido atendido! Saída de {pedido.quantidade} "
                f"{material.unidade} registrada. "
                f"Novo saldo: {saldo_novo} {material.unidade}. "
                f"Responsável: {request.user.username}."
            )

        else:
            pedido.status = MaterialRequest.Status.REJECTED
            pedido.motivo_recusa = form.cleaned_data["motivo"].strip()
            pedido.decisor = request.user
            pedido.decidido_em = agora
            pedido.save()

            messages.success(request, "Recusa registrada com sucesso.")

    return redirect("analise_pedidos")
