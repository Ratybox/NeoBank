from django.shortcuts import render
from rest_framework import generics, status, permissions, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.shortcuts import get_object_or_404
from django.db.models import Q, Sum, Count, F
from django.utils import timezone
from django.contrib.auth import get_user_model
from decimal import Decimal
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

# Swagger examples for documentation
PRODUCT_TAG = "Products"

PRODUCT_EXAMPLE = {
    "id": 1,
    "name": "Premium Headphones",
    "description": "High-quality wireless headphones with noise cancellation",
    "base_price": "299.99",
    "created_at": "2024-01-15T10:30:00.000Z",
    "updated_at": "2024-01-15T10:30:00.000Z",
    "is_active": True,
    "total_sales": 15,
    "total_revenue": "4499.85",
    "images": [
        {
            "id": 1,
            "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
            "is_main": True,
            "alt_text": "Premium headphones front view",
            "order": 0,
            "created_at": "2024-01-15T10:30:00.000Z"
        }
    ],
    "main_image": {
        "id": 1,
        "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
        "is_main": True,
        "alt_text": "Premium headphones front view",
        "order": 0,
        "created_at": "2024-01-15T10:30:00.000Z"
    },
    "active_links_count": 3,
    "seller_info": {
        "id": 1,
        "username": "tech_seller",
        "business_name": "Tech Store SA",
        "kyc_status": "approved"
    }
}

PRODUCT_LINK_EXAMPLE = {
    "id": 1,
    "link_code": "abc-def-123",
    "custom_price": "250.00",
    "fee_bearer": "seller",
    "platform_fee_rate": "2.50",
    "vat_rate": "15.00",
    "gateway_fee_rate": "2.90",
    "gateway_fixed_fee": "1.00",
    "created_at": "2024-01-15T10:30:00.000Z",
    "expiry_date": "2024-02-15T10:30:00.000Z",
    "is_active": True,
    "deactivated_at": None,
    "total_revenue": "750.00",
    "fee_calculation": {
        "base_amount": 250.00,
        "platform_fee": 6.25,
        "platform_fee_vat": 0.94,
        "gateway_fee": 8.25,
        "total_fees": 15.44,
        "seller_receives": 234.56,
        "buyer_pays": 250.00,
        "fee_bearer": "seller"
    },
    "is_expired": False,
    "is_available": True,
    "absolute_url": "http://localhost:8000/api/products/link/abc-def-123/"
}

from .models import Product, ProductImage, ProductLink, ProductLinkAnalytics
from .serializers import (
    ProductSerializer, ProductCreateSerializer, ProductDetailSerializer,
    ProductLinkSerializer, ProductLinkCreateSerializer, ProductLinkDetailSerializer,
    ProductImageSerializer, ProductLinkCalculationSerializer, ProductStatsSerializer,
    ProductLinkAnalyticsSerializer, ProductCreateSwaggerSerializer, ProductWithoutLinksSerializer
)

User = get_user_model()


