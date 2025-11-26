from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # Order creation (POST /api/orders/)
    path('', views.OrderCreateView.as_view(), name='order-create'),
    
    # Order confirmation (POST /api/orders/{id}/confirm/)
    path('<uuid:order_id>/confirm/', views.confirm_order_receipt, name='order-confirm'),
    
    # Order details and status update (GET/PATCH /api/orders/{id}/)
    path('<uuid:id>/', views.OrderDetailAndUpdateView.as_view(), name='order-detail-update'),
]
