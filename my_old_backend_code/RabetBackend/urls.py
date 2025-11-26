from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.http import HttpResponse
from django.views.static import serve
import os

# Import landing page views for direct API access
from apps.admin_panel.views import api_landing_page_content
from apps.orders.views import BuyerOrdersView, SellerOrdersView

# API Documentation Schema
schema_view = get_schema_view(
    openapi.Info(
        title="Rabet API",
        default_version='v1',
        description="Rabet Backend MVP - Secure Payment Platform for Saudi Arabia",
        terms_of_service="still no link",
        contact=openapi.Contact(email="support@rabet.sa"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),
    
    # Admin Panel (Custom UI)
    path('panel/', include('apps.admin_panel.urls')),
    
    path('accounts/', include('django.contrib.auth.urls')),
    
    # API Documentation
    path('swagger<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
    # CKEditor
    path('ckeditor/', include('ckeditor_uploader.urls')),
    
    # API Endpoints (only for apps that have urls.py)
    path('api/users/', include('apps.users.urls')),
    path('api/products/', include('apps.products.urls')),
    path('api/orders/', include('apps.orders.urls')),  # Orders endpoints
    
    # Orders specific endpoints
    path('api/buyer/orders/', BuyerOrdersView.as_view(), name='buyer-orders'),
    path('api/seller/orders/', SellerOrdersView.as_view(), name='seller-orders'),
    
    # Dispute endpoints
    path('api/order/dispute/', include('apps.disputes.urls')),  # Create dispute endpoint
    path('api/disputes/', include('apps.disputes.urls')),  # General dispute endpoints
    
    # Landing Page Content API - Public endpoint
    path('api/landing-page/content/', api_landing_page_content, name='api_landing_page_content'),
    
    # Health Check
    path('health/', lambda request: HttpResponse('OK'), name='health_check'),
]

# Serve static and media files
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
else:
    # In production, serve static files through Django if needed
    urlpatterns += [
        path('static/<path:path>', serve, {'document_root': settings.STATIC_ROOT}),
        path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
    ]
