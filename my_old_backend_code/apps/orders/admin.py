from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'buyer', 'seller', 'product', 'status', 
        'price_paid', 'method_of_payment', 'date_created', 
        'is_confirmed_by_buyer'
    ]
    
    list_filter = [
        'status', 'method_of_payment', 'type_of_payment',
        'is_confirmed_by_buyer', 'auto_confirmed', 'date_created'
    ]
    
    search_fields = [
        'buyer__username', 'buyer__email', 'seller__username', 
        'seller__email', 'product__name', 'id'
    ]
    
    readonly_fields = [
        'id', 'date_created', 'date_shipped', 'date_delivered', 
        'date_confirmed'
    ]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('id', 'buyer', 'seller', 'product', 'status')
        }),
        ('Payment Details', {
            'fields': ('price_paid', 'method_of_payment', 'type_of_payment')
        }),
        ('Delivery Information', {
            'fields': ('delivery_company', 'ref_number', 'other_info')
        }),
        ('Timestamps', {
            'fields': ('date_created', 'date_shipped', 'date_delivered', 'date_confirmed')
        }),
        ('Confirmation', {
            'fields': ('is_confirmed_by_buyer', 'auto_confirmed')
        }),
        ('Additional', {
            'fields': ('notes',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'buyer', 'seller', 'product'
        )
