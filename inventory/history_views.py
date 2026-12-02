from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.dateparse import parse_date

from inventory.models import StockEntry, StockMovement
from requests_app.models import MaterialRequest


@login_required
def historico(request):
    perfil = getattr(request.user, "profile", None)
    gerente = request.user.is_superuser or bool(
        perfil and perfil.is_manager
    )

    material = request.GET.get("material", "").strip()
    inicio = request.GET.get("inicio", "").strip()
    fim = request.GET.get("fim", "").strip()

    entradas = StockEntry.objects.select_related(
        "material", "responsavel"
    )

    saidas = StockMovement.objects.select_related(
        "material", "responsavel", "pedido", "pedido__solicitante"
    )

    pedidos = MaterialRequest.objects.select_related(
        "material", "solicitante", "setor", "decisor"
    )

    if not gerente:
        entradas = StockEntry.objects.none()
        saidas = saidas.filter(pedido__solicitante=request.user)
        pedidos = pedidos.filter(solicitante=request.user)

    if material:
        entradas = entradas.filter(material__nome__icontains=material)
        saidas = saidas.filter(material__nome__icontains=material)
        pedidos = pedidos.filter(material__nome__icontains=material)

    data_inicio = parse_date(inicio) if inicio else None
    data_fim = parse_date(fim) if fim else None

    if data_inicio:
        entradas = entradas.filter(data__date__gte=data_inicio)
        saidas = saidas.filter(data__date__gte=data_inicio)
        pedidos = pedidos.filter(criado_em__date__gte=data_inicio)

    if data_fim:
        entradas = entradas.filter(data__date__lte=data_fim)
        saidas = saidas.filter(data__date__lte=data_fim)
        pedidos = pedidos.filter(criado_em__date__lte=data_fim)

    return render(request, "inventory/historico.html", {
        "entradas": entradas,
        "saidas": saidas,
        "pedidos": pedidos,
        "material": material,
        "inicio": inicio,
        "fim": fim,
        "gerente": gerente,
    })
