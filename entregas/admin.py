from django.contrib import admin
from django.utils import timezone
from .models import (
    Logradouro,
    Veiculo,
    Motorista,
    Cliente,
    Entrega,
    LogAuditoria,
    Rota,
)
from django import forms
from django.core.exceptions import PermissionDenied

def criar_log(usuario, acao, modelo, objeto_id, detalhes=None):
    """
    Função de apoio para inserir um registro em LogAuditoria.
    """
    LogAuditoria.objects.create(
        usuario=str(usuario),        # você pode salvar user.username ou user.id
        acao=acao,                   # 'CREATE', 'UPDATE' ou 'DELETE'
        modelo=modelo,               # nome do modelo, ex: 'Entrega'
        objeto_id=str(objeto_id),    # id do objeto (pode ser PK ou outra string)
        detalhes=detalhes or ""      # texto opcional com informações extras
    )


@admin.register(Rota)
class RotaAdmin(admin.ModelAdmin):
    list_display = ('data',)
    search_fields = ('data',)
    list_filter = ('data',)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        acao = 'UPDATE' if change else 'CREATE'
        criar_log(
            usuario=request.user,
            acao=acao,
            modelo='Rota',
            objeto_id=str(obj.data),
            detalhes=f"Data: {obj.data}"
        )

    def delete_model(self, request, obj):
        data_excluida = obj.data
        super().delete_model(request, obj)
        criar_log(
            usuario=request.user,
            acao='DELETE',
            modelo='Rota',
            objeto_id=str(data_excluida),
            detalhes=f"Data: {data_excluida}"
        )

@admin.register(Logradouro)
class LogradouroAdmin(admin.ModelAdmin):
    list_display = ('cep', 'logradouro', 'bairro')
    search_fields = ('cep', 'logradouro', 'bairro')
    list_filter = ('bairro',)

    def save_model(self, request, obj, form, change):
        """
        Chamado quando um Logradouro é criado ou atualizado via Admin.
        - Se change=False → é criação (CREATE)
        - Se change=True  → é atualização (UPDATE)
        """
        super().save_model(request, obj, form, change)
        acao = 'UPDATE' if change else 'CREATE'
        criar_log(
            usuario=request.user,
            acao=acao,
            modelo='Logradouro',
            objeto_id=obj.cep,
            detalhes=f"CEP: {obj.cep}, Logradouro: {obj.logradouro}, Bairro: {obj.bairro}"
        )

    def delete_model(self, request, obj):
        """
        Chamado quando um Logradouro é excluído via Admin.
        """
        cep_excluido = obj.cep
        detalhes = f"CEP: {obj.cep}, Logradouro: {obj.logradouro}, Bairro: {obj.bairro}"
        super().delete_model(request, obj)
        criar_log(
            usuario=request.user,
            acao='DELETE',
            modelo='Logradouro',
            objeto_id=cep_excluido,
            detalhes=detalhes
        )


@admin.register(Veiculo)
class VeiculoAdmin(admin.ModelAdmin):
    list_display = ('placa', 'pais', 'capacidade', 'status', 'modelo', 'ano')
    search_fields = ('placa', 'modelo')
    list_filter = ('status', 'pais', 'ano')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        acao = 'UPDATE' if change else 'CREATE'
        criar_log(
            usuario=request.user,
            acao=acao,
            modelo='Veiculo',
            objeto_id=obj.placa,
            detalhes=f"Placa: {obj.placa}, Status: {obj.status}, Ano: {obj.ano}"
        )

    def delete_model(self, request, obj):
        placa_excluida = obj.placa
        detalhes = f"Placa: {obj.placa}, Status: {obj.status}, Ano: {obj.ano}"
        super().delete_model(request, obj)
        criar_log(
            usuario=request.user,
            acao='DELETE',
            modelo='Veiculo',
            objeto_id=placa_excluida,
            detalhes=detalhes
        )


@admin.register(Motorista)
class MotoristaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cpf', 'cnh', 'telefone', 'status')
    search_fields = ('nome',)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        acao = 'UPDATE' if change else 'CREATE'
        criar_log(
            usuario=request.user,
            acao=acao,
            modelo='Motorista',
            objeto_id=obj.cpf,
            detalhes=f"Nome: {obj.nome}, CPF: {obj.cpf}, Status: {obj.status}"
        )

    def delete_model(self, request, obj):
        motorista_cpf = obj.cpf
        detalhes = f"Nome: {obj.nome}, CPF: {obj.cpf}, Status: {obj.status}"
        super().delete_model(request, obj)
        criar_log(
            usuario=request.user,
            acao='DELETE',
            modelo='Motorista',
            objeto_id=motorista_cpf,
            detalhes=detalhes
        )


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cpf', 'email', 'telefone')
    search_fields = ('nome', 'cpf', 'email', 'telefone')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        acao = 'UPDATE' if change else 'CREATE'
        criar_log(
            usuario=request.user,
            acao=acao,
            modelo='Cliente',
            objeto_id=obj.cpf,
            detalhes=f"Nome: {obj.nome}, CPF: {obj.cpf}, Email: {obj.email}"
        )

    def delete_model(self, request, obj):
        cliente_cpf = obj.cpf
        detalhes = f"Nome: {obj.nome}, CPF: {obj.cpf}, Email: {obj.email}"
        super().delete_model(request, obj)
        criar_log(
            usuario=request.user,
            acao='DELETE',
            modelo='Cliente',
            objeto_id=cliente_cpf,
            detalhes=detalhes
        )


