from django.db import models
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
import datetime

def validar_data_hoje_ou_futura(value):
    """
    Garante que a data informada seja hoje ou posterior.
    """
    if value < datetime.date.today():
        raise ValidationError("A data não pode ser anterior à data de hoje.")


def validar_cpf_basico(value):
    """
    Validação simplificada de CPF (apenas checa 11 dígitos numéricos).
    """
    cpf = ''.join(filter(str.isdigit, value))
    if len(cpf) != 11:
        raise ValidationError("CPF deve conter exatamente 11 dígitos numéricos.")


def validar_cep_fortaleza_basico(value):
    """
    Valida CEP no formato 99999999 e que comece com '60' (Fortaleza).
    """
    if not (value.isdigit() and len(value) == 8 and value.startswith("60")):
        raise ValidationError("CEP inválido. Deve ter 8 dígitos e começar com '60' (ex: 60000000).")


# ----------------------------
# MODELOS
# ----------------------------

class Logradouro(models.Model):
    """
    Representa um logradouro de Fortaleza.
    """
    cep = models.CharField(
        max_length=8,
        primary_key=True,
        validators=[validar_cep_fortaleza_basico],
        help_text="Formato: 99999999 (CEP de Fortaleza)"
    )
    logradouro = models.CharField(
        max_length=255,
        help_text="Nome do logradouro (ex: Rua das Flores)"
    )
    bairro = models.CharField(
        max_length=100,
        help_text="Bairro (ex: Meireles)"
    )

    def __str__(self):
        return f"{self.logradouro} - {self.bairro} (CEP: {self.cep})"

    class Meta:
        verbose_name = "Logradouro"
        verbose_name_plural = "Logradouros"
        indexes = [
            models.Index(fields=['bairro']),
        ]


class Veiculo(models.Model):
    """
    Informações básicas de veículo.
    """
    MERCOSUL_PAIS_CHOICES = [
        ('Brasil', 'Brasil'),
        ('Argentina', 'Argentina'),
        ('Paraguai', 'Paraguai'),
        ('Uruguai', 'Uruguai'),
        ('Bolívia', 'Bolívia'),
        ('Chile', 'Chile'),
        ('Colômbia', 'Colômbia'),
        ('Equador', 'Equador'),
        ('Peru', 'Peru'),
        ('Venezuela', 'Venezuela'),
    ]
    STATUS_CHOICES = [
        ('Funcionando', 'Funcionando'),
        ('Manutenção', 'Manutenção'),
        ('Inativo', 'Inativo'),
    ]

    placa = models.CharField(
        max_length=7,
        unique=True,
        primary_key=True,
        validators=[
            RegexValidator(
                regex=r'^[A-Z]{3}[0-9][A-Z][0-9]{2}$',
                message='Placa inválida. Use padrão Mercosul (ex: ABC1D23).'
            )
        ],
        help_text="Placa no padrão Mercosul (ex: ABC1D23)"
    )
    pais = models.CharField(
        max_length=20,
        choices=MERCOSUL_PAIS_CHOICES,
        default='Brasil',
        help_text="País de emplacamento"
    )
    capacidade = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Capacidade em kg (mínimo 1kg)"
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='Funcionando'
    )
    modelo = models.CharField(
        max_length=100,
        blank=False,
        help_text="Modelo do veículo (ex: Ford Cargo 1119)"
    )
    ano = models.PositiveIntegerField(
        null=True,
        blank=False,
        help_text="Ano de fabricação (>= 2000 e <= ano atual)"
    )

    def clean(self):
        # Garante ano válido (não futuro)
        if self.ano:
            ano_atual = datetime.date.today().year
            if self.ano < 2000 or self.ano > ano_atual:
                raise ValidationError({'ano': "Ano deve estar entre 1900 e o ano atual."})

        # Normaliza placa em maiúsculas
        if self.placa:
            self.placa = self.placa.upper()

    def __str__(self):
        return f"{self.placa} ({self.status})"

    class Meta:
        verbose_name = "Veículo"
        verbose_name_plural = "Veículos"
        indexes = [
            models.Index(fields=['status']),
        ]


class Motorista(models.Model):
    """
    Dados básicos de um motorista.
    """
    STATUS_CHOICES = [
        ('Ativo', 'Ativo'),
        ('Inativo', 'Inativo'),
        ('Licença', 'Licença'),
        ('Férias', 'Férias'),
    ]

    nome = models.CharField(
        max_length=150,
        validators=[
            RegexValidator(
                regex=r'^[a-zA-ZÀ-ÿ\s\.]+$',
                message='Nome deve conter apenas letras, espaços e pontos.'
            )
        ],
        help_text="Nome completo do motorista"
    )
    telefone = models.CharField(
        max_length=11,
        blank=False,
        validators=[
            RegexValidator(
                regex=r'^\d{11}$',
                message='Telefone deve conter 11 dígitos numéricos.'
            )
        ],
        help_text="Telefone no formato (DD)999999999"
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Ativo'
    )
    cnh = models.CharField(
        max_length=11,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^\d{11}$',
                message='CNH deve conter exatamente 11 dígitos numéricos.'
            )
        ],
        help_text="Número da CNH (11 dígitos)"
    )
    cpf = models.CharField(
        max_length=11,
        unique=True,
        primary_key=True,
        validators=[validar_cpf_basico],
        help_text="CPF (11 dígitos)"
    )

    def __str__(self):
        return f"{self.nome} ({self.status})"

    class Meta:
        verbose_name = "Motorista"
        verbose_name_plural = "Motoristas"
        indexes = [
            models.Index(fields=['status']),
        ]


