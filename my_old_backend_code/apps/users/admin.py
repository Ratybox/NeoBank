from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html, mark_safe
from django.urls import reverse
from django.utils import timezone
from django.contrib import messages
from django.db.models import Count, Sum
from django.utils.translation import gettext_lazy as _
from django.contrib.admin import SimpleListFilter
from .models import User


class UserTypeFilter(SimpleListFilter):
    """Filter users by type"""
    title = _('User Type')
    parameter_name = 'user_type'

    def lookups(self, request, model_admin):
        return (
            ('admin', _('Admin')),
            ('seller', _('Seller')),
        )

    def queryset(self, request, queryset):
        if self.value() == 'admin':
            return queryset.filter(user_type='admin')
        if self.value() == 'seller':
            return queryset.filter(user_type='seller')


class KYCStatusFilter(SimpleListFilter):
    """Filter users by KYC status"""
    title = _('KYC Status')
    parameter_name = 'kyc_status'

    def lookups(self, request, model_admin):
        return User.KYC_STATUS_CHOICES

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(kyc_status=self.value())


class VerificationStatusFilter(SimpleListFilter):
    """Filter users by verification status"""
    title = _('Verification Status')
    parameter_name = 'verification'

    def lookups(self, request, model_admin):
        return (
            ('phone_verified', _('Phone Verified')),
            ('email_verified', _('Email Verified')),
            ('both_verified', _('Both Verified')),
            ('none_verified', _('None Verified')),
        )

    def queryset(self, request, queryset):
        if self.value() == 'phone_verified':
            return queryset.filter(is_phone_verified=True)
        if self.value() == 'email_verified':
            return queryset.filter(is_email_verified=True)
        if self.value() == 'both_verified':
            return queryset.filter(is_phone_verified=True, is_email_verified=True)
        if self.value() == 'none_verified':
            return queryset.filter(is_phone_verified=False, is_email_verified=False)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User Admin with enhanced functionality for Rabet platform"""
    
    # Display configuration
    list_display = (
        'username', 
        'get_full_name_display', 
        'get_user_type_badge',
        'get_kyc_status_badge',
        'get_verification_status',
        'phone', 
        'email',
        'get_revenue_display',
        'total_orders',
        'is_active',
        'date_joined'
    )
    
    list_display_links = ('username', 'get_full_name_display')
    
    list_filter = (
        UserTypeFilter,
        KYCStatusFilter,
        VerificationStatusFilter,
        'is_active',
        'is_staff',
        'is_superuser',
        'date_joined',
        'kyc_submitted_at',
        'kyc_approved_at',
    )
    
    search_fields = (
        'username', 
        'email', 
        'phone', 
        'full_name', 
        'business_name',
        'iban',
        'account_holder_name'
    )
    
    ordering = ('-date_joined',)
    
    # Fieldsets for detailed view
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('username', 'password', 'user_type')
        }),
        (_('Personal Information'), {
            'fields': ('full_name', 'business_name', 'email', 'phone')
        }),
        (_('Verification Status'), {
            'fields': (
                'is_phone_verified', 
                'is_email_verified',
                'kyc_status',
                'kyc_rejection_reason'
            )
        }),
        (_('KYC Documents'), {
            'fields': (
                'national_id', 
                'iban_document', 
                'business_license',
                'iban',
                'account_holder_name'
            ),
            'classes': ('collapse',)
        }),
        (_('OTP Information'), {
            'fields': ('otp_code', 'otp_expiry'),
            'classes': ('collapse',)
        }),
        (_('Important Dates'), {
            'fields': (
                'kyc_submitted_at',
                'kyc_approved_at', 
                'kyc_rejected_at',
                'date_joined', 
                'last_login'
            ),
            'classes': ('collapse',)
        }),
        (_('Business Statistics'), {
            'fields': ('total_revenue', 'total_orders'),
            'classes': ('collapse',)
        }),
        (_('Permissions'), {
            'fields': (
                'is_active', 
                'is_staff', 
                'is_superuser',
                'groups', 
                'user_permissions'
            ),
            'classes': ('collapse',)
        }),
    )
    
    # Fieldsets for adding new user
    add_fieldsets = (
        (_('Basic Information'), {
            'classes': ('wide',),
            'fields': ('username', 'user_type', 'password1', 'password2'),
        }),
        (_('Contact Information'), {
            'classes': ('wide',),
            'fields': ('email', 'phone', 'full_name', 'business_name'),
        }),
        (_('Permissions'), {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'is_superuser'),
        }),
    )
    
    readonly_fields = (
        'date_joined', 
        'last_login',
        'kyc_submitted_at',
        'kyc_approved_at',
        'kyc_rejected_at',
        'otp_expiry'
    )
    
    # Custom display methods
    def get_full_name_display(self, obj):
        """Display full name or business name"""
        if obj.full_name:
            return obj.full_name
        elif obj.business_name:
            return f"{obj.business_name} (Business)"
        return "No name set"
    get_full_name_display.short_description = "Name"
    get_full_name_display.admin_order_field = 'full_name'
    
    def get_user_type_badge(self, obj):
        """Display user type with colored badge"""
        colors = {
            'admin': 'red',
            'seller': 'blue',
        }
        color = colors.get(obj.user_type, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color,
            obj.get_user_type_display()
        )
    get_user_type_badge.short_description = "Type"
    get_user_type_badge.admin_order_field = 'user_type'
    
    def get_kyc_status_badge(self, obj):
        """Display KYC status with colored badge"""
        if obj.user_type != 'seller':
            return format_html('<span style="color: gray;">N/A</span>')
        
        colors = {
            'pending': '#ffc107',
            'under_review': '#17a2b8',
            'approved': '#28a745',
            'rejected': '#dc3545',
        }
        color = colors.get(obj.kyc_status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            color,
            obj.get_kyc_status_display()
        )
    get_kyc_status_badge.short_description = "KYC Status"
    get_kyc_status_badge.admin_order_field = 'kyc_status'
    
    def get_verification_status(self, obj):
        """Display verification status"""
        statuses = []
        if obj.is_phone_verified:
            statuses.append('📱')
        if obj.is_email_verified:
            statuses.append('📧')
        
        if not statuses:
            return format_html('<span style="color: red;">❌ None</span>')
        
        return format_html('<span style="color: green;">{}</span>', ' '.join(statuses))
    get_verification_status.short_description = "Verified"
    
    def get_revenue_display(self, obj):
        """Display total revenue formatted"""
        if obj.user_type != 'seller' or obj.total_revenue == 0:
            return "-"
        return f"SAR {obj.total_revenue:,.2f}"
    get_revenue_display.short_description = "Revenue"
    get_revenue_display.admin_order_field = 'total_revenue'
    
    # Actions
    actions = [
        'approve_kyc',
        'reject_kyc',
        'reset_kyc',
        'activate_users',
        'deactivate_users',
        'generate_otp',
        'clear_otp',
    ]
    
    def approve_kyc(self, request, queryset):
        """Approve KYC for selected sellers"""
        sellers = queryset.filter(user_type='seller', kyc_status__in=['pending', 'under_review', 'rejected'])
        updated = 0
        
        for seller in sellers:
            if seller.national_id and seller.iban_document and seller.iban and seller.account_holder_name:
                seller.kyc_status = 'approved'
                seller.kyc_approved_at = timezone.now()
                seller.kyc_rejected_at = None
                seller.kyc_rejection_reason = None
                seller.save()
                updated += 1
            else:
                messages.warning(
                    request,
                    f"Cannot approve KYC for {seller.username}: Missing required documents or information"
                )
        
        if updated > 0:
            messages.success(request, f"Successfully approved KYC for {updated} sellers")
    approve_kyc.short_description = "Approve KYC for selected sellers"
    
    def reject_kyc(self, request, queryset):
        """Reject KYC for selected sellers"""
        sellers = queryset.filter(user_type='seller', kyc_status__in=['pending', 'under_review', 'approved'])
        updated = sellers.update(
            kyc_status='rejected',
            kyc_rejected_at=timezone.now(),
            kyc_approved_at=None,
            kyc_rejection_reason='Rejected via admin action'
        )
        
        if updated > 0:
            messages.success(request, f"Successfully rejected KYC for {updated} sellers")
    reject_kyc.short_description = "Reject KYC for selected sellers"
    
    def reset_kyc(self, request, queryset):
        """Reset KYC status to pending"""
        sellers = queryset.filter(user_type='seller')
        updated = sellers.update(
            kyc_status='pending',
            kyc_approved_at=None,
            kyc_rejected_at=None,
            kyc_rejection_reason=None
        )
        
        if updated > 0:
            messages.success(request, f"Successfully reset KYC for {updated} sellers")
    reset_kyc.short_description = "Reset KYC status to pending"
    
    def activate_users(self, request, queryset):
        """Activate selected users"""
        updated = queryset.update(is_active=True)
        messages.success(request, f"Successfully activated {updated} users")
    activate_users.short_description = "Activate selected users"
    
    def deactivate_users(self, request, queryset):
        """Deactivate selected users"""
        updated = queryset.update(is_active=False)
        messages.success(request, f"Successfully deactivated {updated} users")
    deactivate_users.short_description = "Deactivate selected users"
    
    def generate_otp(self, request, queryset):
        """Generate new OTP for selected users"""
        updated = 0
        for user in queryset:
            if user.user_type == 'seller':
                user.generate_otp()
                updated += 1
        
        if updated > 0:
            messages.success(request, f"Successfully generated OTP for {updated} sellers")
        else:
            messages.warning(request, "OTP can only be generated for sellers")
    generate_otp.short_description = "Generate OTP for selected sellers"
    
    def clear_otp(self, request, queryset):
        """Clear OTP for selected users"""
        updated = queryset.update(otp_code=None, otp_expiry=None)
        messages.success(request, f"Successfully cleared OTP for {updated} users")
    clear_otp.short_description = "Clear OTP for selected users"
    
    # Override queryset to add annotations
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related().prefetch_related('groups', 'user_permissions')
    
    # Custom form handling
    def save_model(self, request, obj, form, change):
        """Custom save logic"""
        if not change:  # Creating new user
            if obj.user_type == 'seller':
                obj.set_unusable_password()
            elif obj.user_type == 'admin' and not obj.password:
                messages.warning(request, "Admin users must have a password set")
        
        super().save_model(request, obj, form, change)
        
        # Log admin actions
        if change:
            if 'kyc_status' in form.changed_data:
                action = f"Changed KYC status to {obj.get_kyc_status_display()}"
                messages.info(request, f"KYC status updated for {obj.username}: {action}")
    
    # Add custom CSS
    class Media:
        css = {
            'all': ('admin/css/custom_user_admin.css',)
        }
        js = ('admin/js/custom_user_admin.js',)


# Admin site customization
admin.site.site_header = "Rabet Administration"
admin.site.site_title = "Rabet Admin"
admin.site.index_title = "Welcome to Rabet Administration Panel"
