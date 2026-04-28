from django.urls import path
from . import views

app_name = 'pharmacy'

urlpatterns = [
    # Авторизация
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Дашборд
    path('', views.dashboard_view, name='dashboard'),

    # Продажи (Аптека)
    path('sales/', views.sales_list_view, name='sales_list'),
    path('sales/create/', views.sale_create_view, name='sale_create'),
]