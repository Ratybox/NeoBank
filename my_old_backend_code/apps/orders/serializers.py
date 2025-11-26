from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Order
from apps.products.models import Product

User = get_user_model()


class SellerInfoSerializer(serializers.ModelSerializer):
    """Serializer for seller information in buyer orders"""
    
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'full_name', 'business_name', 'email', 'phone', 'profile_image_url']
        read_only_fields = ['id', 'username', 'full_name', 'business_name', 'email', 'phone', 'profile_image_url']
    
    def get_profile_image_url(self, obj):
        """Get the profile image URL"""
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None


class BuyerInfoSerializer(serializers.ModelSerializer):
    """Serializer for buyer information in seller orders"""
    
    shipping_address = serializers.CharField(source='full_name', read_only=True, allow_blank=True)
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'full_name', 'email', 'phone', 'shipping_address', 'profile_image_url']
        read_only_fields = ['id', 'username', 'full_name', 'email', 'phone', 'shipping_address', 'profile_image_url']
    
    def get_profile_image_url(self, obj):
        """Get the profile image URL"""
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None


class ProductInfoSerializer(serializers.ModelSerializer):
    """Serializer for product information in orders"""
    
    main_image = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'base_price', 'description', 'main_image']
        read_only_fields = ['id', 'name', 'base_price', 'description', 'main_image']
    
    def get_main_image(self, obj):
        """Get the main image URL for the product"""
        main_image = obj.get_main_image()
        if main_image and main_image.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(main_image.image.url)
            return main_image.image.url
        return None

class OrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new orders"""
    
    product_id = serializers.IntegerField(write_only=True)
    price_payed = serializers.DecimalField(max_digits=10, decimal_places=2, write_only=True)
    payment_link_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    class Meta:
        model = Order
        fields = [
            'product_id', 'price_payed', 'method_of_payment', 'type_of_payment', 'payment_link_code'
        ]
        
    def validate_product_id(self, value):
        """Validate that product exists and is active"""
        try:
            product = Product.objects.get(id=value, is_active=True)
            return value
        except Product.DoesNotExist:
            raise serializers.ValidationError("Product not found or inactive")
    
    def validate_payment_link_code(self, value):
        """Validate that payment link exists and is available"""
        if value:
            try:
                from apps.products.models import ProductLink
                link = ProductLink.objects.get(link_code=value)
                if not link.is_available:
                    raise serializers.ValidationError("Payment link is not available")
                return value
            except ProductLink.DoesNotExist:
                raise serializers.ValidationError("Payment link not found")
        return value
    
    def validate(self, attrs):
        """Validate order data"""
        product_id = attrs.get('product_id')
        price_payed = attrs.get('price_payed')
        payment_link_code = attrs.get('payment_link_code')
        
        # Get product to validate price
        try:
            product = Product.objects.get(id=product_id)
            # You might want to add price validation logic here
            # For now, we'll accept any positive price
            if price_payed <= 0:
                raise serializers.ValidationError("Price must be positive")
            
            # If payment link is provided, validate it belongs to the product
            if payment_link_code:
                from apps.products.models import ProductLink
                link = ProductLink.objects.get(link_code=payment_link_code)
                if link.product != product:
                    raise serializers.ValidationError("Payment link does not belong to this product")
                
        except Product.DoesNotExist:
            raise serializers.ValidationError("Invalid product")
        
        return attrs
    
    def create(self, validated_data):
        """Create order with buyer from request user"""
        request = self.context.get('request')
        buyer = request.user
        
        # Get product and set seller
        product_id = validated_data.pop('product_id')
        price_payed = validated_data.pop('price_payed')
        payment_link_code = validated_data.pop('payment_link_code', None)
        
        product = Product.objects.get(id=product_id)
        
        # Get payment link if provided
        payment_link = None
        if payment_link_code:
            from apps.products.models import ProductLink
            payment_link = ProductLink.objects.get(link_code=payment_link_code)
        
        # Create order
        order = Order.objects.create(
            buyer=buyer,
            seller=product.seller,
            product=product,
            price_paid=price_payed,
            payment_link=payment_link,
            **validated_data
        )
        
        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating order status (seller only)"""
    
    delivery_company = serializers.CharField(required=False, allow_blank=True)
    ref_number = serializers.CharField(required=False, allow_blank=True)
    other_info = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = Order
        fields = ['status', 'delivery_company', 'ref_number', 'other_info']
        
    def validate_status(self, value):
        """Validate status transition"""
        instance = self.instance
        
        valid_transitions = {
            'paid': ['shipped'],
            'shipped': ['delivered'],
            'delivered': []
        }
        
        current_status = instance.status
        if value not in valid_transitions.get(current_status, []):
            raise serializers.ValidationError(
                f"Invalid status transition from {current_status} to {value}"
            )
        
        return value
    
    def validate(self, attrs):
        """Validate delivery information for shipped status"""
        status = attrs.get('status')
        
        if status == 'shipped':
            delivery_company = attrs.get('delivery_company')
            if not delivery_company:
                raise serializers.ValidationError(
                    "Delivery company is required when marking order as shipped"
                )
        
        return attrs
    
    def update(self, instance, validated_data):
        """Update order with delivery information"""
        status = validated_data.get('status')
        
        if status == 'shipped':
            # Use the ship_order method to handle the update
            instance.ship_order(
                delivery_company=validated_data.get('delivery_company'),
                ref_number=validated_data.get('ref_number'),
                other_info=validated_data.get('other_info')
            )
        elif status == 'delivered':
            instance.mark_delivered()
        
        return instance


class OrderDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for order retrieval"""
    
    product = ProductInfoSerializer(read_only=True)
    seller = SellerInfoSerializer(read_only=True)
    buyer = BuyerInfoSerializer(read_only=True)
    
    payment_info = serializers.SerializerMethodField()
    delivery_info = serializers.SerializerMethodField()
    dispute_info = serializers.SerializerMethodField()
    order_id = serializers.CharField(source='id', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'order_id', 'product', 'seller', 'buyer', 'status',
            'date_created', 'payment_info', 'delivery_info',
            'dispute_info', 'is_confirmed_by_buyer', 'notes'
        ]
        read_only_fields = [
            'order_id', 'product', 'seller', 'buyer', 'status',
            'date_created', 'is_confirmed_by_buyer', 'notes'
        ]
    
    def get_payment_info(self, obj):
        """Get payment information"""
        return {
            'amount': str(obj.price_paid),
            'method': obj.method_of_payment,
            'type': obj.type_of_payment
        }
    
    def get_delivery_info(self, obj):
        """Get delivery information"""
        return {
            'company': obj.delivery_company or '',
            'ref_number': obj.ref_number or '',
            'other_info': obj.other_info or ''
        }
    
    def get_dispute_info(self, obj):
        """Get dispute information if order is disputed"""
        if obj.status == 'disputed' and hasattr(obj, 'dispute'):
            dispute = obj.dispute
            return {
                'reason': dispute.dispute_reason,
                'description': dispute.description,
                'created_at': dispute.created_at,
                'resolution': dispute.resolution_notes if dispute.status == 'resolved' else None
            }
        return None


class BuyerOrderSerializer(OrderDetailSerializer):
    """Serializer for buyer's order view (excludes buyer info, includes seller)"""
    
    class Meta(OrderDetailSerializer.Meta):
        fields = [
            'order_id', 'product', 'seller', 'status',
            'date_created', 'payment_info', 'delivery_info',
            'dispute_info', 'is_confirmed_by_buyer', 'notes'
        ]


class SellerOrderSerializer(OrderDetailSerializer):
    """Serializer for seller's order view (excludes seller info, includes buyer)"""
    
    class Meta(OrderDetailSerializer.Meta):
        fields = [
            'order_id', 'product', 'buyer', 'status',
            'date_created', 'payment_info', 'delivery_info',
            'dispute_info', 'is_confirmed_by_buyer', 'notes'
        ]


class OrderConfirmationSerializer(serializers.Serializer):
    """Serializer for order confirmation"""
    
    confirmed = serializers.BooleanField(default=True, read_only=True)
    message = serializers.CharField(read_only=True)
    
    def validate(self, attrs):
        """Validate that order can be confirmed"""
        order = self.context.get('order')
        
        if not order.can_be_confirmed:
            raise serializers.ValidationError(
                "Order cannot be confirmed in current status or already confirmed"
            )
        
        return attrs
