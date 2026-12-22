from django.urls import path, include

from . import views

app_name = 'commons'

urlpatterns = [
    # Vendors
    path('vendors/', views.vendor_list, name='vendor-list'),
    path('vendor/<int:pk>/', views.vendor_detail, name='vendor-detail'),
    path('vendors/create/', views.vendor_manage, name='vendor-create'),
    path('vendors/<int:pk>/edit/', views.vendor_manage, name='vendor-update'),
    path('vendors/<int:pk>/delete/', views.vendor_delete, name='vendor-delete'),
    
    # Country
    path('countries/', views.country_list, name='country-list'),
    path('countries/create/', views.country_manage, name='country-create'),
    path('countries/<int:pk>/edit/', views.country_manage, name='country-update'),
    path('countries/<int:pk>/delete/', views.country_delete, name='country-delete'),

    # OperatingSystem
    path('oper_systems/', views.vendor_list, name='oper-system-list'),
    path('oper_system/<int:pk>/', views.vendor_detail, name='oper-system-detail'),
    path('oper_systems/create/', views.vendor_manage, name='oper-system-create'),
    path('oper_systems/<int:pk>/edit/', views.vendor_manage, name='oper-system-update'),
    path('oper_systems/<int:pk>/delete/', views.vendor_delete, name='oper-system-delete'),    
]