class EntregaAdminForm(forms.ModelForm):
    cep = forms.CharField(max_length=9, required=True, label='CEP')
    cpf_cliente = forms.CharField(max_length=14, required=True, label='CPF do Cliente')

    class Meta:
        model = Entrega
        fields = ['cep', 'cpf_cliente', 'motorista', 'veiculo', 'data_entrega', 'status_entrega', 'tipo_local', 'produto', 'numero_endereco', 'complemento', 'valor', 'observacoes', 'latitude', 'longitude']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['cep'].initial = self.instance.cep_destino.cep if self.instance.cep_destino else ''
            self.fields['cpf_cliente'].initial = self.instance.cliente.cpf if self.instance.cliente else ''

    def clean_cep(self):
        cep = self.cleaned_data['cep']
        try:
            logradouro = Logradouro.objects.get(cep=cep)
        except Logradouro.DoesNotExist:
            raise forms.ValidationError(f"CEP {cep} não encontrado.")
        self.cleaned_data['cep_destino'] = logradouro
        return cep

    def clean_cpf_cliente(self):
        cpf = self.cleaned_data['cpf_cliente']
        try:
            cliente = Cliente.objects.get(cpf=cpf)
        except Cliente.DoesNotExist:
            raise forms.ValidationError(f"Cliente com CPF {cpf} não encontrado.")
        self.cleaned_data['cliente'] = cliente
        return cpf

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.cep_destino = self.cleaned_data['cep_destino']
        instance.cliente = self.cleaned_data['cliente']
        if commit:
            instance.save()
        return instance

@admin.register(Entrega)
class EntregaAdmin(admin.ModelAdmin):
    form = EntregaAdminForm  # Usa o form customizado
    list_display = ('data_entrega', 'cliente', 'motorista', 'veiculo', 'status_entrega')
    list_filter = ('data_entrega', 'motorista', 'status_entrega')
    search_fields = ('cliente__nome', 'motorista__nome', 'veiculo__placa')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        acao = 'UPDATE' if change else 'CREATE'
        criar_log(
            usuario=request.user,
            acao=acao,
            modelo='Entrega',
            objeto_id=obj.id,
            detalhes=(
                f"Data: {obj.data_entrega}, Cliente: {obj.cliente.cpf}, "
                f"Motorista: {obj.motorista.cpf}, Veículo: {obj.veiculo.placa}, "
                f"Produto: {obj.produto}, Status: {obj.status_entrega}, CEP: {obj.cep_destino}"
            )
        )

    def delete_model(self, request, obj):
        entrega_id = obj.id
        detalhes = (
            f"Data: {obj.data_entrega}, Cliente: {obj.cliente.cpf}, "
            f"Motorista: {obj.motorista.cpf}, Veículo: {obj.veiculo.placa}, "
            f"Produto: {obj.produto}, Status: {obj.status_entrega}, CEP: {obj.logradouro.cep}"
        )
        super().delete_model(request, obj)
        criar_log(
            usuario=request.user,
            acao='DELETE',
            modelo='Entrega',
            objeto_id=entrega_id,
            detalhes=detalhes
        )



# ==========================================
# MODELO LogAuditoria: BLOQUEAR QUALQUER EDIÇÃO
# ==========================================

@admin.register(LogAuditoria)
class LogAuditoriaAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'usuario', 'acao', 'modelo', 'objeto_id')
    readonly_fields = ('timestamp',)
    list_filter = ('acao', 'modelo')
    search_fields = ('usuario', 'modelo', 'detalhes', 'objeto_id')
    date_hierarchy = 'timestamp'
    ordering = ('-timestamp',)

    def has_add_permission(self, request):
        """
        Desabilita botão “Adicionar LogAuditoria” no Admin.
        """
        return False

    def has_change_permission(self, request, obj=None):
        """
        Desabilita edição dos registros.
        Mesmo que alguém tente acessar a URL de “alterar”, retornará False.
        """
        return False

    def has_delete_permission(self, request, obj=None):
        """
        Desabilita exclusão dos registros.
        """
        return False

    def get_actions(self, request):
        """
        Remove qualquer ação em massa (como “delete_selected”),
        mesmo que a permissão de delete exista (o que neste caso nem existe).
        """
        actions = super().get_actions(request)
        if 'delete_selected' in actions:
            del actions['delete_selected']
        return actions

    def delete_model(self, request, obj):
        """
        Caso alguém tente forçar a URL de delete via POST, levantamos erro.
        (Na verdade, com `has_delete_permission` retornando False, nem chegaria aqui,
        mas deixamos para reforçar a proteção.)
        """
        raise PermissionDenied("Exclusão de logs não é permitida.")

    def delete_queryset(self, request, queryset):
        """
        Caso alguém tente excluir em massa via POST, levantamos erro.
        """
        raise PermissionDenied("Exclusão de logs não é permitida.")
