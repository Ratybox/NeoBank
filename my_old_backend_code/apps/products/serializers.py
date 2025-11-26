from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Product, ProductImage, ProductLink, ProductLinkAnalytics
from decimal import Decimal
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

User = get_user_model()


class ProductImageSerializer(serializers.ModelSerializer):
    """Serializer for product images"""
    
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'is_main', 'alt_text', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProductLinkCalculationSerializer(serializers.Serializer):
    """Serializer to calculate link fees in real time"""
    
    base_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    custom_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    fee_bearer = serializers.ChoiceField(choices=ProductLink.FEE_CHOICES, default='seller')
    platform_fee_rate = serializers.DecimalField(max_digits=5, decimal_places=2, default=Decimal('2.50'))
    vat_rate = serializers.DecimalField(max_digits=5, decimal_places=2, default=Decimal('15.00'))
    gateway_fee_rate = serializers.DecimalField(max_digits=5, decimal_places=2, default=Decimal('2.90'))
    gateway_fixed_fee = serializers.DecimalField(max_digits=5, decimal_places=2, default=Decimal('1.00'))
    
    def to_representation(self, instance):
        """Calculate and return fees"""
        data = super().to_representation(instance)
        
        # Use custom price if provided, otherwise base price
        final_price = data.get('custom_price') or data['base_price']
        
        # Fee calculation
        platform_fee = final_price * (data['platform_fee_rate'] / 100)
        gateway_fee = (final_price * (data['gateway_fee_rate'] / 100)) + data['gateway_fixed_fee']
        platform_fee_vat = platform_fee * (data['vat_rate'] / 100)
        total_fees = platform_fee + platform_fee_vat + gateway_fee
        
        # Calculate based on who pays the fees
        if data['fee_bearer'] == 'seller':
            seller_receives = final_price - total_fees
            buyer_pays = final_price
        elif data['fee_bearer'] == 'buyer':
            seller_receives = final_price
            buyer_pays = final_price + total_fees
        else:  # split
            half_fees = total_fees / 2
            seller_receives = final_price - half_fees
            buyer_pays = final_price + half_fees
        
        return {
            'final_price': final_price,
            'platform_fee': round(platform_fee, 2),
            'platform_fee_vat': round(platform_fee_vat, 2),
            'gateway_fee': round(gateway_fee, 2),
            'total_fees': round(total_fees, 2),
            'seller_receives': round(max(seller_receives, 0), 2),
            'buyer_pays': round(buyer_pays, 2),
            'fee_bearer': data['fee_bearer']
        }


class ProductLinkSerializer(serializers.ModelSerializer):
    """Serializer for product links"""
    
    fee_calculation = serializers.SerializerMethodField()
    is_expired = serializers.ReadOnlyField()
    is_available = serializers.ReadOnlyField()
    absolute_url = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductLink
        fields = [
            'id', 'link_code', 'custom_price', 'fee_bearer',
            'platform_fee_rate', 'vat_rate', 'gateway_fee_rate', 'gateway_fixed_fee',
            'created_at', 'expiry_date', 'is_active', 'deactivated_at',
            'total_revenue', 'fee_calculation', 'is_expired', 'is_available', 'absolute_url'
        ]
        read_only_fields = [
            'id', 'link_code', 'created_at', 'deactivated_at', 'total_revenue'
        ]
    
    def get_fee_calculation(self, obj):
        """Return fee calculation for this link"""
        return obj.calculate_fees()
    
    def get_absolute_url(self, obj):
        """Return complete URL of the link"""
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.get_absolute_url())
        return obj.get_absolute_url()


class ProductLinkCreateSerializer(serializers.ModelSerializer):
    """Serializer to create a product link"""
    
    class Meta:
        model = ProductLink
        fields = [
            'custom_price', 'fee_bearer', 'platform_fee_rate', 
            'vat_rate', 'gateway_fee_rate', 'gateway_fixed_fee', 'expiry_date'
        ]
    
    def create(self, validated_data):
        """Create a new link for the product"""
        product = self.context['product']
        validated_data['product'] = product
        return super().create(validated_data)


class ProductSerializer(serializers.ModelSerializer):
    """Main serializer for products"""
    
    images = ProductImageSerializer(many=True, read_only=True)
    main_image = serializers.SerializerMethodField()
    links = ProductLinkSerializer(many=True, read_only=True)
    active_links_count = serializers.SerializerMethodField()
    seller_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'base_price',
            'created_at', 'updated_at', 'is_active', 'is_archived', 'archived_at',
            'total_sales', 'total_revenue',
            'images', 'main_image', 'links', 'active_links_count', 'seller_info'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'total_sales', 'total_revenue', 'archived_at'
        ]
    
    def get_main_image(self, obj):
        """Return the main image of the product"""
        main_image = obj.get_main_image()
        if main_image:
            return ProductImageSerializer(main_image, context=self.context).data
        return None
    
    def get_active_links_count(self, obj):
        """Return the number of active links"""
        return obj.get_active_links_count()
    
    def get_seller_info(self, obj):
        """Return seller information"""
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
            'business_name': seller.business_name or seller.full_name,
            'kyc_status': seller.kyc_status,
            'profile_image_url': profile_image_url
        }
    
    def create(self, validated_data):
        """Create a new product"""
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['seller'] = request.user
        return super().create(validated_data)


