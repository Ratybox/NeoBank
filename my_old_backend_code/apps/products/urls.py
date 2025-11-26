from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Router pour les ViewSets
router = DefaultRouter()
router.register('products', views.ProductViewSet, basename='product')
router.register('links', views.ProductLinkViewSet, basename='productlink')
router.register('images', views.ProductImageViewSet, basename='productimage')

urlpatterns = [
    # Routes du router
    path('', include(router.urls)),
    
    # Routes publiques pour les liens de produits
    path('link/<str:link_code>/', views.product_link_public_view, name='product_link_detail'),
    path('link/<str:link_code>/click/', views.product_link_click, name='product_link_click'),
    
    # Route publique pour les produits d'un vendeur
    path('<str:username>/', views.seller_products_by_username, name='seller_products_by_username'),
    
    # Utilitaires
    path('calculate-fees/', views.calculate_fees, name='calculate_fees'),
    
    # Dashboard vendeur
    path('dashboard/stats/', views.seller_dashboard_stats, name='seller_dashboard_stats'),
    path('seller/stats/', views.seller_order_stats, name='seller_order_stats'),
    
    # Admin (optionnel)
    path('admin/overview/', views.admin_products_overview, name='admin_products_overview'),
]
