"""
URL configuration for caiwu project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from app import views


urlpatterns = [
    path('', views.expense_list, name='expense_list'),# 主页
    path('create/', views.create_expense, name='create_expense'), # 创建报销单
    path('verify/<int:pk>/', views.verify_expense, name='verify_expense'), # 证明人确认
    path('approve/<int:pk>/', views.approve_expense, name='approve_expense'), # 领导审核
    path('check/<int:pk>/', views.check_expense, name='check_expense'), # 财务审核
    path('confirm/<int:pk>/', views.confirm_expense, name='confirm_expense'), # 申请人确认金额
    path('finance_confirm/<int:pk>/', views.finance_confirm_income, name='finance_confirm_income'),#财务确认入账
    path('history/', views.history_list, name='history_list'), # 历史记录
    path('detail/<int:pk>/', views.expense_detail, name='expense_detail'), # 设置用户权限
    path('register/', views.register_view, name='register'), # 注册
    path('login/', views.login_view, name='login'), # 登录
    path('logout/', views.logout_view, name='logout'), # 退出登录
]