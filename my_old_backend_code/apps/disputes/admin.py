from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.shortcuts import render
from .models import Dispute


@admin.register(Dispute)
class DisputeAdmin(admin.ModelAdmin):
    list_display = [
        'id_short', 'order_link', 'buyer_name', 'seller_name', 
        'dispute_reason', 'status', 'created_at', 'resolved_at', 'actions'
    ]
    list_filter = ['status', 'resolution', 'created_at', 'resolved_at']
    search_fields = [
        'order__id', 'order__buyer__username', 'order__seller__username',
        'order__buyer__email', 'order__seller__email', 'dispute_reason'
    ]
    readonly_fields = [
        'id', 'order', 'created_by', 'created_at', 'buyer_info', 'seller_info',
        'order_info', 'dispute_details'
    ]
    fieldsets = (
        ('Dispute Information', {
            'fields': ('id', 'order', 'created_by', 'created_at', 'status')
        }),
        ('Dispute Details', {
            'fields': ('dispute_reason', 'description', 'dispute_details')
        }),
        ('Order Information', {
            'fields': ('order_info', 'buyer_info', 'seller_info')
        }),
        ('Resolution', {
            'fields': ('resolution', 'resolved_by', 'resolution_notes', 'resolved_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'order', 'order__product', 'order__buyer', 'order__seller', 
            'created_by', 'resolved_by'
        )
    
    def id_short(self, obj):
        return str(obj.id)[:8] + "..."
    id_short.short_description = "Dispute ID"
    
    def order_link(self, obj):
        order_id = str(obj.order.id)[:8] + "..."
        return format_html(
            '<a href="#" title="{}">{}</a>',
            obj.order.id, order_id
        )
    order_link.short_description = "Order"
    
    def buyer_name(self, obj):
        return obj.buyer.full_name or obj.buyer.username
    buyer_name.short_description = "Buyer"
    
    def seller_name(self, obj):
        return obj.seller.full_name or obj.seller.business_name or obj.seller.username
    seller_name.short_description = "Seller"
    
    def actions(self, obj):
        if obj.status == 'open':
            return format_html(
                '<a class="button" href="{}">Resolve</a>',
                reverse('admin:resolve_dispute', args=[obj.pk])
            )
        return "Resolved"
    actions.short_description = "Actions"
    
    def buyer_info(self, obj):
        buyer = obj.buyer
        return format_html(
            '<strong>Name:</strong> {}<br>'
            '<strong>Email:</strong> {}<br>'
            '<strong>Phone:</strong> {}',
            buyer.full_name or buyer.username,
            buyer.email or 'N/A',
            buyer.phone or 'N/A'
        )
    buyer_info.short_description = "Buyer Information"
    
    def seller_info(self, obj):
        seller = obj.seller
        return format_html(
            '<strong>Name:</strong> {}<br>'
            '<strong>Business:</strong> {}<br>'
            '<strong>Email:</strong> {}<br>'
            '<strong>Phone:</strong> {}',
            seller.full_name or seller.username,
            seller.business_name or 'N/A',
            seller.email or 'N/A',
            seller.phone or 'N/A'
        )
    seller_info.short_description = "Seller Information"
    
    def order_info(self, obj):
        order = obj.order
        return format_html(
            '<strong>Product:</strong> {}<br>'
            '<strong>Price:</strong> {} SAR<br>'
            '<strong>Order Date:</strong> {}<br>'
            '<strong>Status:</strong> {}',
            order.product.name,
            order.price_paid,
            order.date_created.strftime('%Y-%m-%d %H:%M'),
            order.get_status_display()
        )
    order_info.short_description = "Order Information"
    
    def dispute_details(self, obj):
        return format_html(
            '<strong>Reason:</strong> {}<br>'
            '<strong>Description:</strong> {}',
            obj.dispute_reason,
            obj.description
        )
    dispute_details.short_description = "Dispute Details"
    
    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path(
                '<uuid:dispute_id>/resolve/',
                self.admin_site.admin_view(self.resolve_dispute_view),
                name='resolve_dispute'
            ),
        ]
        return custom_urls + urls
    
    def resolve_dispute_view(self, request, dispute_id):
        dispute = Dispute.objects.get(id=dispute_id)
        
        if request.method == 'POST':
            resolution = request.POST.get('resolution')
            resolution_notes = request.POST.get('resolution_notes', '')
            
            if resolution in ['refund_buyer', 'release_seller']:
                try:
                    dispute.resolve_dispute(
                        resolution=resolution,
                        resolved_by=request.user,
                        resolution_notes=resolution_notes
                    )
                    messages.success(
                        request, 
                        f'Dispute resolved successfully. {dispute.get_resolution_display()}'
                    )
                except Exception as e:
                    messages.error(request, f'Error resolving dispute: {str(e)}')
            else:
                messages.error(request, 'Invalid resolution choice')
            
            return HttpResponseRedirect(
                reverse('admin:disputes_dispute_changelist')
            )
        
        # Render resolution form
        context = {
            'dispute': dispute,
            'title': f'Resolve Dispute {str(dispute.id)[:8]}',
            'opts': self.model._meta,
        }
        return render(request, 'admin/disputes/resolve_dispute.html', context)
    
    def has_delete_permission(self, request, obj=None):
        # Don't allow deleting disputes
        return False
    
    def has_add_permission(self, request):
        # Don't allow adding disputes through admin
        return False


# Custom admin actions
def resolve_as_refund(modeladmin, request, queryset):
    """Resolve selected disputes as refund to buyer"""
    resolved_count = 0
    for dispute in queryset.filter(status='open'):
        try:
            dispute.resolve_dispute('refund_buyer', request.user, 'Bulk resolved: Refund to buyer')
            resolved_count += 1
        except Exception as e:
            messages.error(request, f'Error resolving dispute {dispute.id}: {str(e)}')
    
    if resolved_count:
        messages.success(request, f'{resolved_count} disputes resolved as refund to buyer')

resolve_as_refund.short_description = "Resolve as refund to buyer"


def resolve_as_release(modeladmin, request, queryset):
    """Resolve selected disputes as release to seller"""
    resolved_count = 0
    for dispute in queryset.filter(status='open'):
        try:
            dispute.resolve_dispute('release_seller', request.user, 'Bulk resolved: Release to seller')
            resolved_count += 1
        except Exception as e:
            messages.error(request, f'Error resolving dispute {dispute.id}: {str(e)}')
    
    if resolved_count:
        messages.success(request, f'{resolved_count} disputes resolved as release to seller')

resolve_as_release.short_description = "Resolve as release to seller"


# Add actions to admin
DisputeAdmin.actions = [resolve_as_refund, resolve_as_release]
