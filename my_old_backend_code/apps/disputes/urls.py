from django.urls import path
from . import views

app_name = 'disputes'

urlpatterns = [
    # Dispute creation (POST /api/order/dispute/)
    path('', views.DisputeCreateView.as_view(), name='dispute-create'),
    
    # User's disputes (GET /api/disputes/user/)
    path('user/', views.user_disputes, name='user-disputes'),
    
    # Admin dispute management
    path('admin/', views.DisputeListView.as_view(), name='admin-dispute-list'),
    path('admin/stats/', views.dispute_statistics, name='admin-dispute-stats'),
    path('admin/<uuid:id>/', views.DisputeDetailView.as_view(), name='admin-dispute-detail'),
] 