from django.shortcuts import render
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Dispute
from .serializers import (
    DisputeCreateSerializer,
    DisputeDetailSerializer,
    DisputeResolutionSerializer
)
from .email_service import DisputeEmailService


class DisputeCreateView(generics.CreateAPIView):
    """
    Create a new dispute for an order (buyer only)
    """
    serializer_class = DisputeCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        tags=['Disputes'],
        operation_summary="Create a new dispute",
        operation_description="Creates a new dispute for an order. Only buyers can create disputes. Changes order status to 'disputed' and sends email notification to admin.",
        request_body=DisputeCreateSerializer,
        responses={
            200: openapi.Response(
                description="Dispute created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'dispute_id': openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            400: "Bad Request - Invalid data or order cannot be disputed",
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Buyer access only",
            404: "Order not found"
        }
    )
    def post(self, request, *args, **kwargs):
        # Check if user is a buyer
        if request.user.user_type != 'buyer':
            return Response(
                {'error': 'Only buyers can create disputes'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        dispute = serializer.save()
        
        # Envoyer notification email à l'admin
        try:
            DisputeEmailService.send_dispute_created_notification(dispute)
        except Exception as e:
            # Log l'erreur mais ne pas faire échouer la création du dispute
            print(f"Erreur envoi email admin pour dispute {dispute.id}: {e}")
        
        # Envoyer notification email au vendeur
        try:
            DisputeEmailService.send_dispute_created_seller_notification(dispute)
        except Exception as e:
            # Log l'erreur mais ne pas faire échouer la création du dispute
            print(f"Erreur envoi email vendeur pour dispute {dispute.id}: {e}")
        
        return Response({
            'message': 'Dispute created successfully',
            'dispute_id': str(dispute.id)
        }, status=status.HTTP_200_OK)


class DisputeListView(generics.ListAPIView):
    """
    List all disputes (admin only)
    """
    serializer_class = DisputeDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        tags=['Disputes'],
        operation_summary="List all disputes",
        operation_description="Lists all disputes in the system. Admin access only.",
        responses={
            200: DisputeDetailSerializer(many=True),
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Admin access only"
        }
    )
    def get_queryset(self):
        # Only admins can view all disputes
        if not self.request.user.is_staff:
            return Dispute.objects.none()
        
        return Dispute.objects.select_related(
            'order', 'order__product', 'order__buyer', 'order__seller'
        ).order_by('-created_at')


class DisputeDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update specific dispute (admin only)
    """
    serializer_class = DisputeDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'
    
    @swagger_auto_schema(
        tags=['Disputes'],
        operation_summary="Get dispute details",
        operation_description="Retrieve detailed information about a specific dispute. Admin access only.",
        responses={
            200: DisputeDetailSerializer,
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Admin access only",
            404: "Dispute not found"
        }
    )
    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=['Disputes'],
        operation_summary="Resolve dispute",
        operation_description="Resolve a dispute by choosing to refund buyer or release payment to seller. Admin access only. Sends email notifications to both parties.",
        request_body=DisputeResolutionSerializer,
        responses={
            200: DisputeDetailSerializer,
            400: "Bad Request - Invalid resolution data",
            401: "Unauthorized - Authentication required",
            403: "Forbidden - Admin access only",
            404: "Dispute not found"
        }
    )
    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)
    
    def get_queryset(self):
        # Only admins can access disputes
        if not self.request.user.is_staff:
            return Dispute.objects.none()
        
        return Dispute.objects.select_related(
            'order', 'order__product', 'order__buyer', 'order__seller'
        )
    
    def get_serializer_class(self):
        """Return appropriate serializer based on method"""
        if self.request.method == 'PATCH':
            return DisputeResolutionSerializer
        return DisputeDetailSerializer
    
    def update(self, request, *args, **kwargs):
        # Check if user is admin
        if not request.user.is_staff:
            return Response(
                {'error': 'Only admins can resolve disputes'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        instance = self.get_object()
        
        if instance.status == 'resolved':
            return Response(
                {'error': 'Dispute is already resolved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        updated_dispute = serializer.save()
        
        # Envoyer notification email aux parties concernées
        try:
            DisputeEmailService.send_dispute_resolved_notification(updated_dispute)
        except Exception as e:
            # Log l'erreur mais ne pas faire échouer la résolution
            print(f"Erreur envoi email résolution pour dispute {updated_dispute.id}: {e}")
        
        # Return updated dispute details
        response_serializer = DisputeDetailSerializer(updated_dispute)
        return Response(response_serializer.data)


@swagger_auto_schema(
    tags=['Disputes'],
    method='get',
    operation_summary="Get dispute statistics",
    operation_description="Get statistics about disputes in the system. Admin access only.",
    responses={
        200: openapi.Response(
            description="Dispute statistics",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'total_disputes': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'open_disputes': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'resolved_disputes': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'refunded_disputes': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'released_disputes': openapi.Schema(type=openapi.TYPE_INTEGER),
                }
            )
        ),
        401: "Unauthorized - Authentication required",
        403: "Forbidden - Admin access only"
    }
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dispute_statistics(request):
    """
    Get dispute statistics (admin only)
    """
    # Check if user is admin
    if not request.user.is_staff:
        return Response(
            {'error': 'Only admins can view dispute statistics'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Calculate statistics
    total_disputes = Dispute.objects.count()
    open_disputes = Dispute.objects.filter(status='open').count()
    resolved_disputes = Dispute.objects.filter(status='resolved').count()
    refunded_disputes = Dispute.objects.filter(
        status='resolved', 
        resolution='refund_buyer'
    ).count()
    released_disputes = Dispute.objects.filter(
        status='resolved', 
        resolution='release_seller'
    ).count()
    
    return Response({
        'total_disputes': total_disputes,
        'open_disputes': open_disputes,
        'resolved_disputes': resolved_disputes,
        'refunded_disputes': refunded_disputes,
        'released_disputes': released_disputes,
    })


@swagger_auto_schema(
    tags=['Disputes'],
    method='get',
    operation_summary="Get user's disputes",
    operation_description="Get disputes created by the authenticated user (buyer only).",
    responses={
        200: DisputeDetailSerializer(many=True),
        401: "Unauthorized - Authentication required",
        403: "Forbidden - Buyer access only"
    }
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_disputes(request):
    """
    Get disputes for the authenticated user (buyer only)
    """
    # Check if user is a buyer
    if request.user.user_type != 'buyer':
        return Response(
            {'error': 'Only buyers can view their disputes'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    disputes = Dispute.objects.filter(created_by=request.user).select_related(
        'order', 'order__product', 'order__buyer', 'order__seller'
    ).order_by('-created_at')
    
    serializer = DisputeDetailSerializer(disputes, many=True)
    return Response(serializer.data)
