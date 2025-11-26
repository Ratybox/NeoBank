from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Dispute
from apps.orders.models import Order

User = get_user_model()


class DisputeCreateSerializer(serializers.Serializer):
    """Serializer for creating disputes"""
    
    order_id = serializers.CharField(write_only=True)
    dispute_reason = serializers.CharField(max_length=200)
    description = serializers.CharField()
    
    def validate_order_id(self, value):
        """Validate that order exists and belongs to the user"""
        request = self.context.get('request')
        try:
            order = Order.objects.get(id=value, buyer=request.user)
            return value
        except Order.DoesNotExist:
            raise serializers.ValidationError("Order not found or does not belong to you")
    
    def validate(self, attrs):
        """Validate that order can be disputed"""
        request = self.context.get('request')
        order_id = attrs.get('order_id')
        
        try:
            order = Order.objects.get(id=order_id)
            if not order.can_be_disputed:
                raise serializers.ValidationError(
                    "Order cannot be disputed in current status or already has a dispute"
                )
        except Order.DoesNotExist:
            raise serializers.ValidationError("Invalid order")
        
        return attrs
    
    def create(self, validated_data):
        """Create dispute"""
        request = self.context.get('request')
        order_id = validated_data.pop('order_id')
        
        order = Order.objects.get(id=order_id)
        
        # Create dispute using the order method
        dispute = order.create_dispute(
            dispute_reason=validated_data['dispute_reason'],
            description=validated_data['description'],
            created_by=request.user
        )
        
        # Send email notification to admin
        self.send_admin_notification(dispute)
        
        return dispute
    
    def send_admin_notification(self, dispute):
        """Send email notification to admin about new dispute"""
        from django.core.mail import send_mail
        from django.conf import settings
        
        try:
            subject = f"New Order Dispute Created - Order {str(dispute.order.id)[:8]}"
            message = f"""
            A new dispute has been created:
            
            Dispute ID: {dispute.id}
            Order ID: {dispute.order.id}
            Product: {dispute.order.product.name}
            Buyer: {dispute.buyer.full_name or dispute.buyer.username}
            Seller: {dispute.seller.full_name or dispute.seller.business_name or dispute.seller.username}
            
            Dispute Reason: {dispute.dispute_reason}
            Description: {dispute.description}
            
            Created: {dispute.created_at.strftime('%Y-%m-%d %H:%M')}
            
            Please review this dispute in the admin panel.
            """
            
            admin_email = getattr(settings, 'ADMIN_DISPUTE_EMAIL', settings.DEFAULT_FROM_EMAIL)
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [admin_email],
                fail_silently=True
            )
        except Exception as e:
            # Log the error but don't fail the request
            print(f"Failed to send admin notification: {e}")


class DisputeInfoSerializer(serializers.ModelSerializer):
    """Serializer for dispute information in order responses"""
    
    class Meta:
        model = Dispute
        fields = ['reason', 'description', 'created_at', 'resolution']
        
    def to_representation(self, instance):
        """Customize the representation"""
        data = super().to_representation(instance)
        return {
            'reason': instance.dispute_reason,
            'description': instance.description,
            'created_at': instance.created_at,
            'resolution': instance.resolution_notes if instance.status == 'resolved' else None
        }


class DisputeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for dispute management"""
    
    buyer_info = serializers.SerializerMethodField()
    seller_info = serializers.SerializerMethodField()
    order_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Dispute
        fields = [
            'id', 'dispute_reason', 'description', 'status', 'resolution',
            'resolution_notes', 'created_at', 'resolved_at',
            'buyer_info', 'seller_info', 'order_info'
        ]
        read_only_fields = [
            'id', 'created_at', 'resolved_at', 'buyer_info', 'seller_info', 'order_info'
        ]
    
    def get_buyer_info(self, obj):
        """Get buyer information"""
        buyer = obj.buyer
        profile_image_url = None
        if buyer.profile_image and hasattr(buyer.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                profile_image_url = request.build_absolute_uri(buyer.profile_image.url)
            else:
                profile_image_url = buyer.profile_image.url
                
        return {
            'id': buyer.id,
            'username': buyer.username,
            'full_name': buyer.full_name,
            'email': buyer.email,
            'profile_image_url': profile_image_url
        }
    
    def get_seller_info(self, obj):
        """Get seller information"""
        seller = obj.seller
        profile_image_url = None
        if seller.profile_image and hasattr(seller.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                profile_image_url = request.build_absolute_uri(seller.profile_image.url)
            else:
                profile_image_url = seller.profile_image.url
                
        return {
            'id': seller.id,
            'username': seller.username,
            'full_name': seller.full_name,
            'business_name': seller.business_name,
            'email': seller.email,
            'profile_image_url': profile_image_url
        }
    
    def get_order_info(self, obj):
        """Get order information"""
        order = obj.order
        return {
            'id': str(order.id),
            'product_name': order.product.name,
            'price_paid': str(order.price_paid),
            'order_date': order.date_created,
            'order_status': order.status
        }


class DisputeResolutionSerializer(serializers.ModelSerializer):
    """Serializer for resolving disputes (admin only)"""
    
    resolution = serializers.ChoiceField(choices=Dispute.RESOLUTION_CHOICES)
    resolution_notes = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = Dispute
        fields = ['resolution', 'resolution_notes']
    
    def update(self, instance, validated_data):
        """Resolve the dispute"""
        request = self.context.get('request')
        
        # Resolve using the model method
        instance.resolve_dispute(
            resolution=validated_data['resolution'],
            resolved_by=request.user,
            resolution_notes=validated_data.get('resolution_notes', '')
        )
        
        # Send email notifications to both parties
        self.send_resolution_notifications(instance)
        
        return instance
    
    def send_resolution_notifications(self, dispute):
        """Send email notifications to buyer and seller about resolution"""
        from django.core.mail import send_mail
        from django.conf import settings
        
        try:
            subject = f"Dispute Resolved - Order {str(dispute.order.id)[:8]}"
            
            # Email to buyer
            buyer_message = f"""
            Dear {dispute.buyer.full_name or dispute.buyer.username},
            
            Your dispute has been resolved:
            
            Order ID: {dispute.order.id}
            Product: {dispute.order.product.name}
            Dispute Reason: {dispute.dispute_reason}
            
            Resolution: {dispute.get_resolution_display()}
            Notes: {dispute.resolution_notes or 'No additional notes'}
            
            Resolved on: {dispute.resolved_at.strftime('%Y-%m-%d %H:%M')}
            
            Thank you for using our platform.
            
            Best regards,
            Rabit Team
            """
            
            # Email to seller
            seller_message = f"""
            Dear {dispute.seller.full_name or dispute.seller.business_name or dispute.seller.username},
            
            A dispute for your order has been resolved:
            
            Order ID: {dispute.order.id}
            Product: {dispute.order.product.name}
            Buyer: {dispute.buyer.full_name or dispute.buyer.username}
            
            Resolution: {dispute.get_resolution_display()}
            Notes: {dispute.resolution_notes or 'No additional notes'}
            
            Resolved on: {dispute.resolved_at.strftime('%Y-%m-%d %H:%M')}
            
            Thank you for selling on our platform.
            
            Best regards,
            Rabit Team
            """
            
            # Send emails
            if dispute.buyer.email:
                send_mail(
                    subject,
                    buyer_message,
                    settings.DEFAULT_FROM_EMAIL,
                    [dispute.buyer.email],
                    fail_silently=True
                )
            
            if dispute.seller.email:
                send_mail(
                    subject,
                    seller_message,
                    settings.DEFAULT_FROM_EMAIL,
                    [dispute.seller.email],
                    fail_silently=True
                )
                
        except Exception as e:
            # Log the error but don't fail the request
            print(f"Failed to send resolution notifications: {e}") 