class ProductWithoutLinksSerializer(ProductSerializer):
    """Product serializer without links field for links endpoint"""
    
    class Meta(ProductSerializer.Meta):
        fields = [
            'id', 'name', 'description', 'base_price',
            'created_at', 'updated_at', 'is_active', 'is_archived', 'archived_at',
            'total_sales', 'total_revenue',
            'images', 'main_image', 'active_links_count', 'seller_info'
        ]


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer to create a product with its images"""
    
    images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=True,
        min_length=1,
        help_text="At least one image is required",
        style={'base_template': 'input.html'}  # Help for Swagger
    )
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'base_price', 'images']
        read_only_fields = ['id']
    
    def validate_images(self, value):
        """Validate uploaded images"""
        if not value:
            raise serializers.ValidationError("At least one image is required")
        
        # Limit number of images (e.g. 10)
        if len(value) > 10:
            raise serializers.ValidationError("Maximum 10 images allowed")
        
        # Check file sizes (e.g. 5MB max)
        max_size = 5 * 1024 * 1024  # 5MB
        for image in value:
            if image.size > max_size:
                raise serializers.ValidationError(
                    f"Image {image.name} is too large. Maximum size: 5MB"
                )
        
        return value
    
    def create(self, validated_data):
        """Create a product with its images"""
        images_data = validated_data.pop('images')
        request = self.context.get('request')
        
        if request and hasattr(request, 'user'):
            validated_data['seller'] = request.user
        
        # Create the product
        product = super().create(validated_data)
        
        # Create the images
        for i, image_file in enumerate(images_data):
            ProductImage.objects.create(
                product=product,
                image=image_file,
                is_main=(i == 0),  # First image is main
                order=i
            )
        
        return product
    
    def to_representation(self, instance):
        """Return complete product information after creation"""
        # Use ProductSerializer to return full product details including images
        return ProductSerializer(instance, context=self.context).data


class ProductDetailSerializer(ProductSerializer):
    """Detailed serializer for a specific product"""
    
    class Meta(ProductSerializer.Meta):
        # Includes all fields from ProductSerializer
        pass


class ProductLinkDetailSerializer(serializers.ModelSerializer):
    """Serializer to display a product link publicly"""
    
    product = ProductSerializer(read_only=True)
    fee_calculation = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductLink
        fields = [
            'link_code', 'product', 'custom_price', 'fee_bearer',
            'expiry_date', 'is_available', 'fee_calculation'
        ]
    
    def get_fee_calculation(self, obj):
        """Return fee calculation for the buyer"""
        fees = obj.calculate_fees()
        # Only show information relevant to the buyer
        return {
            'buyer_pays': fees['buyer_pays'],
            'base_amount': fees['base_amount'],
            'fee_bearer': fees['fee_bearer']
        }


class ProductLinkAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for link analytics"""
    
    class Meta:
        model = ProductLinkAnalytics
        fields = ['event_type', 'ip_address', 'user_agent', 'referrer', 'created_at']
        read_only_fields = ['created_at']


class ProductStatsSerializer(serializers.Serializer):
    """Serializer for seller's global statistics"""
    
    total_products = serializers.IntegerField()
    active_products = serializers.IntegerField()
    total_links = serializers.IntegerField()
    active_links = serializers.IntegerField()
    total_sales = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)


class ProductCreateSwaggerSerializer(serializers.ModelSerializer):
    """Serializer for Swagger documentation of product creation"""
    
    # For Swagger, use a text field that describes how to send images
    images_note = serializers.CharField(
        read_only=True,
        default="Send images via 'images' field in multipart/form-data",
        help_text="Use the 'images' field to send multiple image files"
    )
    
    class Meta:
        model = Product
        fields = ['name', 'description', 'base_price', 'images_note']


class RevenueGraphDataSerializer(serializers.Serializer):
    """Serializer for daily revenue graph data"""
    
    date = serializers.DateField()
    purchases = serializers.IntegerField()
    revenue = serializers.DecimalField(max_digits=12, decimal_places=2)


class SellerStatsSerializer(serializers.Serializer):
    """Serializer for seller statistics"""
    
    total_paid = serializers.CharField()
    total_shipped = serializers.CharField()
    total_delivered = serializers.CharField()
    total_confirmed = serializers.CharField()
    total_net_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_pending_orders = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_fees = serializers.DecimalField(max_digits=12, decimal_places=2)
    revenue_purchases_graph = RevenueGraphDataSerializer(many=True) 