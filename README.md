# Sistema de Almoxarifado — IFPI Campus Pedro II

Projeto didático em Python, Django, Django ORM e SQLite. Todos os dados de demonstração são fictícios.

## 1. Requisitos

- Python 3.10 ou superior
- pip

## 2. Instalação e execução

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Acesse [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## 3. Contas fictícias da demonstração

A senha de todas as contas é `IfpiDemo2026!`:

| Perfil | Usuário | Setor |
|---|---|---|
| Gerência | `adm` | Almoxarifado |
| Solicitante 1 | `solicitante1` | Coordenação de Informática |
| Solicitante 2 | `solicitante2` | Laboratório de Ciências |

O comando `seed_demo` é idempotente: pode ser executado novamente sem duplicar os registros-base. Ele também cria materiais de exemplo.

Para reproduzir exatamente a demonstração da atividade, use o material **PAP-A4 — Resma de papel A4** e ajuste o saldo para zero antes de registrar a entrada inicial de uma unidade. A tela de materiais permite editar o cadastro, mas o saldo é controlado por entradas e saídas.

## 4. Fluxo de demonstração

1. Entre como `adm`, abra **Materiais** e cadastre `PAP-A4`, com o nome `Resma de papel A4`, categoria `Papelaria` e unidade `resma`.
2. Em **Registrar entrada**, selecione o material e informe a quantidade `1`.
3. Saia da conta `adm` e entre como `solicitante1`. Solicite uma unidade com justificativa. Depois, saia e entre como `solicitante2` e faça também uma solicitação de uma unidade. O saldo continua em `1`, pois pedidos pendentes não reservam nem baixam o estoque.
4. Entre como `solicitante1` e confira que somente o pedido dele aparece em **Meus pedidos**. Repita o procedimento com `solicitante2`.
5. Entre como `adm` e atenda o primeiro pedido. O saldo vai a zero e a movimentação identifica o responsável.
6. Tente atender o segundo pedido: o sistema informa que o saldo é insuficiente e mantém o pedido pendente.
7. Registre mais uma unidade e atenda o pedido restante.
8. Entre como um dos solicitantes e tente abrir `/pedidos/gerencia/` ou `/gerencia/entradas/nova/`: o acesso deve ser negado.

## 5. Testes automatizados

```bash
python manage.py test
```

## 6. Estrutura

- `accounts`: perfil e setor dos usuários.
- `inventory`: materiais, entradas e movimentações.
- `requests_app`: solicitações e decisões da gerência.
- `config`: configurações e rotas do projeto.

## 7. Segurança e regras

- Login obrigatório nas telas do sistema.
- Rotas gerenciais protegidas no servidor.
- Solicitantes só consultam os próprios pedidos.
- Quantidades devem ser positivas.
- Pedido pendente não altera o saldo.
- Atendimento baixa o estoque uma única vez; saldo insuficiente mantém o pedido pendente.
- Recusa exige justificativa.
- O SQLite é usado como banco padrão.
