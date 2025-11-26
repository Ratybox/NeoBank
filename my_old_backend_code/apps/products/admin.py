from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from .models import Product, ProductImage, ProductLink, ProductLinkAnalytics


class ProductImageInline(admin.TabularInline):
    """Inline pour les images de produits"""
    model = ProductImage
    extra = 1
    readonly_fields = ['image_preview']
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 100px;" />',
                obj.image.url
            )
        return "Pas d'image"
    image_preview.short_description = "Aperçu"


class ProductLinkInline(admin.TabularInline):
    """Inline pour les liens de produits"""
    model = ProductLink
    extra = 0
    readonly_fields = ['link_code', 'created_at', 'is_expired', 'view_count', 'click_count']
    fields = [
        'link_code', 'custom_price', 'fee_bearer', 'is_active', 
        'expiry_date', 'view_count', 'click_count', 'conversion_count'
    ]
    
    def is_expired(self, obj):
        return obj.is_expired
    is_expired.boolean = True
    is_expired.short_description = "Expiré"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Administration des produits"""
    
    list_display = [
        'name', 'seller', 'base_price', 'total_views', 'total_sales', 
        'total_revenue', 'active_links_count', 'is_active', 'created_at'
    ]
    
    list_filter = [
        'is_active', 'created_at', 'seller__kyc_status'
    ]
    
    search_fields = [
        'name', 'description', 'seller__username', 'seller__email'
    ]
    
    readonly_fields = [
        'created_at', 'updated_at', 'total_views', 'total_sales', 'total_revenue'
    ]
    
    inlines = [ProductImageInline, ProductLinkInline]
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('seller', 'name', 'description', 'base_price', 'is_active')
        }),
        ('Statistiques', {
            'fields': ('total_views', 'total_sales', 'total_revenue'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def active_links_count(self, obj):
        """Retourne le nombre de liens actifs"""
        return obj.get_active_links_count()
    active_links_count.short_description = "Liens actifs"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('seller').prefetch_related('links')


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Administration des images de produits"""
    
    list_display = [
        'product', 'image_preview', 'is_main', 'order', 'created_at'
    ]
    
    list_filter = [
        'is_main', 'created_at', 'product__seller'
    ]
    
    search_fields = [
        'product__name', 'alt_text'
    ]
    
    readonly_fields = ['image_preview', 'created_at']
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 150px; max-width: 150px;" />',
                obj.image.url
            )
        return "Pas d'image"
    image_preview.short_description = "Aperçu"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('product__seller')


