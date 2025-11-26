from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    # Home/Root - Smart redirection
    path('', views.admin_panel_home, name='home'),
    
    # Authentication
    path('login/', views.admin_login, name='login'),
    path('logout/', views.admin_logout, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # User Management
    path('users/', views.users_management, name='users_management'),
    path('users/toggle-status/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    
    # KYC Management
    path('kyc/', views.kyc_management, name='kyc_management'),
    path('kyc/<int:user_id>/', views.kyc_detail, name='kyc_detail'),
    
    # Products Management
    path('products/', views.products_management, name='products_management'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),
    path('products/seller/<int:seller_id>/', views.seller_products, name='seller_products'),
    path('products/toggle-status/<int:product_id>/', views.toggle_product_status, name='toggle_product_status'),
    
    # Links Management
    path('links/', views.links_management, name='links_management'),
    path('links/<str:link_code>/', views.link_detail, name='link_detail'),
    
    # Analytics
    path('analytics/', views.analytics, name='analytics'),
    path('analytics/products/', views.products_analytics, name='products_analytics'),
    
    # Disputes Management
    path('disputes/', views.disputes_management, name='disputes_management'),
    path('disputes/<uuid:dispute_id>/', views.dispute_detail, name='dispute_detail'),
    path('disputes/<uuid:dispute_id>/resolve/', views.resolve_dispute, name='resolve_dispute'),
    path('disputes/statistics/', views.dispute_statistics, name='dispute_statistics'),
    
    # Orders Management
    path('orders/', views.orders_management, name='orders_management'),
    path('orders/<uuid:order_id>/', views.order_detail, name='order_detail'),
    path('orders/analytics/', views.orders_analytics, name='orders_analytics'),
    path('orders/bulk-action/', views.bulk_order_action, name='bulk_order_action'),
    
    # Internal API endpoints
    path('api/products/<int:product_id>/stats/', views.api_product_stats, name='api_product_stats'),
    
    # Settings
    path('settings/', views.settings, name='settings'),
    path('settings/test-email/', views.test_email_configuration, name='test_email_configuration'),
    
    # Landing Page Settings
    path('landing-page/', views.landing_page_settings, name='landing_page_settings'),
    
    # Public API Endpoint for Landing Page Content
    path('api/landing-page/content/', views.api_landing_page_content, name='api_landing_page_content'),
]