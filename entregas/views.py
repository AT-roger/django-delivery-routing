from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Cliente, Entrega, LogAuditoria, Logradouro, Motorista, Rota, Veiculo


def login_view(request):
    """View para processar o login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            next_page = request.GET.get('next')
            if url_has_allowed_host_and_scheme(
                next_page, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_page)
            return redirect('dashboard')
        else:
            messages.error(request, 'Usuário ou senha inválidos.')

    return render(request, 'entregas/login.html')

@require_POST
def logout_view(request):
    """View para fazer logout"""
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    data = request.GET.get('data')
    html_content = None

    if data:
        try:
            rota = Rota.objects.get(data=data)
            html_content = rota.html
            print(f"Rota encontrada para {data}. HTML size: {len(html_content)} chars")
        except Rota.DoesNotExist:
            html_content = "<div class='alert alert-warning text-center'><i class='fas fa-exclamation-triangle'></i> Nenhuma rota encontrada para essa data.</div>"
            print(f"Rota não encontrada para {data}")
        except Exception as e:
            html_content = f"<div class='alert alert-danger text-center'><i class='fas fa-times'></i> Erro: {str(e)}</div>"
            print(f"Erro ao buscar rota: {str(e)}")

    context = {
        'page_title': 'Dashboard - Mapa de Entregas',
        'html_content': html_content,
    }
    return render(request, 'entregas/dashboard.html', context)


@login_required
def motoristas_view(request):
    """Página de motoristas"""
    nome = request.GET.get('nome', '').strip()
    cpf = request.GET.get('cpf', '').strip()
    cnh = request.GET.get('cnh', '').strip()
    telefone = request.GET.get('telefone', '').strip()
    status = request.GET.get('status', '').strip()

    motoristas = Motorista.objects.all()

    if nome:
        motoristas = motoristas.filter(nome__icontains=nome)
    if cpf:
        motoristas = motoristas.filter(cpf__icontains=cpf)
    if cnh:
        motoristas = motoristas.filter(cnh__icontains=cnh)
    if telefone:
        motoristas = motoristas.filter(telefone__icontains=telefone)
    if status:
        motoristas = motoristas.filter(status=status)

    # Ordenação
    ordenar_por = request.GET.get('ordenar_por', 'nome')
    if ordenar_por in ['nome', 'cpf', 'cnh', 'telefone', 'status']:
        motoristas = motoristas.order_by(ordenar_por)

    # Paginação
    paginator = Paginator(motoristas, 10)
    page_number = request.GET.get('page')
    motoristas_page = paginator.get_page(page_number)

    context = {
        'motoristas': motoristas_page,
        'nome': nome,
        'cpf': cpf,
        'cnh': cnh,
        'telefone': telefone,
        'status': status,
        'total_resultados': motoristas.count(),
        'request': request,
    }

    return render(request, 'entregas/motoristas.html', context)

@login_required
def veiculos_view(request):
    """Página de veículos"""
    placa = request.GET.get('placa', '')
    pais = request.GET.get('pais', '')
    modelo = request.GET.get('modelo', '')
    ano = request.GET.get('ano', '')
    status = request.GET.get('status', '')
    ordenar_por = request.GET.get('ordenar_por', 'placa')

    veiculos_list = Veiculo.objects.all()

    if placa:
        veiculos_list = veiculos_list.filter(placa__icontains=placa)
    if pais:
        veiculos_list = veiculos_list.filter(pais=pais)
    if modelo:
        veiculos_list = veiculos_list.filter(modelo__icontains=modelo)
    if ano:
        veiculos_list = veiculos_list.filter(ano=ano)
    if status:
        veiculos_list = veiculos_list.filter(status=status)

    veiculos_list = veiculos_list.order_by(ordenar_por)

    paginator = Paginator(veiculos_list, 10)
    page_number = request.GET.get('page')
    veiculos = paginator.get_page(page_number)

    context = {
        'veiculos': veiculos,
        'placa': placa,
        'pais': pais,
        'modelo': modelo,
        'ano': ano,
        'status': status,
        'ordenar_por': ordenar_por,
        'total_resultados': veiculos_list.count()
    }
    return render(request, 'entregas/veiculos.html', context)

@login_required
def clientes_view(request):
    """Página de clientes"""
    nome = request.GET.get('nome', '').strip()
    cpf = request.GET.get('cpf', '').strip()
    telefone = request.GET.get('telefone', '').strip()
    email = request.GET.get('email', '').strip()

    clientes = Cliente.objects.all()

    if nome:
        clientes = clientes.filter(nome__icontains=nome)
    if cpf:
        clientes = clientes.filter(cpf__icontains=cpf)
    if telefone:
        clientes = clientes.filter(telefone__icontains=telefone)
    if email:
        clientes = clientes.filter(email__icontains=email)

    ordenar_por = request.GET.get('ordenar_por', 'nome')
    if ordenar_por in ['nome', 'cpf', 'telefone', 'email']:
        clientes = clientes.order_by(ordenar_por)

    # CORREÇÃO: Preparar URL dos filtros sem o parâmetro 'page'
    filtros_dict = request.GET.copy()
    if 'page' in filtros_dict:
        del filtros_dict['page']
    filtros_url = filtros_dict.urlencode()

    paginator = Paginator(clientes, 10)
    page_number = request.GET.get('page')
    clientes_page = paginator.get_page(page_number)

    context = {
        'clientes': clientes_page,
        'nome': nome,
        'cpf': cpf,
        'telefone': telefone,
        'email': email,
        'total_resultados': clientes.count(),
        'filtros_url': filtros_url,  # ADICIONADO: Para usar no template
        'request': request,
    }
    return render(request, 'entregas/clientes.html', context)

@login_required
def entregas_view(request):
    """Página de entregas"""
    """Página de entregas"""
    # Capturar filtros
    data_entrega = request.GET.get('data_entrega', '').strip()
    cliente = request.GET.get('cliente', '').strip()
    status = request.GET.get('status', '').strip()
    motorista = request.GET.get('motorista', '').strip()
    produto = request.GET.get('produto', '').strip()

    # Query base com select_related para otimizar
    entregas = Entrega.objects.select_related(
        'cliente', 'cep_destino', 'motorista', 'veiculo'
    ).all()

    # Aplicar filtros
    if data_entrega:
        entregas = entregas.filter(data_entrega=data_entrega)

    if cliente:
        entregas = entregas.filter(cliente__nome__icontains=cliente)

    if status:
        entregas = entregas.filter(status_entrega=status)

    if motorista:
        entregas = entregas.filter(motorista__nome__icontains=motorista)

    if produto:
        entregas = entregas.filter(produto__icontains=produto)

    # Ordenação
    ordenar_por = request.GET.get('ordenar_por', '-data_entrega')  # Mais recentes primeiro
    campos_validos = [
        'data_entrega', '-data_entrega',
        'cliente__nome', '-cliente__nome',
        'produto', '-produto',
        'motorista__nome', '-motorista__nome',
        'veiculo__placa', '-veiculo__placa',
        'status_entrega', '-status_entrega',
        'valor', '-valor'
    ]

    if ordenar_por in campos_validos:
        entregas = entregas.order_by(ordenar_por)

    # Preparar URL dos filtros (sem o parâmetro 'page')
    filtros_dict = request.GET.copy()
    if 'page' in filtros_dict:
        del filtros_dict['page']
    filtros_url = filtros_dict.urlencode()

    # Paginação
    paginator = Paginator(entregas, 15)  # 15 entregas por página
    page_number = request.GET.get('page')
    entregas_page = paginator.get_page(page_number)

    context = {
        'entregas': entregas_page,
        'data_entrega': data_entrega,
        'cliente': cliente,
        'status': status,
        'motorista': motorista,
        'produto': produto,
        'total_resultados': paginator.count,
        'filtros_url': filtros_url,
        'request': request,
    }
    return render(request, 'entregas/entregas.html', context)


@login_required
def logs_auditoria_view(request):
    """Página de logs de auditoria"""
    usuario = request.GET.get('usuario', '').strip()
    acao = request.GET.get('acao', '').strip()
    modelo = request.GET.get('modelo', '').strip()
    objeto_id = request.GET.get('objeto_id', '').strip()

    logs = LogAuditoria.objects.all()

    if usuario:
        logs = logs.filter(usuario__icontains=usuario)
    if acao:
        logs = logs.filter(acao=acao)
    if modelo:
        logs = logs.filter(modelo__icontains=modelo)
    if objeto_id:
        logs = logs.filter(objeto_id__icontains=objeto_id)

    ordenar_por = request.GET.get('ordenar_por', '-timestamp')
    # Permitir ordenar apenas pelos campos válidos para evitar injeção
    campos_validos = ['usuario', 'acao', 'modelo', 'objeto_id', 'timestamp']
    ordenar_campo = ordenar_por.lstrip('-')
    if ordenar_campo in campos_validos:
        logs = logs.order_by(ordenar_por)
    else:
        logs = logs.order_by('-timestamp')

    filtros_dict = request.GET.copy()
    if 'page' in filtros_dict:
        del filtros_dict['page']
    filtros_url = filtros_dict.urlencode()

    paginator = Paginator(logs, 10)
    page_number = request.GET.get('page')
    logs_page = paginator.get_page(page_number)

    context = {
        'logs': logs_page,
        'usuario': usuario,
        'acao': acao,
        'modelo': modelo,
        'objeto_id': objeto_id,
        'total_resultados': logs.count(),
        'filtros_url': filtros_url,
    }
    return render(request, 'entregas/logs_sistema.html', context)


def home_redirect_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    else:
        return redirect('login')