class Cliente(models.Model):
    """
    Cadastro de clientes (pessoas físicas).
    """
    cpf = models.CharField(
        max_length=11,
        primary_key=True,
        validators=[validar_cpf_basico],
        help_text="CPF (11 dígitos)"
    )
    nome = models.CharField(
        max_length=150,
        validators=[
            RegexValidator(
                regex=r'^[a-zA-ZÀ-ÿ\s\.]+$',
                message='Nome deve conter apenas letras, espaços e pontos.'
            )
        ],
        help_text="Nome completo do cliente"
    )
    telefone = models.CharField(
        max_length=11,
        blank=False,
        validators=[
            RegexValidator(
                regex=r'^\d{11}$',
                message='Telefone deve conter 11 dígitos numéricos.'
            )
        ],
        help_text="Telefone no formato (DD)999999999"
    )
    email = models.EmailField(
        blank=False,
        max_length=254,
        help_text="E-mail do cliente (opcional)"
    )

    def __str__(self):
        return f"{self.nome} (CPF: {self.cpf})"

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        indexes = [
            models.Index(fields=['nome']),
        ]


class Entrega(models.Model):
    """
    Detalhes de uma entrega (relaciona cliente, endereço, motorista e veículo).
    """
    STATUS_CHOICES = [
        ('Pendente', 'Pendente'),
        ('Entregue', 'Entregue'),
        ('Cancelada', 'Cancelada'),
    ]
    LOCAL_CHOICES = [
        ('Casa', 'Casa'),
        ('Apartamento', 'Apartamento'),
        ('Condomínio', 'Condomínio'),
    ]
    data_entrega = models.DateField(
        validators=[validar_data_hoje_ou_futura],
        help_text="Data da entrega (formato: YYYY-MM-DD)"
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        help_text="CPF do cliente"
    )
    cep_destino = models.ForeignKey(
        Logradouro,
        on_delete=models.PROTECT,
        help_text="CEP de destino (de Fortaleza)"
    )
    numero_endereco = models.CharField(
        max_length=10,
        help_text="Número do endereço (ex: 123 ou 45A)"
    )
    complemento = models.CharField(
        max_length=100,
        blank=True,
        help_text="Complemento do endereço (ex: apto, bloco, etc.)"
    )
    motorista = models.ForeignKey(
        Motorista,
        on_delete=models.CASCADE,
        help_text="Motorista responsável"
    )
    veiculo = models.ForeignKey(
        Veiculo,
        on_delete=models.CASCADE,
        help_text="Veículo utilizado"
    )
    produto = models.CharField(
        max_length=200,
        help_text="Nome do produto entregue"
    )
    status_entrega = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='Pendente'
    )
    tipo_local = models.CharField(
        max_length=15,
        choices=LOCAL_CHOICES,
        default='Casa'
    )
    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        null=True,
        blank=False,
        help_text="Valor cobrado pela entrega (opcional)"
    )
    observacoes = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Observações adicionais (opcional)"
    )
    latitude = models.FloatField(
        null=True,
        blank=True,
        help_text="Latitude do ponto de entrega (em Fortaleza)"
    )
    longitude = models.FloatField(
        null=True,
        blank=True,
        help_text="Longitude do ponto de entrega (em Fortaleza)"
    )

    def __str__(self):
        return f"Entrega em {self.data_entrega} para {self.cliente.nome} - {self.produto}"

    class Meta:
        verbose_name = "Entrega"
        verbose_name_plural = "Entregas"
        indexes = [
            models.Index(fields=['data_entrega']),
            models.Index(fields=['status_entrega']),
        ]


class LogAuditoria(models.Model):
    ACAO_CHOICES = [
        ('CREATE', 'Criação'),
        ('UPDATE', 'Atualização'),
        ('DELETE', 'Exclusão'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
    ]

    usuario = models.CharField(
        max_length=150,
        blank=True,
        help_text="Usuário que realizou a ação (nome ou ID)"
    )
    acao = models.CharField(
        max_length=10,
        choices=ACAO_CHOICES,
        help_text="Tipo de ação executada"
    )
    modelo = models.CharField(
        max_length=100,
        help_text="Nome do modelo afetado"
    )
    objeto_id = models.CharField(
        max_length=100,
        help_text="ID do objeto afetado"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text="Data e hora da ação"
    )
    detalhes = models.TextField(
        blank=True,
        help_text="Detalhes extras (JSON ou texto livre)"
    )

    def __str__(self):
        return f"{self.acao} em {self.modelo} (ID {self.objeto_id}) em {self.timestamp}"

    class Meta:
        verbose_name = "Log de Auditoria"
        verbose_name_plural = "Logs de Auditoria"
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['acao']),
        ]
        # REMOVEMOS 'add', 'change' e 'delete', mantendo apenas 'view'
        default_permissions = ('view',)


class Rota(models.Model):
    """
    Representa uma rota gerada, com data e conteúdo HTML associado.
    """
    data = models.DateField(primary_key=True, help_text="Data da rota (chave primária)")
    html = models.TextField(help_text="Conteúdo HTML da rota")

    def __str__(self):
        return f"Rota de {self.data}"

    class Meta:
        verbose_name = "Rota"
        verbose_name_plural = "Rotas"
        ordering = ['-data']
