from django.shortcuts import render
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Order
from .serializers import (
    OrderCreateSerializer,
    OrderStatusUpdateSerializer,
    BuyerOrderSerializer,
    SellerOrderSerializer,
    OrderConfirmationSerializer,
    OrderDetailSerializer
)
from .email_service import OrderEmailService


class OrderCreateView(generics.CreateAPIView):
    """
    Create a new order after successful payment
    """
    serializer_class = OrderCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        tags=['Orders'],
        operation_summary="Create a new order",
        operation_description="Creates a new order after successful payment. Automatically generates purchase date, stores order with product ID, buyer info, and payment data. Sets initial status to 'paid'.",
        request_body=OrderCreateSerializer,
        responses={
            201: OrderDetailSerializer,
            400: "Bad Request - Invalid data",
            401: "Unauthorized - Authentication required",
            404: "Product not found"
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check if user is a buyer
        if request.user.user_type != 'buyer':
            return Response(
                {'error': 'Only buyers can create orders'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        order = serializer.save()
        
        # Envoyer notification email au vendeur
        try:
            OrderEmailService.send_order_created_notification(order)
        except Exception as e:
            # Log l'erreur mais ne pas faire échouer la création de la commande
            print(f"Erreur envoi email vendeur pour commande {order.id}: {e}")
        
        # Return order details with seller information
        response_serializer = OrderDetailSerializer(order)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class BuyerOrdersView(generics.ListAPIView):
    """
    Retrieve all orders for the authenticated buyer with seller information
    """
    serializer_class = BuyerOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        tags=['Orders'],
        operation_summary="Get buyer orders",
        operation_description="Retrieves all orders for the authenticated buyer with seller information.",
        responses={
            200: BuyerOrderSerializer(many=True),
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Buyer access only"
        }
    )
    def get_queryset(self):
        # Ensure only buyers can access this endpoint
        if self.request.user.user_type != 'buyer':
            return Order.objects.none()
        
        return Order.objects.filter(buyer=self.request.user).select_related(
            'product', 'seller', 'buyer'
        ).order_by('-date_created')


class SellerOrdersView(generics.ListAPIView):
    """
    Retrieve all orders for the authenticated seller with buyer information
    """
    serializer_class = SellerOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        tags=['Orders'],
        operation_summary="Get seller orders",
        operation_description="Retrieves all orders for the authenticated seller with buyer information.",
        responses={
            200: SellerOrderSerializer(many=True),
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Seller access only"
        }
    )
    def get_queryset(self):
        # Ensure only sellers can access this endpoint
        if self.request.user.user_type != 'seller':
            return Order.objects.none()
        
        return Order.objects.filter(seller=self.request.user).select_related(
            'product', 'seller', 'buyer'
        ).order_by('-date_created')





@swagger_auto_schema(
    tags=['Orders'],
    method='post',
    operation_summary="Confirm order receipt",
    operation_description="Buyer confirms product receipt. If confirmed: releases escrow funds to seller immediately. Sends email to seller upon confirmation.",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={}
    ),
    responses={
        200: OrderConfirmationSerializer,
        400: "Bad Request - Order cannot be confirmed",
        401: "Unauthorized - Authentication required",
        403: "Forbidden - Buyer access only",
        404: "Order not found"
    }
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def confirm_order_receipt(request, order_id):
    """
    Buyer confirms product receipt
    """
    # Check if user is a buyer
    if request.user.user_type != 'buyer':
        return Response(
            {'error': 'Only buyers can confirm orders'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get order
    order = get_object_or_404(Order, id=order_id, buyer=request.user)
    
    # Validate confirmation
    serializer = OrderConfirmationSerializer(data={}, context={'order': order})
    serializer.is_valid(raise_exception=True)
    
    # Confirm the order
    order.confirm_receipt()
    
    # Send email to seller
    OrderEmailService.send_order_confirmation_notification(order)
    
    return Response({
        'confirmed': True,
        'message': 'Order confirmed successfully. Funds have been released to the seller.'
    })


def send_confirmation_email_to_seller(order):
    """Send email notification to seller about order confirmation"""
    # Cette fonction est maintenue pour la compatibilité mais utilise maintenant le service email
    OrderEmailService.send_order_confirmation_notification(order)


# Additional utility views

class OrderDetailAndUpdateView(generics.RetrieveUpdateAPIView):
    """
    Retrieve specific order details or update order status
    """
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    http_method_names = ['get', 'patch']
    
    @swagger_auto_schema(
        tags=['Orders'],
        operation_summary="Get order details",
        operation_description="Retrieve detailed information about a specific order. Users can only access their own orders.",
        responses={
            200: OrderDetailSerializer,
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Access denied",
            404: "Order not found"
        }
    )
    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=['Orders'],
        operation_summary="Update order status",
        operation_description="Allows seller to update order status. Validates status transition (paid → shipped → delivered). Sends email notification on status change. For 'shipped' status: stores delivery information.",
        request_body=OrderStatusUpdateSerializer,
        responses={
            200: OrderDetailSerializer,
            400: "Bad Request - Invalid status transition",
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Seller access only",
            404: "Order not found"
        }
    )
    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)
    
    def get_queryset(self):
        # Users can only access their own orders
        user = self.request.user
        if user.user_type == 'buyer':
            return Order.objects.filter(buyer=user).select_related('product', 'seller', 'buyer')
        elif user.user_type == 'seller':
            return Order.objects.filter(seller=user).select_related('product', 'seller', 'buyer')
        else:
            return Order.objects.none()
    
    def get_serializer_class(self):
        """Return appropriate serializer based on method and user type"""
        if self.request.method == 'PATCH':
            # Only sellers can update orders
            if self.request.user.user_type != 'seller':
                return OrderDetailSerializer  # Will fail validation
            return OrderStatusUpdateSerializer
        else:  # GET method
            user = self.request.user
            if user.user_type == 'buyer':
                return BuyerOrderSerializer
            elif user.user_type == 'seller':
                return SellerOrderSerializer
            return OrderDetailSerializer
    
    def update(self, request, *args, **kwargs):
        # Check if user is a seller for updates
        if request.user.user_type != 'seller':
            return Response(
                {'error': 'Only sellers can update order status'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        old_status = instance.status
        updated_order = serializer.save()
        new_status = updated_order.status
        
        # Send email notification to buyer if status changed
        if old_status != new_status:
            OrderEmailService.send_status_update_notification(updated_order, old_status, new_status)
        
        # Return updated order details
        response_serializer = OrderDetailSerializer(updated_order)
        return Response(response_serializer.data)
    
    def send_status_update_email(self, order, old_status, new_status):
        """Send email notification to buyer about status change"""
        # Cette fonction est maintenue pour la compatibilité mais utilise maintenant le service email
        OrderEmailService.send_status_update_notification(order, old_status, new_status)
