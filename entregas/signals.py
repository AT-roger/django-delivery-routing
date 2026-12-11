from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from .models import LogAuditoria
from django.utils.timezone import now

@receiver(user_logged_in)
def registrar_login(sender, request, user, **kwargs):
    LogAuditoria.objects.create(
        usuario=user.username,  # mostra username
        acao='LOGIN',
        modelo='User',
        objeto_id=str(user.pk),
        timestamp=now(),
        detalhes='Usuário logado com sucesso.'
    )

@receiver(user_logged_out)
def registrar_logout(sender, request, user, **kwargs):
    if user is None:
        return
    LogAuditoria.objects.create(
        usuario=user.username,
        acao='LOGOUT',
        modelo='User',
        objeto_id=str(user.pk),
        timestamp=now(),
        detalhes='Usuário deslogado.'
    )