class IsSellerOrReadOnly(permissions.BasePermission):
    """Custom permission for sellers"""
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.user_type == 'seller'
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        # If the object is a Product, check obj.seller
        if hasattr(obj, "seller"):
            return obj.seller == request.user
        # If the object is a ProductLink, check obj.product.seller
        if hasattr(obj, "product") and hasattr(obj.product, "seller"):
            return obj.product.seller == request.user
        return False


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet for product management"""
    
    serializer_class = ProductSerializer
    permission_classes = [IsSellerOrReadOnly]
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    
    def get_queryset(self):
        """Return products according to user"""
        if self.request.user.is_authenticated and self.request.user.user_type == 'seller':
            # Sellers see all their products including archived ones
            return Product.objects.filter(seller=self.request.user).prefetch_related(
                'images', 'links'
            )
        # Public users only see active and non-archived products
        return Product.objects.filter(
            is_active=True, 
            is_archived=False
        ).prefetch_related('images', 'links')
    
    def get_serializer_class(self):
        """Return appropriate serializer according to action"""
        if self.action == 'create':
            if getattr(self.request, '_request', None) and 'swagger' in str(self.request._request):
                return ProductCreateSwaggerSerializer
            return ProductCreateSerializer
        elif self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer
    
    def perform_create(self, serializer):
        """Create product with current user as seller"""
        serializer.save(seller=self.request.user)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="List all products",
        operation_description="Get a paginated list of all products. Sellers see their own products, others see only active products.",
        responses={
            200: openapi.Response(
                description="List of products",
                examples={
                    "application/json": {
                        "count": 25,
                        "next": "http://localhost:8000/api/products/products/?page=2",
                        "previous": None,
                        "results": [PRODUCT_EXAMPLE]
                    }
                }
            )
        }
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Create a new product",
        operation_description="Create a new product with images. Only sellers can create products. Send as multipart/form-data with 'name', 'description', 'base_price' as text fields and 'images' as file uploads. Returns the complete product information including the generated ID for tracking.",
        responses={
            201: openapi.Response(
                description="Product created successfully with ID for tracking",
                examples={
                    "application/json": PRODUCT_EXAMPLE
                }
            ),
            400: openapi.Response(
                description="Validation error",
                examples={
                    "application/json": {
                        "name": ["This field is required."],
                        "images": ["At least one image is required"]
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            )
        }
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Get product details",
        operation_description="Retrieve detailed information about a specific product.",
        responses={
            200: openapi.Response(
                description="Product details",
                examples={
                    "application/json": PRODUCT_EXAMPLE
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Update product",
        operation_description="Update a product. Only the owner can update their products.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'name': openapi.Schema(type=openapi.TYPE_STRING, description='Product name'),
                'description': openapi.Schema(type=openapi.TYPE_STRING, description='Product description'),
                'base_price': openapi.Schema(type=openapi.TYPE_STRING, description='Base price in SAR'),
                'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN, description='Product active status')
            }
        ),
        responses={
            200: openapi.Response(
                description="Product updated successfully",
                examples={
                    "application/json": PRODUCT_EXAMPLE
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Partially update product",
        operation_description="Partially update a product. Only the owner can update their products.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'name': openapi.Schema(type=openapi.TYPE_STRING, description='Product name'),
                'description': openapi.Schema(type=openapi.TYPE_STRING, description='Product description'),
                'base_price': openapi.Schema(type=openapi.TYPE_STRING, description='Base price in SAR'),
                'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN, description='Product active status')
            }
        ),
        responses={
            200: openapi.Response(
                description="Product updated successfully",
                examples={
                    "application/json": PRODUCT_EXAMPLE
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Archive product",
        operation_description="Archive a product instead of deleting it. Archived products preserve all orders and disputes but are no longer publicly visible. Only the owner can archive their products.",
        responses={
            200: openapi.Response(
                description="Product archived successfully",
                examples={
                    "application/json": {
                        "message": "Product archived successfully",
                        "archived_at": "2024-01-15T12:30:00.000Z"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def destroy(self, request, *args, **kwargs):
        """Archive product instead of deleting it"""
        product = self.get_object()
        
        # Archive the product using the model method
        product.archive()
        
        return Response({
            'message': 'Product archived successfully',
            'archived_at': product.archived_at
        }, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Unarchive product",
        operation_description="Restore an archived product to active status. Only the product owner can unarchive their products.",
        method='post',
        responses={
            200: openapi.Response(
                description="Product unarchived successfully",
                examples={
                    "application/json": {
                        "message": "Product unarchived successfully"
                    }
                }
            ),
            400: openapi.Response(
                description="Product not archived",
                examples={
                    "application/json": {
                        "error": "This product is not archived"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only unarchive your own products"
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['post'])
    def unarchive(self, request, pk=None):
        """Unarchive a product"""
        product = self.get_object()
        
        # Check that user is the owner
        if product.seller != request.user:
            return Response(
                {'error': 'You can only unarchive your own products'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not product.is_archived:
            return Response(
                {'error': 'This product is not archived'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Unarchive the product
        product.unarchive()
        
        return Response({'message': 'Product unarchived successfully'})
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Create product link",
        operation_description="Create a new payment link for the product. Only the product owner can create links.",
        method='post',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'custom_price': openapi.Schema(type=openapi.TYPE_STRING, description='Custom price (optional, uses base price if not provided)'),
                'fee_bearer': openapi.Schema(type=openapi.TYPE_STRING, description='Who pays the fees', enum=['seller', 'buyer', 'split']),
                'platform_fee_rate': openapi.Schema(type=openapi.TYPE_STRING, description='Platform fee rate (default: 2.50)'),
                'vat_rate': openapi.Schema(type=openapi.TYPE_STRING, description='VAT rate (default: 15.00)'),
                'gateway_fee_rate': openapi.Schema(type=openapi.TYPE_STRING, description='Gateway fee rate (default: 2.90)'),
                'gateway_fixed_fee': openapi.Schema(type=openapi.TYPE_STRING, description='Gateway fixed fee (default: 1.00)'),
                'expiry_date': openapi.Schema(type=openapi.TYPE_STRING, format=openapi.FORMAT_DATETIME, description='Link expiry date (default: 30 days from now)')
            },
            example={
                "custom_price": "250.00",
                "fee_bearer": "seller",
                "expiry_date": "2024-02-15T10:30:00Z"
            }
        ),
        responses={
            201: openapi.Response(
                description="Link created successfully",
                examples={
                    "application/json": PRODUCT_LINK_EXAMPLE
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only create links for your own products"
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['post'])
    def create_link(self, request, pk=None):
        """Create a new link for this product"""
        product = self.get_object()
        
        # Check that user is the owner
        if product.seller != request.user:
            return Response(
                {'error': 'You can only create links for your own products'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductLinkCreateSerializer(
            data=request.data,
            context={'product': product, 'request': request}
        )
        
        if serializer.is_valid():
            link = serializer.save()
            return Response(
                ProductLinkSerializer(link, context={'request': request}).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Get product links",
        operation_description="Get all payment links for the product with product information. Only the product owner can view links.",
        method='get',
        responses={
            200: openapi.Response(
                description="Product links with product information",
                examples={
                    "application/json": {
                        "product": {
                            "id": 1,
                            "name": "Premium Headphones",
                            "description": "High-quality wireless headphones",
                            "base_price": "299.99",
                            "created_at": "2024-01-15T10:30:00.000Z",
                            "updated_at": "2024-01-15T10:30:00.000Z",
                            "is_active": True,
                            "total_sales": 15,
                            "total_revenue": "4499.85",
                            "images": [
                                {
                                    "id": 1,
                                    "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
                                    "is_main": True,
                                    "alt_text": "Premium headphones front view",
                                    "order": 0,
                                    "created_at": "2024-01-15T10:30:00.000Z"
                                }
                            ],
                            "main_image": {
                                "id": 1,
                                "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
                                "is_main": True,
                                "alt_text": "Premium headphones front view",
                                "order": 0,
                                "created_at": "2024-01-15T10:30:00.000Z"
                            },
                            "active_links_count": 3,
                            "seller_info": {
                                "id": 1,
                                "username": "tech_seller",
                                "business_name": "Tech Store SA",
                                "kyc_status": "approved"
                            }
                        },
                        "links": [PRODUCT_LINK_EXAMPLE]
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only view links for your own products"
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['get'])
    def links(self, request, pk=None):
        """Return all links for this product with product information"""
        product = self.get_object()
        
        # Check that user is the owner
        if product.seller != request.user:
            return Response(
                {'error': 'You can only view links for your own products'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        links = product.links.all().order_by('-created_at')
        links_serializer = ProductLinkSerializer(links, many=True, context={'request': request})
        product_serializer = ProductWithoutLinksSerializer(product, context={'request': request})
        
        return Response({
            'product': product_serializer.data,
            'links': links_serializer.data
        })
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Add images to product",
        operation_description="Add new images to an existing product. Only the product owner can add images. Send as multipart/form-data with 'images' field containing the image files.",
        method='post',
        responses={
            201: openapi.Response(
                description="Images added successfully",
                examples={
                    "application/json": [
                        {
                            "id": 2,
                            "image": "http://localhost:8000/media/products/1/1/headphones_2.jpg",
                            "is_main": False,
                            "alt_text": "",
                            "order": 1,
                            "created_at": "2024-01-15T11:30:00.000Z"
                        }
                    ]
                }
            ),
            400: openapi.Response(
                description="Bad request",
                examples={
                    "application/json": {
                        "error": "No images provided"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only modify your own products"
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['post'])
    def add_images(self, request, pk=None):
        """Add images to an existing product"""
        product = self.get_object()
        
        # Check that user is the owner
        if product.seller != request.user:
            return Response(
                {'error': 'You can only modify your own products'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        images = request.FILES.getlist('images')
        if not images:
            return Response(
                {'error': 'No images provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        created_images = []
        for image in images:
            product_image = ProductImage.objects.create(
                product=product,
                image=image,
                order=product.images.count()
            )
            created_images.append(product_image)
        
        serializer = ProductImageSerializer(created_images, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Get product statistics",
        operation_description="Get statistics for a specific product. Only the product owner can view stats.",
        method='get',
        responses={
            200: openapi.Response(
                description="Product statistics",
                examples={
                    "application/json": {
                        "total_sales": 15,
                        "total_revenue": "4499.85",
                        "total_links": 5,
                        "active_links": 3
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only view stats for your own products"
                    }
                }
            ),
            404: openapi.Response(
                description="Product not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Return statistics for this product"""
        product = self.get_object()
        
        # Check that user is the owner
        if product.seller != request.user:
            return Response(
                {'error': 'You can only view stats for your own products'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        stats = {
            'total_sales': product.total_sales,
            'total_revenue': product.total_revenue,
            'total_links': product.links.count(),
            'active_links': product.links.filter(
                is_active=True, 
                expiry_date__gt=timezone.now()
            ).count()
        }
        
        return Response(stats)


class ProductLinkViewSet(viewsets.ModelViewSet):
    """ViewSet for product link management"""
    
    serializer_class = ProductLinkSerializer
    permission_classes = [IsSellerOrReadOnly]
    lookup_field = 'link_code'
    
    def get_queryset(self):
        """Return links according to user"""
        if self.request.user.is_authenticated and self.request.user.user_type == 'seller':
            return ProductLink.objects.filter(
                product__seller=self.request.user
            ).select_related('product')
        return ProductLink.objects.none()
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="List product links",
        operation_description="Get a paginated list of all product links for the authenticated seller.",
        responses={
            200: openapi.Response(
                description="List of product links",
                examples={
                    "application/json": {
                        "count": 10,
                        "next": "http://localhost:8000/api/products/links/?page=2",
                        "previous": None,
                        "results": [PRODUCT_LINK_EXAMPLE]
                    }
                }
            )
        }
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Get product link details",
        operation_description="Retrieve detailed information about a specific product link by its link code.",
        responses={
            200: openapi.Response(
                description="Product link details",
                examples={
                    "application/json": PRODUCT_LINK_EXAMPLE
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Update product link",
        operation_description="Update a product link. Only the link owner can update their links.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'custom_price': openapi.Schema(type=openapi.TYPE_STRING, description='Custom price'),
                'fee_bearer': openapi.Schema(type=openapi.TYPE_STRING, description='Who pays the fees', enum=['seller', 'buyer', 'split']),
                'platform_fee_rate': openapi.Schema(type=openapi.TYPE_STRING, description='Platform fee rate'),
                'vat_rate': openapi.Schema(type=openapi.TYPE_STRING, description='VAT rate'),
                'gateway_fee_rate': openapi.Schema(type=openapi.TYPE_STRING, description='Gateway fee rate'),
                'gateway_fixed_fee': openapi.Schema(type=openapi.TYPE_STRING, description='Gateway fixed fee'),
                'expiry_date': openapi.Schema(type=openapi.TYPE_STRING, format=openapi.FORMAT_DATETIME, description='Link expiry date'),
                'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN, description='Link active status')
            },
            example={
                "custom_price": "199.99",
                "fee_bearer": "buyer",
                "expiry_date": "2024-03-15T10:30:00Z"
            }
        ),
        responses={
            200: openapi.Response(
                description="Link updated successfully",
                examples={
                    "application/json": PRODUCT_LINK_EXAMPLE
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Partially update product link",
        operation_description="Partially update a product link. Only the link owner can update their links.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'custom_price': openapi.Schema(type=openapi.TYPE_STRING, description='Custom price'),
                'fee_bearer': openapi.Schema(type=openapi.TYPE_STRING, description='Who pays the fees', enum=['seller', 'buyer', 'split']),
                'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN, description='Link active status')
            },
            example={
                "custom_price": "199.99"
            }
        ),
        responses={
            200: openapi.Response(
                description="Link updated successfully",
                examples={
                    "application/json": PRODUCT_LINK_EXAMPLE
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Delete product link",
        operation_description="Delete a product link. Only the link owner can delete their links.",
        responses={
            204: openapi.Response(description="Link deleted successfully"),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Deactivate product link",
        operation_description="Deactivate a product link. Only the link owner can deactivate their links.",
        method='post',
        responses={
            200: openapi.Response(
                description="Link deactivated successfully",
                examples={
                    "application/json": {
                        "message": "Link deactivated successfully"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only deactivate your own links"
                    }
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['post'])
    def deactivate(self, request, link_code=None):
        """Deactivate a link"""
        link = self.get_object()
        
        if link.product.seller != request.user:
            return Response(
                {'error': 'You can only deactivate your own links'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        link.deactivate()
        return Response({'message': 'Link deactivated successfully'})
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Activate product link",
        operation_description="Reactivate a product link. Only the link owner can activate their links.",
        method='post',
        responses={
            200: openapi.Response(
                description="Link activated successfully",
                examples={
                    "application/json": {
                        "message": "Link activated successfully"
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request",
                examples={
                    "application/json": {
                        "error": "This link has expired and cannot be reactivated"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only activate your own links"
                    }
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['post'])
    def activate(self, request, link_code=None):
        """Reactivate a link"""
        link = self.get_object()
        
        if link.product.seller != request.user:
            return Response(
                {'error': 'You can only activate your own links'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if link.is_expired:
            return Response(
                {'error': 'This link has expired and cannot be reactivated'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        link.is_active = True
        link.deactivated_at = None
        link.save(update_fields=['is_active', 'deactivated_at'])
        
        return Response({'message': 'Link activated successfully'})
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Get link analytics",
        operation_description="Get detailed analytics for a product link. Only the link owner can view analytics.",
        method='get',
        responses={
            200: openapi.Response(
                description="Link analytics",
                examples={
                    "application/json": {
                        "stats": {
                            "link_code": "abc-def-123",
                            "total_revenue": "750.00"
                        },
                        "recent_events": [
                            {
                                "event_type": "view",
                                "ip_address": "192.168.1.1",
                                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                                "referrer": "https://google.com",
                                "created_at": "2024-01-15T10:30:00.000Z"
                            },
                            {
                                "event_type": "click",
                                "ip_address": "192.168.1.1",
                                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                                "referrer": "https://google.com",
                                "created_at": "2024-01-15T10:31:00.000Z"
                            }
                        ]
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only view analytics for your own links"
                    }
                }
            ),
            404: openapi.Response(
                description="Link not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['get'])
    def analytics(self, request, link_code=None):
        """Return detailed analytics for a link"""
        link = self.get_object()
        
        if link.product.seller != request.user:
            return Response(
                {'error': 'You can only view analytics for your own links'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Basic stats
        stats = {
            'link_code': link.link_code,
            'total_revenue': link.total_revenue
        }
        
        # Detailed analytics for the last 30 days
        thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
        recent_analytics = link.analytics.filter(
            created_at__gte=thirty_days_ago
        ).order_by('-created_at')
        
        analytics_data = ProductLinkAnalyticsSerializer(
            recent_analytics, many=True
        ).data
        
        return Response({
            'stats': stats,
            'recent_events': analytics_data
        })


@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="View product via public link",
    operation_description="Public endpoint to view a product through its payment link. Anyone can access this.",
    method='get',
    responses={
        200: openapi.Response(
            description="Product details via link",
            examples={
                "application/json": {
                    "link_code": "abc-def-123",
                    "product": PRODUCT_EXAMPLE,
                    "custom_price": "250.00",
                    "fee_bearer": "seller",
                    "expiry_date": "2024-02-15T10:30:00.000Z",
                    "is_available": True,
                    "fee_calculation": {
                        "buyer_pays": 250.00,
                        "base_amount": 250.00,
                        "fee_bearer": "seller"
                    }
                }
            }
        ),
        404: openapi.Response(
            description="Link not found",
            examples={
                "application/json": {
                    "error": "This link is not available"
                }
            }
        ),
        410: openapi.Response(
            description="Link expired",
            examples={
                "application/json": {
                    "error": "This link has expired"
                }
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_link_public_view(request, link_code):
    """Public view to display a product via its link"""
    
    link = get_object_or_404(ProductLink, link_code=link_code)
    
    # Check if link is available
    if not link.is_available:
        if link.is_expired:
            return Response(
                {'error': 'This link has expired'},
                status=status.HTTP_410_GONE
            )
        else:
            return Response(
                {'error': 'This link is not available'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    # Register the view
    link.increment_view()
    
    # Register analytics
    ProductLinkAnalytics.objects.create(
        link=link,
        event_type='view',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        referrer=request.META.get('HTTP_REFERER')
    )
    
    serializer = ProductLinkDetailSerializer(link, context={'request': request})
    return Response(serializer.data)


@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="Register link click",
    operation_description="Register a click event on a product link. Used for tracking purposes.",
    method='post',
    responses={
        200: openapi.Response(
            description="Click registered successfully",
            examples={
                "application/json": {
                    "message": "Click registered"
                }
            }
        ),
        404: openapi.Response(
            description="Link not available",
            examples={
                "application/json": {
                    "error": "This link is not available"
                }
            }
        )
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def product_link_click(request, link_code):
    """Register a click on a product link"""
    
    link = get_object_or_404(ProductLink, link_code=link_code)
    
    if not link.is_available:
        return Response(
            {'error': 'This link is not available'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Register the click
    link.increment_click()
    
    # Register analytics
    ProductLinkAnalytics.objects.create(
        link=link,
        event_type='click',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        referrer=request.META.get('HTTP_REFERER')
    )
    
    return Response({'message': 'Click registered'})


@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="Calculate fees",
    operation_description="Calculate fees in real time for a product/link configuration. Public endpoint for fee calculation.",
    method='post',
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={
            'base_price': openapi.Schema(type=openapi.TYPE_STRING, description='Base price'),
            'custom_price': openapi.Schema(type=openapi.TYPE_STRING, description='Custom price (optional)'),
            'fee_bearer': openapi.Schema(type=openapi.TYPE_STRING, description='Who pays the fees', enum=['seller', 'buyer', 'split']),
            'platform_fee_rate': openapi.Schema(type=openapi.TYPE_STRING, description='Platform fee rate (default: 2.50)'),
            'vat_rate': openapi.Schema(type=openapi.TYPE_STRING, description='VAT rate (default: 15.00)'),
            'gateway_fee_rate': openapi.Schema(type=openapi.TYPE_STRING, description='Gateway fee rate (default: 2.90)'),
            'gateway_fixed_fee': openapi.Schema(type=openapi.TYPE_STRING, description='Gateway fixed fee (default: 1.00)')
        },
        required=['base_price'],
        example={
            "base_price": "299.99",
            "custom_price": "250.00",
            "fee_bearer": "seller"
        }
    ),
    responses={
        200: openapi.Response(
            description="Fee calculation result",
            examples={
                "application/json": {
                    "final_price": 250.00,
                    "platform_fee": 6.25,
                    "platform_fee_vat": 0.94,
                    "gateway_fee": 8.25,
                    "total_fees": 15.44,
                    "seller_receives": 234.56,
                    "buyer_pays": 250.00,
                    "fee_bearer": "seller"
                }
            }
        ),
        400: openapi.Response(
            description="Validation error",
            examples={
                "application/json": {
                    "base_price": ["This field is required."]
                }
            }
        )
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def calculate_fees(request):
    """Calculate fees in real time for a product/link"""
    
    serializer = ProductLinkCalculationSerializer(data=request.data)
    if serializer.is_valid():
        calculation = serializer.to_representation(serializer.validated_data)
        return Response(calculation)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="Get seller dashboard statistics",
    operation_description="Get global statistics for the authenticated seller's dashboard. Only sellers can access this.",
    method='get',
    responses={
        200: openapi.Response(
            description="Seller dashboard statistics",
            examples={
                "application/json": {
                    "total_products": 12,
                    "active_products": 10,
                    "total_links": 45,
                    "active_links": 38,
                    "total_sales": 156,
                    "total_revenue": "23456.78"
                }
            }
        ),
        403: openapi.Response(
            description="Permission denied",
            examples={
                "application/json": {
                    "error": "Access reserved for sellers"
                }
            }
        ),
        401: openapi.Response(
            description="Authentication required",
            examples={
                "application/json": {
                    "detail": "Authentication credentials were not provided."
                }
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def seller_dashboard_stats(request):
    """Return seller's global statistics for dashboard"""
    
    if request.user.user_type != 'seller':
        return Response(
            {'error': 'Access reserved for sellers'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get all stats
    products = Product.objects.filter(seller=request.user)
    links = ProductLink.objects.filter(product__seller=request.user)
    
    total_sales = products.aggregate(Sum('total_sales'))['total_sales__sum'] or 0
    total_revenue = products.aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0.00')
    
    stats = {
        'total_products': products.count(),
        'active_products': products.filter(is_active=True).count(),
        'total_links': links.count(),
        'active_links': links.filter(
            is_active=True, 
            expiry_date__gt=timezone.now()
        ).count(),
        'total_sales': total_sales,
        'total_revenue': total_revenue
    }
    
    serializer = ProductStatsSerializer(stats)
    return Response(serializer.data)


class ProductImageViewSet(viewsets.ModelViewSet):
    """ViewSet for product image management"""
    
    serializer_class = ProductImageSerializer
    permission_classes = [IsSellerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]
    
    def get_queryset(self):
        """Return images according to user"""
        if self.request.user.is_authenticated and self.request.user.user_type == 'seller':
            return ProductImage.objects.filter(
                product__seller=self.request.user
            ).select_related('product')
        return ProductImage.objects.none()
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="List product images",
        operation_description="Get a paginated list of all product images for the authenticated seller.",
        responses={
            200: openapi.Response(
                description="List of product images",
                examples={
                    "application/json": {
                        "count": 15,
                        "next": "http://localhost:8000/api/products/images/?page=2",
                        "previous": None,
                        "results": [
                            {
                                "id": 1,
                                "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
                                "is_main": True,
                                "alt_text": "Premium headphones front view",
                                "order": 0,
                                "created_at": "2024-01-15T10:30:00.000Z"
                            }
                        ]
                    }
                }
            )
        }
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Create product image",
        operation_description="Upload a new image for a product. Only the product owner can add images. Send as multipart/form-data with required fields: 'product' (ID), 'image' (file). Optional fields: 'alt_text', 'order', 'is_main'.",
        responses={
            201: openapi.Response(
                description="Image created successfully",
                examples={
                    "application/json": {
                        "id": 2,
                        "image": "http://localhost:8000/media/products/1/1/headphones_2.jpg",
                        "is_main": False,
                        "alt_text": "Premium headphones side view",
                        "order": 1,
                        "created_at": "2024-01-15T11:30:00.000Z"
                    }
                }
            ),
            400: openapi.Response(
                description="Bad request",
                examples={
                    "application/json": {
                        "error": "Product ID required"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            )
        }
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Get product image details",
        operation_description="Retrieve detailed information about a specific product image.",
        responses={
            200: openapi.Response(
                description="Product image details",
                examples={
                    "application/json": {
                        "id": 1,
                        "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
                        "is_main": True,
                        "alt_text": "Premium headphones front view",
                        "order": 0,
                        "created_at": "2024-01-15T10:30:00.000Z"
                    }
                }
            ),
            404: openapi.Response(
                description="Image not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Update product image",
        operation_description="Update a product image. Only the product owner can update their images. Send as multipart/form-data. Optional fields: 'image' (file), 'alt_text', 'order', 'is_main'.",
        responses={
            200: openapi.Response(
                description="Image updated successfully",
                examples={
                    "application/json": {
                        "id": 1,
                        "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
                        "is_main": True,
                        "alt_text": "Premium headphones front view updated",
                        "order": 0,
                        "created_at": "2024-01-15T10:30:00.000Z"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Image not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Partially update product image",
        operation_description="Partially update a product image. Only the product owner can update their images. Send as multipart/form-data or JSON. Optional fields: 'alt_text', 'order', 'is_main'.",
        responses={
            200: openapi.Response(
                description="Image updated successfully",
                examples={
                    "application/json": {
                        "id": 1,
                        "image": "http://localhost:8000/media/products/1/1/headphones.jpg",
                        "is_main": True,
                        "alt_text": "Premium headphones front view updated",
                        "order": 0,
                        "created_at": "2024-01-15T10:30:00.000Z"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Image not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Delete product image",
        operation_description="Delete a product image. Only the product owner can delete their images.",
        responses={
            204: openapi.Response(description="Image deleted successfully"),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "detail": "You do not have permission to perform this action."
                    }
                }
            ),
            404: openapi.Response(
                description="Image not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)
    
    def perform_create(self, serializer):
        """Create image while checking product ownership"""
        product_id = self.request.data.get('product')
        if product_id:
            product = get_object_or_404(Product, id=product_id, seller=self.request.user)
            serializer.save(product=product)
        else:
            return Response(
                {'error': 'Product ID required'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @swagger_auto_schema(
        tags=[PRODUCT_TAG],
        operation_summary="Set image as main",
        operation_description="Set this image as the main image for the product. Only the product owner can modify their images.",
        method='post',
        responses={
            200: openapi.Response(
                description="Image set as main successfully",
                examples={
                    "application/json": {
                        "message": "Image set as main"
                    }
                }
            ),
            403: openapi.Response(
                description="Permission denied",
                examples={
                    "application/json": {
                        "error": "You can only modify your own products"
                    }
                }
            ),
            404: openapi.Response(
                description="Image not found",
                examples={
                    "application/json": {
                        "detail": "Not found."
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['post'])
    def set_main(self, request, pk=None):
        """Set this image as main image"""
        image = self.get_object()
        
        if image.product.seller != request.user:
            return Response(
                {'error': 'You can only modify your own products'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Deactivate other main images for the same product
        image.product.images.update(is_main=False)
        
        # Activate this image as main
        image.is_main = True
        image.save(update_fields=['is_main'])
        
        return Response({'message': 'Image set as main'})


# Public seller products view
@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="Get seller products by username",
    operation_description="Get all active products from a specific seller by their username. Public endpoint accessible to everyone.",
    method='get',
    responses={
        200: openapi.Response(
            description="Seller products with seller information",
            examples={
                "application/json": {
                    "seller": {
                        "id": 1,
                        "username": "tech_seller",
                        "email": "tech_seller@example.com",
                        "phone": "+966555123456",
                        "business_name": "Tech Store SA",
                        "full_name": "Ahmed Al-Rashid",
                        "profile_image_url": "http://localhost:8000/media/profiles/1/profile_image.jpg",
                        "kyc_status": "approved",
                        "total_products": 12,
                        "total_revenue": "15000.00"
                    },
                    "products": [PRODUCT_EXAMPLE]
                }
            }
        ),
        404: openapi.Response(
            description="Seller not found",
            examples={
                "application/json": {
                    "error": "Seller not found"
                }
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def seller_products_by_username(request, username):
    """Get all products from a seller by username"""
    try:
        # Get seller by username
        seller = User.objects.get(
            username=username,
            user_type='seller',
            is_active=True,
            kyc_status='approved'
        )
    except User.DoesNotExist:
        return Response(
            {"error": "Seller not found"}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get seller's active and non-archived products
    products = Product.objects.filter(
        seller=seller,
        is_active=True,
        is_archived=False
    ).prefetch_related('images', 'links')
    
    # Serialize products
    products_serializer = ProductSerializer(
        products, 
        many=True, 
        context={'request': request}
    )
    
    # Seller information
    seller_info = {
        'id': seller.id,
        'username': seller.username,
        'email': seller.email,
        'phone': seller.phone,
        'business_name': seller.business_name or seller.full_name,
        'full_name': seller.full_name,
        'profile_image_url': seller.profile_image.url if seller.profile_image else None,
        'kyc_status': seller.kyc_status,
        'total_products': products.count(),
        'total_revenue': str(seller.total_revenue)
    }
    
    return Response({
        'seller': seller_info,
        'products': products_serializer.data
    })


# Views for admin (optional)
@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="Admin products overview",
    operation_description="Get global product statistics for administrators. Only admins can access this.",
    method='get',
    responses={
        200: openapi.Response(
            description="Admin products overview",
            examples={
                "application/json": {
                    "total_products": 1250,
                    "active_products": 1180,
                    "total_sellers": 156,
                    "active_sellers": 134,
                    "total_links": 4567,
                    "active_links": 3892,
                    "total_revenue": "1234567.89"
                }
            }
        ),
        403: openapi.Response(
            description="Permission denied",
            examples={
                "application/json": {
                    "error": "Access reserved for administrators"
                }
            }
        ),
        401: openapi.Response(
            description="Authentication required",
            examples={
                "application/json": {
                    "detail": "Authentication credentials were not provided."
                }
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def admin_products_overview(request):
    """Product overview for admin"""
    
    if request.user.user_type != 'admin':
        return Response(
            {'error': 'Access reserved for administrators'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Global stats
    stats = {
        'total_products': Product.objects.count(),
        'active_products': Product.objects.filter(is_active=True).count(),
        'total_sellers': User.objects.filter(user_type='seller').count(),
        'active_sellers': User.objects.filter(
            user_type='seller',
            products__isnull=False
        ).distinct().count(),
        'total_links': ProductLink.objects.count(),
        'active_links': ProductLink.objects.filter(
            is_active=True,
            expiry_date__gt=timezone.now()
        ).count(),
        'total_revenue': Product.objects.aggregate(
            Sum('total_revenue')
        )['total_revenue__sum'] or Decimal('0.00')
    }
    
    return Response(stats)


# Seller order statistics
@swagger_auto_schema(
    tags=[PRODUCT_TAG],
    operation_summary="Get seller order statistics",
    operation_description="Get comprehensive order statistics for the authenticated seller including order counts by status, revenue, fees, and daily revenue graph.",
    method='get',
    responses={
        200: openapi.Response(
            description="Seller order statistics",
            examples={
                "application/json": {
                    "total_paid": "45",
                    "total_shipped": "38",
                    "total_delivered": "32",
                    "total_confirmed": "28",
                    "total_net_revenue": 12450.75,
                    "total_pending_orders": 2100.50,
                    "total_fees": 987.25,
                    "revenue_purchases_graph": [
                        {
                            "date": "2024-01-10",
                            "purchases": 3,
                            "revenue": 450.00
                        },
                        {
                            "date": "2024-01-11",
                            "purchases": 5,
                            "revenue": 750.50
                        },
                        {
                            "date": "2024-01-12",
                            "purchases": 2,
                            "revenue": 299.99
                        }
                    ]
                }
            }
        ),
        403: openapi.Response(
            description="Permission denied",
            examples={
                "application/json": {
                    "error": "Access reserved for sellers"
                }
            }
        ),
        401: openapi.Response(
            description="Authentication required",
            examples={
                "application/json": {
                    "detail": "Authentication credentials were not provided."
                }
            }
        )
    }
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def seller_order_stats(request):
    """Get seller order statistics"""
    
    if request.user.user_type != 'seller':
        return Response(
            {'error': 'Access reserved for sellers'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    from apps.orders.models import Order
    from django.db.models import Count, Sum, Q
    from django.utils import timezone
    from datetime import timedelta, date
    from decimal import Decimal
    
    seller = request.user
    
    # Get order counts by status
    orders_queryset = Order.objects.filter(seller=seller)
    
    total_paid = orders_queryset.filter(status='paid').count()
    total_shipped = orders_queryset.filter(status='shipped').count()
    total_delivered = orders_queryset.filter(status='delivered').count()
    total_confirmed = orders_queryset.filter(is_confirmed_by_buyer=True).count()
    
    # Calculate revenue and fees
    confirmed_orders = orders_queryset.filter(is_confirmed_by_buyer=True)
    pending_orders = orders_queryset.filter(
        Q(status='delivered') & Q(is_confirmed_by_buyer=False)
    )
    
    # Calculate net revenue (confirmed orders)
    total_net_revenue = confirmed_orders.aggregate(
        total=Sum('price_paid')
    )['total'] or Decimal('0.00')
    
    # Calculate pending money (delivered but not confirmed)
    total_pending_orders = pending_orders.aggregate(
        total=Sum('price_paid')
    )['total'] or Decimal('0.00')
    
    # Calculate total fees (simplified - assuming 4% total fees)
    # In a real app, you would store fees per order or calculate based on payment method
    fee_rate = Decimal('0.04')  # 4% total fees (platform + gateway + VAT)
    total_fees = total_net_revenue * fee_rate
    
    # Calculate daily revenue graph for last 30 days
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=29)  # 30 days total
    
    # Get daily aggregated data
    daily_data = []
    current_date = start_date
    
    while current_date <= end_date:
        day_orders = confirmed_orders.filter(
            date_created__date=current_date
        )
        
        purchases_count = day_orders.count()
        revenue = day_orders.aggregate(
            total=Sum('price_paid')
        )['total'] or Decimal('0.00')
        
        daily_data.append({
            'date': current_date,
            'purchases': purchases_count,
            'revenue': revenue
        })
        
        current_date += timedelta(days=1)
    
    # Prepare response data
    stats_data = {
        'total_paid': str(total_paid),
        'total_shipped': str(total_shipped),
        'total_delivered': str(total_delivered),
        'total_confirmed': str(total_confirmed),
        'total_net_revenue': total_net_revenue,
        'total_pending_orders': total_pending_orders,
        'total_fees': total_fees,
        'revenue_purchases_graph': daily_data
    }
    
    # Serialize and return
    from .serializers import SellerStatsSerializer
    serializer = SellerStatsSerializer(stats_data)
    return Response(serializer.data)
