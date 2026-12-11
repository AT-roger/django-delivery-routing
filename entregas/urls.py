from django.urls import path
from . import views

urlpatterns = [
    # Autenticação
    path('', views.home_redirect_view, name='home_redirect'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # Páginas principais
    path('dashboard/', views.dashboard_view, name='dashboard'),


    # Quadros da empresa
    path('motoristas/', views.motoristas_view, name='motoristas'),
    path('veiculos/', views.veiculos_view, name='veiculos'),

    # Quadros de clientes
    path('clientes/', views.clientes_view, name='clientes'),
    path('entregas/', views.entregas_view, name='entregas'),

    path('audit/logs/', views.logs_auditoria_view, name='logs_sistema'),

]