@admin.register(ProductLink)
class ProductLinkAdmin(admin.ModelAdmin):
    """Administration des liens de produits"""
    
    list_display = [
        'link_code', 'product', 'seller_name', 'final_price', 'fee_bearer',
        'view_count', 'click_count', 'conversion_count', 'is_active', 
        'is_expired', 'created_at'
    ]
    
    list_filter = [
        'is_active', 'fee_bearer', 'created_at', 'expiry_date',
        'product__seller__kyc_status'
    ]
    
    search_fields = [
        'link_code', 'product__name', 'product__seller__username'
    ]
    
    readonly_fields = [
        'link_code', 'created_at', 'is_expired', 'view_count', 
        'click_count', 'conversion_count', 'total_revenue', 'fee_breakdown'
    ]
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('product', 'link_code', 'custom_price', 'fee_bearer')
        }),
        ('Configuration des frais', {
            'fields': (
                'platform_fee_rate', 'vat_rate', 'gateway_fee_rate', 'gateway_fixed_fee'
            ),
            'classes': ('collapse',)
        }),
        ('Dates et état', {
            'fields': ('created_at', 'expiry_date', 'is_active', 'deactivated_at')
        }),
        ('Statistiques', {
            'fields': ('view_count', 'click_count', 'conversion_count', 'total_revenue'),
            'classes': ('collapse',)
        }),
        ('Calcul des frais', {
            'fields': ('fee_breakdown',),
            'classes': ('collapse',)
        }),
    )
    
    def seller_name(self, obj):
        """Retourne le nom du vendeur"""
        return obj.product.seller.username
    seller_name.short_description = "Vendeur"
    
    def is_expired(self, obj):
        """Indique si le lien a expiré"""
        return obj.is_expired
    is_expired.boolean = True
    is_expired.short_description = "Expiré"
    
    def fee_breakdown(self, obj):
        """Affiche la répartition des frais"""
        if obj.pk:
            fees = obj.calculate_fees()
            return format_html(
                """
                <table style="border-collapse: collapse;">
                    <tr><td><strong>Prix de base:</strong></td><td>{} SAR</td></tr>
                    <tr><td><strong>Frais plateforme:</strong></td><td>{} SAR</td></tr>
                    <tr><td><strong>TVA sur frais:</strong></td><td>{} SAR</td></tr>
                    <tr><td><strong>Frais passerelle:</strong></td><td>{} SAR</td></tr>
                    <tr><td><strong>Total frais:</strong></td><td>{} SAR</td></tr>
                    <tr style="border-top: 1px solid #ccc;"><td><strong>Vendeur reçoit:</strong></td><td>{} SAR</td></tr>
                    <tr><td><strong>Acheteur paie:</strong></td><td>{} SAR</td></tr>
                </table>
                """,
                fees['base_amount'],
                fees['platform_fee'],
                fees['platform_fee_vat'],
                fees['gateway_fee'],
                fees['total_fees'],
                fees['seller_receives'],
                fees['buyer_pays']
            )
        return "Enregistrez d'abord pour voir le calcul"
    fee_breakdown.short_description = "Répartition des frais"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('product__seller')


class ProductLinkAnalyticsInline(admin.TabularInline):
    """Inline pour les analytics de liens"""
    model = ProductLinkAnalytics
    extra = 0
    readonly_fields = ['event_type', 'ip_address', 'user_agent', 'referrer', 'created_at']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ProductLinkAnalytics)
class ProductLinkAnalyticsAdmin(admin.ModelAdmin):
    """Administration des analytics de liens"""
    
    list_display = [
        'link', 'event_type', 'ip_address', 'created_at'
    ]
    
    list_filter = [
        'event_type', 'created_at', 'link__product__seller'
    ]
    
    search_fields = [
        'link__link_code', 'ip_address', 'user_agent'
    ]
    
    readonly_fields = [
        'link', 'event_type', 'ip_address', 'user_agent', 'referrer', 'created_at'
    ]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('link__product__seller')


# Actions personnalisées
def activate_links(modeladmin, request, queryset):
    """Active les liens sélectionnés"""
    updated = queryset.filter(is_expired=False).update(
        is_active=True, 
        deactivated_at=None
    )
    modeladmin.message_user(
        request, 
        f"{updated} lien(s) activé(s) avec succès."
    )
activate_links.short_description = "Activer les liens sélectionnés"


def deactivate_links(modeladmin, request, queryset):
    """Désactive les liens sélectionnés"""
    for link in queryset:
        link.deactivate()
    modeladmin.message_user(
        request, 
        f"{queryset.count()} lien(s) désactivé(s) avec succès."
    )
deactivate_links.short_description = "Désactiver les liens sélectionnés"


def activate_products(modeladmin, request, queryset):
    """Active les produits sélectionnés"""
    updated = queryset.update(is_active=True)
    modeladmin.message_user(
        request, 
        f"{updated} produit(s) activé(s) avec succès."
    )
activate_products.short_description = "Activer les produits sélectionnés"


def deactivate_products(modeladmin, request, queryset):
    """Désactive les produits sélectionnés"""
    updated = queryset.update(is_active=False)
    modeladmin.message_user(
        request, 
        f"{updated} produit(s) désactivé(s) avec succès."
    )
deactivate_products.short_description = "Désactiver les produits sélectionnés"


# Ajouter les actions aux admins
ProductLinkAdmin.actions = [activate_links, deactivate_links]
ProductAdmin.actions = [activate_products, deactivate_products]
