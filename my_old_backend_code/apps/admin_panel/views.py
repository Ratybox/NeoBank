from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Sum, Q, Avg
from django.utils import timezone
from datetime import datetime, timedelta
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse
import json
from decimal import Decimal
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404
from drf_yasg import openapi
import csv

from apps.users.models import User
from apps.products.models import Product, ProductLink, ProductImage, ProductLinkAnalytics
from apps.disputes.models import Dispute
from apps.orders.models import Order
from .models import AdminSettings, LandingPageSettings
from apps.disputes.email_service import DisputeEmailService


def admin_login(request):
    """Admin panel login view"""
    
    # If user is already logged in and is admin, redirect to dashboard
    if request.user.is_authenticated and request.user.user_type == 'admin':
        return redirect('admin_panel:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        # Enhanced validation
        if not username or not password:
            messages.error(request, 'Please fill in all fields.')
            return render(request, 'admin_panel/login.html')
        
        try:
            # Authenticate user
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                # Check if user is admin
                if hasattr(user, 'user_type') and user.user_type == 'admin':
                    # Check if user is active
                    if not user.is_active:
                        messages.error(request, 'Your account has been deactivated. Please contact support.')
                        return render(request, 'admin_panel/login.html')
                    
                    login(request, user)
                    messages.success(request, f'Welcome {user.username}!')
                    
                    # Redirect to requested page or dashboard
                    next_page = request.GET.get('next')
                    if next_page:
                        return redirect(next_page)
                    return redirect('admin_panel:dashboard')
                else:
                    messages.error(request, 'Access denied. Only administrators can access this panel.')
            else:
                messages.error(request, 'Invalid username or password.')
        
        except Exception as e:
            # Log the error for debugging
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Login error for user {username}: {str(e)}')
            messages.error(request, 'An error occurred during login. Please try again.')
    
    return render(request, 'admin_panel/login.html')


def admin_logout(request):
    """Admin panel logout view"""
    
    if request.user.is_authenticated:
        username = request.user.username
        logout(request)
        messages.success(request, f'You have been successfully logged out, {username}!')
    
    return redirect('admin_panel:login')


def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.user_type == 'admin'


def admin_panel_home(request):
    """Admin panel home view - redirects to login if not authenticated, dashboard if admin"""
    
    # If user is already logged in and is admin, redirect to dashboard
    if request.user.is_authenticated and hasattr(request.user, 'user_type') and request.user.user_type == 'admin':
        return redirect('admin_panel:dashboard')
    
    # Otherwise, redirect to login
    return redirect('admin_panel:login')


@login_required
@user_passes_test(is_admin)
def dashboard(request):
    """Admin Dashboard - Main view"""
    
    # Get date range for metrics (last 30 days)
    end_date = timezone.now()
    start_date = end_date - timedelta(days=30)
    
    # Basic metrics - Sellers
    total_sellers = User.objects.filter(user_type='seller').count()
    active_sellers = User.objects.filter(user_type='seller', is_active=True).count()
    pending_kyc = User.objects.filter(user_type='seller', kyc_status='pending').count()
    approved_kyc = User.objects.filter(user_type='seller', kyc_status='approved').count()
    
    # Basic metrics - Buyers
    total_buyers = User.objects.filter(user_type='buyer').count()
    active_buyers = User.objects.filter(user_type='buyer', is_active=True).count()
    
    # Products metrics
    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    total_links = ProductLink.objects.count()
    active_links = ProductLink.objects.filter(is_active=True, expiry_date__gt=timezone.now()).count()
    
    # Revenue metrics
    total_revenue = User.objects.filter(user_type='seller').aggregate(
        total=Sum('total_revenue')
    )['total'] or 0
    
    platform_revenue = Product.objects.aggregate(
        total=Sum('total_revenue')
    )['total'] or 0
    
    # Dispute metrics
    total_disputes = Dispute.objects.count()
    open_disputes = Dispute.objects.filter(status='open').count()
    resolved_disputes = Dispute.objects.filter(status='resolved').count()
    
    # Orders metrics
    total_orders = Order.objects.count()
    recent_orders = Order.objects.filter(date_created__gte=start_date).count()
    total_orders_revenue = Order.objects.aggregate(total=Sum('price_paid'))['total'] or 0
    pending_orders = Order.objects.filter(status='paid').count()
    shipped_orders = Order.objects.filter(status='shipped').count()
    delivered_orders = Order.objects.filter(status='delivered').count()
    confirmed_orders = Order.objects.filter(status='confirmed').count()
    
    # Recent activity
    recent_products = Product.objects.select_related('seller').order_by('-created_at')[:5]
    recent_links = ProductLink.objects.select_related('product__seller').order_by('-created_at')[:5]
    recent_orders_list = Order.objects.select_related('buyer', 'seller', 'product').order_by('-date_created')[:5]
    
    # Recent registrations
    recent_sellers = User.objects.filter(
        user_type='seller',
        date_joined__gte=start_date
    ).count()
    
    recent_buyers = User.objects.filter(
        user_type='buyer',
        date_joined__gte=start_date
    ).count()
    
    # KYC metrics (only for sellers)
    kyc_stats = User.objects.filter(user_type='seller').aggregate(
        pending=Count('id', filter=Q(kyc_status='pending')),
        under_review=Count('id', filter=Q(kyc_status='under_review')),
        approved=Count('id', filter=Q(kyc_status='approved')),
        rejected=Count('id', filter=Q(kyc_status='rejected'))
    )
    
    # Recent activity
    recent_sellers_list = User.objects.filter(user_type='seller').order_by('-date_joined')[:10]
    recent_buyers_list = User.objects.filter(user_type='buyer').order_by('-date_joined')[:10]
    pending_kyc_users = User.objects.filter(
        user_type='seller', 
        kyc_status__in=['pending', 'under_review']
    ).order_by('-kyc_submitted_at')[:5]
    
    # Chart data for last 7 days - Registration & Products
    chart_data = []
    products_chart_data = []
    for i in range(7):
        date = end_date - timedelta(days=i)
        day_seller_registrations = User.objects.filter(
            user_type='seller',
            date_joined__date=date.date()
        ).count()
        day_buyer_registrations = User.objects.filter(
            user_type='buyer',
            date_joined__date=date.date()
        ).count()
        day_products = Product.objects.filter(
            created_at__date=date.date()
        ).count()
        chart_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'seller_registrations': day_seller_registrations,
            'buyer_registrations': day_buyer_registrations,
            'total_registrations': day_seller_registrations + day_buyer_registrations
        })
        products_chart_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'products': day_products
        })
    chart_data.reverse()
    products_chart_data.reverse()
    
    # Top selling products
    top_products = Product.objects.filter(
        total_sales__gt=0
    ).order_by('-total_revenue')[:5]
    
    context = {
        'total_sellers': total_sellers,
        'active_sellers': active_sellers,
        'total_buyers': total_buyers,
        'active_buyers': active_buyers,
        'pending_kyc': pending_kyc,
        'approved_kyc': approved_kyc,
        'total_products': total_products,
        'active_products': active_products,
        'total_links': total_links,
        'active_links': active_links,
        'total_revenue': total_revenue,
        'platform_revenue': platform_revenue,
        'total_disputes': total_disputes,
        'open_disputes': open_disputes,
        'resolved_disputes': resolved_disputes,
        'total_orders': total_orders,
        'recent_orders': recent_orders,
        'total_orders_revenue': total_orders_revenue,
        'pending_orders': pending_orders,
        'shipped_orders': shipped_orders,
        'delivered_orders': delivered_orders,
        'confirmed_orders': confirmed_orders,
        'recent_sellers': recent_sellers,
        'recent_buyers': recent_buyers,
        'kyc_stats': kyc_stats,
        'recent_sellers_list': recent_sellers_list,
        'recent_buyers_list': recent_buyers_list,
        'pending_kyc_users': pending_kyc_users,
        'recent_products': recent_products,
        'recent_links': recent_links,
        'recent_orders_list': recent_orders_list,
        'top_products': top_products,
        'chart_data': json.dumps(chart_data),
        'products_chart_data': json.dumps(products_chart_data),
    }
    
    return render(request, 'admin_panel/dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def users_management(request):
    """Users Management View"""
    
    # Get filters from request
    user_type_filter = request.GET.get('type', 'all')
    status_filter = request.GET.get('status', 'all')
    search_query = request.GET.get('search', '')
    
    # Base queryset
    users = User.objects.all().order_by('-date_joined')
    
    # Apply filters
    if user_type_filter != 'all':
        users = users.filter(user_type=user_type_filter)
    
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    
    # Search functionality
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(full_name__icontains=search_query) |
            Q(business_name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'user_type_filter': user_type_filter,
        'status_filter': status_filter,
        'search_query': search_query,
        'total_users': users.count(),
    }
    
    return render(request, 'admin_panel/users_management.html', context)


@login_required
@user_passes_test(is_admin)
def kyc_management(request):
    """KYC Management View"""
    
    # Get filters
    status_filter = request.GET.get('status', 'all')
    search_query = request.GET.get('search', '')
    
    # Base queryset - only sellers
    kyc_requests = User.objects.filter(user_type='seller').order_by('-kyc_submitted_at')
    
    # Apply status filter
    if status_filter != 'all':
        kyc_requests = kyc_requests.filter(kyc_status=status_filter)
    
    # Search functionality
    if search_query:
        kyc_requests = kyc_requests.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(full_name__icontains=search_query) |
            Q(business_name__icontains=search_query) |
            Q(iban__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(kyc_requests, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    kyc_stats = User.objects.filter(user_type='seller').aggregate(
        total=Count('id'),
        pending=Count('id', filter=Q(kyc_status='pending')),
        under_review=Count('id', filter=Q(kyc_status='under_review')),
        approved=Count('id', filter=Q(kyc_status='approved')),
        rejected=Count('id', filter=Q(kyc_status='rejected'))
    )
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
        'kyc_stats': kyc_stats,
    }
    
    return render(request, 'admin_panel/kyc_management.html', context)


@login_required
@user_passes_test(is_admin)
def kyc_detail(request, user_id):
    """KYC Detail View"""
    
    user = get_object_or_404(User, id=user_id, user_type='seller')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'approve':
            user.kyc_status = 'approved'
            user.kyc_approved_at = timezone.now()
            user.kyc_rejected_at = None
            user.kyc_rejection_reason = None
            user.save()
            messages.success(request, f'KYC approved for {user.username}')
            
        elif action == 'reject':
            rejection_reason = request.POST.get('rejection_reason', '')
            user.kyc_status = 'rejected'
            user.kyc_rejected_at = timezone.now()
            user.kyc_approved_at = None
            user.kyc_rejection_reason = rejection_reason
            user.save()
            messages.success(request, f'KYC rejected for {user.username}')
            
        elif action == 'reset':
            user.kyc_status = 'pending'
            user.kyc_approved_at = None
            user.kyc_rejected_at = None
            user.kyc_rejection_reason = None
            user.save()
            messages.success(request, f'KYC reset for {user.username}')
        
        return redirect('admin_panel:kyc_detail', user_id=user.id)
    
    context = {
        'user': user,
    }
    
    return render(request, 'admin_panel/kyc_detail.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def toggle_user_status(request, user_id):
    """Toggle user active status via AJAX"""
    
    user = get_object_or_404(User, id=user_id)
    user.is_active = not user.is_active
    user.save()
    
    return JsonResponse({
        'success': True,
        'is_active': user.is_active,
        'message': f'User {"activated" if user.is_active else "deactivated"} successfully'
    })


@login_required
@user_passes_test(is_admin)
def analytics(request):
    """User Analytics Dashboard"""
    
    # Date range filter
    date_filter = request.GET.get('period', '30')
    try:
        days = int(date_filter)
    except (ValueError, TypeError):
        days = 30
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)
    
    # Basic user metrics
    total_users = User.objects.count()
    total_sellers = User.objects.filter(user_type='seller').count()
    total_buyers = User.objects.filter(user_type='buyer').count()
    total_admins = User.objects.filter(user_type='admin').count()
    
    # Active users (logged in in the last 30 days)
    active_users = User.objects.filter(last_login__gte=timezone.now() - timedelta(days=30)).count()
    active_sellers = User.objects.filter(
        user_type='seller', 
        last_login__gte=timezone.now() - timedelta(days=30)
    ).count()
    active_buyers = User.objects.filter(
        user_type='buyer', 
        last_login__gte=timezone.now() - timedelta(days=30)
    ).count()
    
    # New registrations in period
    new_users = User.objects.filter(date_joined__gte=start_date).count()
    new_sellers = User.objects.filter(user_type='seller', date_joined__gte=start_date).count()
    new_buyers = User.objects.filter(user_type='buyer', date_joined__gte=start_date).count()
    
    # User growth data (daily registrations)
    growth_data = []
    sellers_growth_data = []
    buyers_growth_data = []
    
    for i in range(min(days, 30)):  # Limit to 30 days for chart readability
        date = end_date - timedelta(days=i)
        daily_users = User.objects.filter(date_joined__date=date.date()).count()
        daily_sellers = User.objects.filter(
            user_type='seller',
            date_joined__date=date.date()
        ).count()
        daily_buyers = User.objects.filter(
            user_type='buyer',
            date_joined__date=date.date()
        ).count()
        
        growth_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'users': daily_users
        })
        sellers_growth_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'sellers': daily_sellers
        })
        buyers_growth_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'buyers': daily_buyers
        })
    
    growth_data.reverse()
    sellers_growth_data.reverse()
    buyers_growth_data.reverse()
    
    # KYC Analytics
    kyc_stats = User.objects.filter(user_type='seller').aggregate(
        total=Count('id'),
        pending=Count('id', filter=Q(kyc_status='pending')),
        under_review=Count('id', filter=Q(kyc_status='under_review')),
        approved=Count('id', filter=Q(kyc_status='approved')),
        rejected=Count('id', filter=Q(kyc_status='rejected')),
        submitted=Count('id', filter=Q(kyc_submitted_at__isnull=False))
    )
    
    # KYC conversion rates
    kyc_submission_rate = round(
        (kyc_stats['submitted'] / kyc_stats['total'] * 100) if kyc_stats['total'] > 0 else 0, 1
    )
    kyc_approval_rate = round(
        (kyc_stats['approved'] / kyc_stats['submitted'] * 100) if kyc_stats['submitted'] > 0 else 0, 1
    )
    
    # Geographic distribution (based on phone numbers - Saudi numbers start with +966)
    geographic_data = []
    saudi_users = User.objects.filter(phone__startswith='+966').count()
    other_users = total_users - saudi_users
    
    geographic_data = [
        {'country': 'Saudi Arabia', 'users': saudi_users},
        {'country': 'Other', 'users': other_users}
    ]
    
    # User type distribution
    user_type_data = [
        {'type': 'Sellers', 'count': total_sellers, 'percentage': round(total_sellers/total_users*100, 1) if total_users > 0 else 0},
        {'type': 'Buyers', 'count': total_buyers, 'percentage': round(total_buyers/total_users*100, 1) if total_users > 0 else 0},
        {'type': 'Admins', 'count': total_admins, 'percentage': round(total_admins/total_users*100, 1) if total_users > 0 else 0}
    ]
    
    # Revenue analytics
    total_platform_revenue = User.objects.filter(user_type='seller').aggregate(
        total=Sum('total_revenue')
    )['total'] or 0
    
    period_revenue = User.objects.filter(
        user_type='seller',
        date_joined__gte=start_date
    ).aggregate(total=Sum('total_revenue'))['total'] or 0
    
    # Top performing sellers
    top_sellers = User.objects.filter(
        user_type='seller',
        kyc_status='approved'
    ).order_by('-total_revenue')[:10]
    
    # Recent registrations
    recent_users = User.objects.order_by('-date_joined')[:10]
    
    # Monthly user growth (last 6 months)
    monthly_growth = []
    for i in range(6):
        month_start = (end_date - timedelta(days=30*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        monthly_users = User.objects.filter(
            date_joined__gte=month_start,
            date_joined__lte=month_end
        ).count()
        
        monthly_sellers = User.objects.filter(
            user_type='seller',
            date_joined__gte=month_start,
            date_joined__lte=month_end
        ).count()
        
        monthly_buyers = User.objects.filter(
            user_type='buyer',
            date_joined__gte=month_start,
            date_joined__lte=month_end
        ).count()
        
        monthly_growth.append({
            'month': month_start.strftime('%B %Y'),
            'total_users': monthly_users,
            'sellers': monthly_sellers,
            'buyers': monthly_buyers
        })
    
    monthly_growth.reverse()
    
    # Activity metrics
    inactive_users = User.objects.filter(
        Q(last_login__lt=timezone.now() - timedelta(days=90)) | Q(last_login__isnull=True)
    ).count()
    
    context = {
        # Basic metrics
        'total_users': total_users,
        'total_sellers': total_sellers,
        'total_buyers': total_buyers,
        'active_users': active_users,
        'active_sellers': active_sellers,
        'active_buyers': active_buyers,
        'new_users': new_users,
        'new_sellers': new_sellers,
        'new_buyers': new_buyers,
        'inactive_users': inactive_users,
        
        # Chart data
        'growth_data': json.dumps(growth_data),
        'sellers_growth_data': json.dumps(sellers_growth_data),
        'buyers_growth_data': json.dumps(buyers_growth_data),
        'monthly_growth': json.dumps(monthly_growth),
        'user_type_data': json.dumps(user_type_data),
        'geographic_data': json.dumps(geographic_data),
        
        # KYC data
        'kyc_stats': kyc_stats,
        'kyc_submission_rate': kyc_submission_rate,
        'kyc_approval_rate': kyc_approval_rate,
        
        # Revenue data
        'total_platform_revenue': total_platform_revenue,
        'period_revenue': period_revenue,
        
        # Lists
        'top_sellers': top_sellers,
        'recent_users': recent_users,
        
        # Filters
        'selected_period': days,
        'available_periods': [7, 14, 30, 60, 90],
    }
    
    return render(request, 'admin_panel/analytics.html', context)


@login_required
@user_passes_test(is_admin)
def settings(request):
    """Admin Settings View"""
    
    admin_settings = AdminSettings.get_settings()
    
    if request.method == 'POST':
        # Update settings
        admin_settings.platform_fee_rate = Decimal(request.POST.get('platform_fee_rate', '2.50'))
        admin_settings.vat_rate = Decimal(request.POST.get('vat_rate', '15.00'))
        admin_settings.gateway_fee_rate = Decimal(request.POST.get('gateway_fee_rate', '2.90'))
        admin_settings.gateway_fixed_fee = Decimal(request.POST.get('gateway_fixed_fee', '1.00'))
        admin_settings.max_product_images = int(request.POST.get('max_product_images', '10'))
        admin_settings.max_image_size_mb = int(request.POST.get('max_image_size_mb', '5'))
        admin_settings.default_link_expiry_days = int(request.POST.get('default_link_expiry_days', '30'))
        admin_settings.email_notifications_enabled = bool(request.POST.get('email_notifications_enabled'))
        admin_settings.admin_email = request.POST.get('admin_email', 'admin@rabet.sa')
        admin_settings.sms_notifications_enabled = bool(request.POST.get('sms_notifications_enabled'))
        admin_settings.maintenance_mode = bool(request.POST.get('maintenance_mode'))
        admin_settings.maintenance_message = request.POST.get('maintenance_message', '')
        admin_settings.updated_by = request.user
        admin_settings.save()
        
        messages.success(request, 'Settings updated successfully')
        return redirect('admin_panel:settings')
    
    context = {
        'settings': admin_settings,
    }
    
    return render(request, 'admin_panel/settings.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def test_email_configuration(request):
    """Test email configuration by sending a test email"""
    
    recipient_email = request.POST.get('test_email_address')
    
    if not recipient_email:
        messages.error(request, 'Please provide an email address for testing.')
        return redirect('admin_panel:settings')
    
    try:
        # Send test email
        success = DisputeEmailService.send_test_email(recipient_email)
        
        if success:
            messages.success(request, f'Test email sent successfully to {recipient_email}')
        else:
            messages.error(request, 'Failed to send test email. Please check email configuration.')
    
    except Exception as e:
        messages.error(request, f'Error sending test email: {str(e)}')
    
    return redirect('admin_panel:settings')


@login_required
@user_passes_test(is_admin)
def products_management(request):
    """Product Management - Main View"""
    
    # Filters
    seller_filter = request.GET.get('seller', 'all')
    status_filter = request.GET.get('status', 'all')
    search_query = request.GET.get('search', '')
    date_filter = request.GET.get('date_range', 'all')
    
    # Base queryset
    products = Product.objects.select_related('seller').prefetch_related('images', 'links').order_by('-created_at')
    
    # Apply filters
    if seller_filter != 'all':
        products = products.filter(seller_id=seller_filter)
    
    if status_filter == 'active':
        products = products.filter(is_active=True)
    elif status_filter == 'inactive':
        products = products.filter(is_active=False)
    
    # Date filter
    if date_filter == 'today':
        products = products.filter(created_at__date=timezone.now().date())
    elif date_filter == 'week':
        products = products.filter(created_at__gte=timezone.now() - timedelta(days=7))
    elif date_filter == 'month':
        products = products.filter(created_at__gte=timezone.now() - timedelta(days=30))
    
    # Search
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(seller__username__icontains=search_query) |
            Q(seller__business_name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    products_stats = Product.objects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(is_active=True)),
        with_sales=Count('id', filter=Q(total_sales__gt=0)),
        total_revenue=Sum('total_revenue') or Decimal('0.00')
    )
    
    # Top sellers for filter
    top_sellers = User.objects.filter(
        user_type='seller',
        products__isnull=False
    ).distinct().order_by('business_name')[:20]
    
    context = {
        'page_obj': page_obj,
        'seller_filter': seller_filter,
        'status_filter': status_filter,
        'search_query': search_query,
        'date_filter': date_filter,
        'products_stats': products_stats,
        'top_sellers': top_sellers,
        'total_products': products.count(),
    }
    
    return render(request, 'admin_panel/products_management.html', context)


@login_required
@user_passes_test(is_admin)
def product_detail(request, product_id):
    """Product Details"""
    
    product = get_object_or_404(
        Product.objects.select_related('seller').prefetch_related('images', 'links__analytics'),
        id=product_id
    )
    
    # Calculate additional metrics for the product
    product.conversion_rate = (product.total_sales / product.total_views * 100) if product.total_views > 0 else 0
    product.avg_revenue_per_sale = (product.total_revenue / product.total_sales) if product.total_sales > 0 else 0
    
    # Analytics for the last 30 days
    thirty_days_ago = timezone.now() - timedelta(days=30)
    
    # Chart data for views/clicks/conversions
    analytics_data = []
    for i in range(30):
        date = thirty_days_ago + timedelta(days=i)
        daily_analytics = ProductLinkAnalytics.objects.filter(
            link__product=product,
            created_at__date=date.date()
        ).aggregate(
            views=Count('id', filter=Q(event_type='view')),
            clicks=Count('id', filter=Q(event_type='click')),
            conversions=Count('id', filter=Q(event_type='conversion'))
        )
        analytics_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'views': daily_analytics['views'] or 0,
            'clicks': daily_analytics['clicks'] or 0,
            'conversions': daily_analytics['conversions'] or 0
        })
    
    # Links with stats
    links_with_stats = []
    for link in product.links.all():
        link_stats = {
            'link': link,
            'conversion_rate': (link.conversion_count / link.view_count * 100) if link.view_count > 0 else 0,
            'click_through_rate': (link.click_count / link.view_count * 100) if link.view_count > 0 else 0,
            'revenue_per_view': (link.total_revenue / link.view_count) if link.view_count > 0 else 0
        }
        links_with_stats.append(link_stats)
    
    context = {
        'product': product,
        'analytics_data': json.dumps(analytics_data),
        'links_with_stats': links_with_stats,
    }
    
    return render(request, 'admin_panel/product_detail.html', context)


@login_required
@user_passes_test(is_admin)
def links_management(request):
    """Payment Links Management"""
    
    # Filters
    status_filter = request.GET.get('status', 'all')
    seller_filter = request.GET.get('seller', 'all')
    product_filter = request.GET.get('product', 'all')
    search_query = request.GET.get('search', '')
    
    # Base queryset
    links = ProductLink.objects.select_related('product__seller').order_by('-created_at')
    
    # Apply filters
    if status_filter == 'active':
        links = links.filter(is_active=True, expiry_date__gt=timezone.now())
    elif status_filter == 'expired':
        links = links.filter(expiry_date__lte=timezone.now())
    elif status_filter == 'inactive':
        links = links.filter(is_active=False)
    
    if seller_filter != 'all':
        links = links.filter(product__seller_id=seller_filter)
    
    if product_filter != 'all':
        links = links.filter(product_id=product_filter)
    
    # Search
    if search_query:
        links = links.filter(
            Q(link_code__icontains=search_query) |
            Q(product__name__icontains=search_query) |
            Q(product__seller__username__icontains=search_query)
        )
    
    # Add real metrics calculation to each link
    links_with_rates = []
    for link in links:
        # Recalculate stats to ensure they're up to date
        link.recalculate_stats()
        
        # Calculate real metrics
        link.real_view_count = link.get_real_view_count()
        link.real_conversion_count = link.get_real_conversion_count()
        link.real_total_revenue = link.get_real_total_revenue()
        link.conversion_rate = link.get_conversion_rate()
        
        links_with_rates.append(link)
    
    # Pagination
    paginator = Paginator(links_with_rates, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    links_stats = ProductLink.objects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(is_active=True, expiry_date__gt=timezone.now())),
        expired=Count('id', filter=Q(expiry_date__lte=timezone.now())),
        with_conversions=Count('id', filter=Q(conversion_count__gt=0)),
        total_revenue=Sum('total_revenue') or Decimal('0.00'),
        avg_conversion_rate=Avg('conversion_count') or 0
    )
    
    # Top performers with conversion rates
    top_links_queryset = ProductLink.objects.filter(
        conversion_count__gt=0
    ).order_by('-total_revenue')[:10]
    
    top_links = []
    for link in top_links_queryset:
        link.conversion_rate = (link.conversion_count / link.view_count * 100) if link.view_count > 0 else 0
        top_links.append(link)
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'seller_filter': seller_filter,
        'search_query': search_query,
        'links_stats': links_stats,
        'top_links': top_links,
        'total_links': len(links_with_rates),
    }
    
    return render(request, 'admin_panel/links_management.html', context)


@login_required
@user_passes_test(is_admin)
def link_detail(request, link_code):
    """Payment Link Details"""
    
    link = get_object_or_404(
        ProductLink.objects.select_related('product__seller').prefetch_related('analytics', 'orders'),
        link_code=link_code
    )
    
    # Recalculer les stats pour s'assurer qu'elles sont à jour
    link.recalculate_stats()
    
    # Calculate additional metrics using real data
    real_view_count = link.get_real_view_count()
    real_click_count = link.get_real_click_count()
    real_conversion_count = link.get_real_conversion_count()
    real_total_revenue = link.get_real_total_revenue()
    
    link.conversion_rate = link.get_conversion_rate()
    link.click_through_rate = link.get_click_through_rate()
    link.avg_revenue_per_sale = link.get_avg_revenue_per_sale()
    
    # Actions on the link
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'deactivate':
            link.deactivate()
            messages.success(request, f'Link {link.link_code} deactivated')
        elif action == 'activate':
            if not link.is_expired:
                link.is_active = True
                link.deactivated_at = None
                link.save()
                messages.success(request, f'Link {link.link_code} activated')
            else:
                messages.error(request, 'Cannot activate an expired link')
        
        return redirect('admin_panel:link_detail', link_code=link.link_code)
    
    # Analytics for the last 30 days
    thirty_days_ago = timezone.now() - timedelta(days=30)
    daily_analytics = []
    
    for i in range(30):
        date = thirty_days_ago + timedelta(days=i)
        
        # Analytics events for this day
        day_analytics = link.analytics.filter(
            created_at__date=date.date()
        ).aggregate(
            views=Count('id', filter=Q(event_type='view')),
            clicks=Count('id', filter=Q(event_type='click'))
        )
        
        # Orders (conversions) for this day - only confirmed orders
        day_orders = link.orders.filter(
            date_created__date=date.date(),
            status='confirmed'
        ).count()
        
        daily_analytics.append({
            'date': date.strftime('%Y-%m-%d'),
            'views': day_analytics['views'] or 0,
            'clicks': day_analytics['clicks'] or 0,
            'conversions': day_orders
        })
    
    # Recent analytics events
    recent_events = link.analytics.order_by('-created_at')[:20]
    
    # Override link attributes with real data for template display
    link.real_view_count = real_view_count
    link.real_click_count = real_click_count
    link.real_conversion_count = real_conversion_count
    link.real_total_revenue = real_total_revenue
    
    context = {
        'link': link,
        'daily_analytics': json.dumps(daily_analytics),
        'recent_events': recent_events,
    }
    
    return render(request, 'admin_panel/link_detail.html', context)


@login_required
@user_passes_test(is_admin)
def products_analytics(request):
    """Advanced Product Analytics"""
    
    # Analysis period
    days = int(request.GET.get('days', 30))
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)
    
    # General metrics
    total_products = Product.objects.count()
    products_with_sales = Product.objects.filter(total_sales__gt=0).count()
    total_revenue = Product.objects.aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0.00')
    total_views = Product.objects.aggregate(Sum('total_views'))['total_views__sum'] or 0
    total_sales = Product.objects.aggregate(Sum('total_sales'))['total_sales__sum'] or 0
    
    # Calculations for average metrics
    avg_views_per_product = (total_views / total_products) if total_products > 0 else 0
    avg_revenue_per_sale = (total_revenue / total_sales) if total_sales > 0 else 0
    total_views_without_sales = total_views - total_sales if total_views > total_sales else 0
    
    # Revenue per day
    daily_revenue = []
    daily_products = []
    for i in range(days):
        date = start_date + timedelta(days=i)
        
        # Day revenue (approximation based on product creations)
        day_revenue = ProductLinkAnalytics.objects.filter(
            created_at__date=date.date(),
            event_type='conversion'
        ).count() * 100  # Approximation
        
        # New products
        day_products = Product.objects.filter(
            created_at__date=date.date()
        ).count()
        
        daily_revenue.append({
            'date': date.strftime('%Y-%m-%d'),
            'revenue': day_revenue
        })
        daily_products.append({
            'date': date.strftime('%Y-%m-%d'),
            'products': day_products
        })
    
    # Top products by revenue
    top_products_revenue = Product.objects.filter(
        total_revenue__gt=0
    ).order_by('-total_revenue')[:10]
    
    # Top products by views with conversion rate calculation
    top_products_views_queryset = Product.objects.filter(
        total_views__gt=0
    ).order_by('-total_views')[:10]
    
    top_products_views = []
    for product in top_products_views_queryset:
        product.conversion_rate = (product.total_sales / product.total_views * 100) if product.total_views > 0 else 0
        top_products_views.append(product)
    
    # Revenue by seller
    sellers_revenue = User.objects.filter(
        user_type='seller',
        products__isnull=False
    ).annotate(
        products_revenue=Sum('products__total_revenue'),
        products_count=Count('products')
    ).order_by('-products_revenue')[:10]
    
    # Seller performance distribution
    sellers_performance_distribution = [0, 0, 0, 0]  # [0-1000, 1000-5000, 5000-10000, 10000+]
    all_sellers = User.objects.filter(
        user_type='seller',
        products__isnull=False
    ).annotate(
        products_revenue=Sum('products__total_revenue')
    )
    
    for seller in all_sellers:
        revenue = seller.products_revenue or 0
        if revenue <= 1000:
            sellers_performance_distribution[0] += 1
        elif revenue <= 5000:
            sellers_performance_distribution[1] += 1
        elif revenue <= 10000:
            sellers_performance_distribution[2] += 1
        else:
            sellers_performance_distribution[3] += 1
    
    # Conversion rates by product
    conversion_data = []
    for product in Product.objects.filter(total_views__gt=0)[:20]:
        conversion_rate = (product.total_sales / product.total_views * 100) if product.total_views > 0 else 0
        conversion_data.append({
            'name': product.name[:30],
            'conversion_rate': round(conversion_rate, 2),
            'views': product.total_views,
            'sales': product.total_sales
        })
    
    context = {
        'days': days,
        'total_products': total_products,
        'products_with_sales': products_with_sales,
        'total_revenue': total_revenue,
        'total_views': total_views,
        'total_sales': total_sales,
        'avg_views_per_product': avg_views_per_product,
        'avg_revenue_per_sale': avg_revenue_per_sale,
        'total_views_without_sales': total_views_without_sales,
        'conversion_rate': round((total_sales / total_views * 100) if total_views > 0 else 0, 2),
        'daily_revenue': json.dumps(daily_revenue),
        'daily_products': json.dumps(daily_products),
        'top_products_revenue': top_products_revenue,
        'top_products_views': top_products_views,
        'sellers_revenue': sellers_revenue,
        'sellers_performance_distribution': sellers_performance_distribution,
        'conversion_data': json.dumps(conversion_data),
    }
    
    return render(request, 'admin_panel/products_analytics.html', context)


@login_required
@user_passes_test(is_admin)
def seller_products(request, seller_id):
    """Products of a specific seller"""
    
    seller = get_object_or_404(User, id=seller_id, user_type='seller')
    
    # Seller's products
    products = Product.objects.filter(seller=seller).prefetch_related('images', 'links').order_by('-created_at')
    
    # Seller statistics
    seller_stats = {
        'total_products': products.count(),
        'active_products': products.filter(is_active=True).count(),
        'total_revenue': products.aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0.00'),
        'total_views': products.aggregate(Sum('total_views'))['total_views__sum'] or 0,
        'total_sales': products.aggregate(Sum('total_sales'))['total_sales__sum'] or 0,
        'total_links': ProductLink.objects.filter(product__seller=seller).count(),
        'active_links': ProductLink.objects.filter(
            product__seller=seller,
            is_active=True,
            expiry_date__gt=timezone.now()
        ).count()
    }
    
    # Add calculated metrics
    seller_stats['conversion_rate'] = (seller_stats['total_sales'] / seller_stats['total_views'] * 100) if seller_stats['total_views'] > 0 else 0
    seller_stats['avg_revenue_per_sale'] = (seller_stats['total_revenue'] / seller_stats['total_sales']) if seller_stats['total_sales'] > 0 else 0
    
    # Performance over time (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    daily_performance = []
    
    for i in range(30):
        date = thirty_days_ago + timedelta(days=i)
        day_views = ProductLinkAnalytics.objects.filter(
            link__product__seller=seller,
            created_at__date=date.date(),
            event_type='view'
        ).count()
        day_conversions = ProductLinkAnalytics.objects.filter(
            link__product__seller=seller,
            created_at__date=date.date(),
            event_type='conversion'
        ).count()
        
        daily_performance.append({
            'date': date.strftime('%Y-%m-%d'),
            'views': day_views,
            'conversions': day_conversions
        })
    
    # Pagination
    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'seller': seller,
        'page_obj': page_obj,
        'seller_stats': seller_stats,
        'daily_performance': json.dumps(daily_performance),
    }
    
    return render(request, 'admin_panel/seller_products.html', context)


# API Views for AJAX
@login_required
@user_passes_test(is_admin)
def api_product_stats(request, product_id):
    """API for product stats"""
    
    product = get_object_or_404(Product, id=product_id)
    
    stats = {
        'total_views': product.total_views,
        'total_sales': product.total_sales,
        'total_revenue': float(product.total_revenue),
        'conversion_rate': (product.total_sales / product.total_views * 100) if product.total_views > 0 else 0,
        'links_count': product.links.count(),
        'active_links_count': product.links.filter(is_active=True, expiry_date__gt=timezone.now()).count()
    }
    
    return JsonResponse(stats)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def toggle_product_status(request, product_id):
    """Toggle product active status via AJAX"""
    
    product = get_object_or_404(Product, id=product_id)
    product.is_active = not product.is_active
    product.save()
    
    return JsonResponse({
        'success': True,
        'is_active': product.is_active,
        'message': f'Product {"activated" if product.is_active else "deactivated"} successfully'
    })


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def delete_user(request, user_id):
    """Delete user via AJAX"""
    
    user = get_object_or_404(User, id=user_id)
    
    # Prevent deletion of admin users
    if user.user_type == 'admin':
        return JsonResponse({
            'success': False,
            'message': 'Cannot delete admin users'
        }, status=400)
    
    # Store username for success message
    username = user.username
    
    # Delete the user
    user.delete()
    
    return JsonResponse({
        'success': True,
        'message': f'User {username} has been successfully deleted'
    })


@login_required
@user_passes_test(is_admin)
def landing_page_settings(request):
    """Landing Page Settings View"""
    
    settings = LandingPageSettings.get_settings()
    
    if request.method == 'POST':
        # Update English content
        settings.terms_conditions_en = request.POST.get('terms_conditions_en', '')
        settings.privacy_policy_en = request.POST.get('privacy_policy_en', '')
        settings.faq_en = json.loads(request.POST.get('faq_en', '[]'))
        
        # Update Arabic content
        settings.terms_conditions_ar = request.POST.get('terms_conditions_ar', '')
        settings.privacy_policy_ar = request.POST.get('privacy_policy_ar', '')
        settings.faq_ar = json.loads(request.POST.get('faq_ar', '[]'))
        
        # Update social media links
        settings.instagram_link = request.POST.get('instagram_link', '')
        settings.tiktok_link = request.POST.get('tiktok_link', '')
        settings.facebook_link = request.POST.get('facebook_link', '')
        settings.twitter_link = request.POST.get('twitter_link', '')
        settings.youtube_link = request.POST.get('youtube_link', '')
        settings.linkedin_link = request.POST.get('linkedin_link', '')
        
        # Update contact information
        settings.whatsapp_number = request.POST.get('whatsapp_number', '')
        
        # Update metadata
        settings.updated_by = request.user
        settings.save()
        
        messages.success(request, 'Landing page settings updated successfully')
        return redirect('admin_panel:landing_page_settings')
    
    context = {
        'settings': settings,
    }
    
    return render(request, 'admin_panel/landing_page_settings.html', context)


# API Endpoints for Landing Page Content
@api_view(['GET'])
@permission_classes([AllowAny])  # Ensure this API is publicly accessible
@swagger_auto_schema(
    operation_description='Get complete landing page content in both English and Arabic',
    responses={
        200: openapi.Response(
            description='Successfully retrieved landing page content in both languages',
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'english': openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'terms_conditions': openapi.Schema(type=openapi.TYPE_STRING, description='Terms and conditions text in English'),
                            'privacy_policy': openapi.Schema(type=openapi.TYPE_STRING, description='Privacy policy text in English'),
                            'faq': openapi.Schema(
                                type=openapi.TYPE_ARRAY,
                                items=openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        'question': openapi.Schema(type=openapi.TYPE_STRING, description='FAQ question in English'),
                                        'answer': openapi.Schema(type=openapi.TYPE_STRING, description='FAQ answer in English')
                                    }
                                ),
                                description='List of FAQ items in English'
                            )
                        },
                        description='English content'
                    ),
                    'arabic': openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'terms_conditions': openapi.Schema(type=openapi.TYPE_STRING, description='Terms and conditions text in Arabic'),
                            'privacy_policy': openapi.Schema(type=openapi.TYPE_STRING, description='Privacy policy text in Arabic'),
                            'faq': openapi.Schema(
                                type=openapi.TYPE_ARRAY,
                                items=openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        'question': openapi.Schema(type=openapi.TYPE_STRING, description='FAQ question in Arabic'),
                                        'answer': openapi.Schema(type=openapi.TYPE_STRING, description='FAQ answer in Arabic')
                                    }
                                ),
                                description='List of FAQ items in Arabic'
                            )
                        },
                        description='Arabic content'
                    ),
                    'social_media': openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'instagram': openapi.Schema(type=openapi.TYPE_STRING, description='Instagram profile URL'),
                            'tiktok': openapi.Schema(type=openapi.TYPE_STRING, description='TikTok profile URL'),
                            'facebook': openapi.Schema(type=openapi.TYPE_STRING, description='Facebook profile URL'),
                            'twitter': openapi.Schema(type=openapi.TYPE_STRING, description='Twitter profile URL'),
                            'linkedin': openapi.Schema(type=openapi.TYPE_STRING, description='LinkedIn profile URL')
                        },
                        description='Social media links (same for both languages)'
                    ),
                    'contact': openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'whatsapp': openapi.Schema(type=openapi.TYPE_STRING, description='WhatsApp contact number')
                        },
                        description='Contact information (same for both languages)'
                    ),
                    'last_updated': openapi.Schema(
                        type=openapi.TYPE_STRING, 
                        format=openapi.FORMAT_DATETIME,
                        description='Last update timestamp in ISO format'
                    )
                },
                example={
                    "english": {
                        "terms_conditions": "Welcome to Rabet - Terms and Conditions...",
                        "privacy_policy": "Privacy Policy for Rabet platform...",
                        "faq": [
                            {
                                "question": "What is Rabet?",
                                "answer": "Rabet is a secure payment platform for Saudi Arabia..."
                            },
                            {
                                "question": "How do I create an account?",
                                "answer": "You can create an account by visiting our registration page..."
                            }
                        ]
                    },
                    "arabic": {
                        "terms_conditions": "مرحباً بك في رابط - الشروط والأحكام...",
                        "privacy_policy": "سياسة الخصوصية لمنصة رابط...",
                        "faq": [
                            {
                                "question": "ما هو رابط؟",
                                "answer": "رابط هو منصة دفع آمنة للمملكة العربية السعودية..."
                            },
                            {
                                "question": "كيف أنشئ حساب؟",
                                "answer": "يمكنك إنشاء حساب عن طريق زيارة صفحة التسجيل..."
                            }
                        ]
                    },
                    "social_media": {
                        "instagram": "https://instagram.com/rabet",
                        "tiktok": "https://tiktok.com/@rabet",
                        "facebook": "https://facebook.com/rabet",
                        "twitter": "https://twitter.com/rabet",
                        "linkedin": "https://linkedin.com/company/rabet"
                    },
                    "contact": {
                        "whatsapp": "+966501234567"
                    },
                    "last_updated": "2024-01-15T10:30:00Z"
                }
            )
        ),
        500: openapi.Response(
            description='Server error',
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'error': openapi.Schema(type=openapi.TYPE_STRING, description='Error message')
                },
                example={
                    "error": "Failed to retrieve landing page content: Database connection error"
                }
            )
        )
    }
)
def api_landing_page_content(request):
    """
    API endpoint to get complete landing page content
    
    Retrieves landing page content in both English and Arabic including:
    - Terms & conditions
    - Privacy policy 
    - FAQ items
    - Social media links
    - Contact information
    """
    try:
        settings = LandingPageSettings.get_settings()
        
        # Build complete content response with both languages
        content = {
            'english': {
                'terms_conditions': settings.terms_conditions_en,
                'privacy_policy': settings.privacy_policy_en,
                'faq': settings.faq_en,
            },
            'arabic': {
                'terms_conditions': settings.terms_conditions_ar,
                'privacy_policy': settings.privacy_policy_ar,
                'faq': settings.faq_ar,
            },
            'social_media': {
                'instagram': settings.instagram_link,
                'tiktok': settings.tiktok_link,
                'facebook': settings.facebook_link,
                'twitter': settings.twitter_link,
                'youtube': settings.youtube_link,
                'linkedin': settings.linkedin_link,
            },
            'contact': {
                'whatsapp': settings.whatsapp_number,
            },
            'last_updated': settings.updated_at.isoformat() if settings.updated_at else None
        }
        
        return Response(content, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': f'Failed to retrieve landing page content: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ================================
# DISPUTE MANAGEMENT VIEWS
# ================================

@login_required
@user_passes_test(is_admin)
def disputes_management(request):
    """View all disputes with filtering and search"""
    
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('search', '')
    page = request.GET.get('page', 1)
    
    # Base queryset
    queryset = Dispute.objects.select_related(
        'order', 'order__product', 'order__buyer', 'order__seller',
        'created_by', 'resolved_by'
    ).order_by('-created_at')
    
    # Apply filters
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    
    if search_query:
        queryset = queryset.filter(
            Q(order__id__icontains=search_query) |
            Q(order__buyer__username__icontains=search_query) |
            Q(order__buyer__email__icontains=search_query) |
            Q(order__seller__username__icontains=search_query) |
            Q(order__seller__business_name__icontains=search_query) |
            Q(dispute_reason__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(queryset, 20)
    disputes = paginator.get_page(page)
    
    # Statistics
    total_disputes = Dispute.objects.count()
    open_disputes = Dispute.objects.filter(status='open').count()
    resolved_disputes = Dispute.objects.filter(status='resolved').count()
    
    # Resolution statistics
    refunded_count = Dispute.objects.filter(
        status='resolved', 
        resolution='refund_buyer'
    ).count()
    released_count = Dispute.objects.filter(
        status='resolved', 
        resolution='release_seller'
    ).count()
    
    context = {
        'disputes': disputes,
        'status_filter': status_filter,
        'search_query': search_query,
        'total_disputes': total_disputes,
        'open_disputes': open_disputes,
        'resolved_disputes': resolved_disputes,
        'refunded_count': refunded_count,
        'released_count': released_count,
        'status_choices': Dispute.STATUS_CHOICES,
    }
    
    return render(request, 'admin_panel/disputes_management.html', context)


@login_required
@user_passes_test(is_admin)
def dispute_detail(request, dispute_id):
    """View detailed information about a specific dispute"""
    
    dispute = get_object_or_404(
        Dispute.objects.select_related(
            'order', 'order__product', 'order__buyer', 'order__seller',
            'order__payment_link', 'created_by', 'resolved_by'
        ),
        id=dispute_id
    )
    
    # Get order history
    order = dispute.order
    
    context = {
        'dispute': dispute,
        'order': order,
        'payment_link': order.payment_link if order.payment_link else None,
        'resolution_choices': Dispute.RESOLUTION_CHOICES,
    }
    
    return render(request, 'admin_panel/dispute_detail.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def resolve_dispute(request, dispute_id):
    """Resolve a dispute"""
    
    dispute = get_object_or_404(Dispute, id=dispute_id)
    
    if dispute.status != 'open':
        messages.error(request, 'This dispute has already been resolved.')
        return redirect('admin_panel:dispute_detail', dispute_id=dispute_id)
    
    resolution = request.POST.get('resolution')
    resolution_notes = request.POST.get('resolution_notes', '')
    
    if resolution not in ['refund_buyer', 'release_seller']:
        messages.error(request, 'Invalid resolution choice.')
        return redirect('admin_panel:dispute_detail', dispute_id=dispute_id)
    
    try:
        # Resolve the dispute using the model method
        dispute.resolve_dispute(
            resolution=resolution,
            resolved_by=request.user,
            resolution_notes=resolution_notes
        )
        
        # Send email notifications
        try:
            DisputeEmailService.send_dispute_resolved_notification(dispute)
            email_status = "Email notifications sent successfully."
        except Exception as e:
            email_status = f"Dispute resolved but email notification failed: {str(e)}"
        
        action_taken = 'Refunded to buyer' if resolution == 'refund_buyer' else 'Released to seller'
        messages.success(
            request, 
            f'Dispute resolved successfully. {action_taken}. {email_status}'
        )
        
        # Update admin settings if needed
        admin_settings, created = AdminSettings.objects.get_or_create(id=1)
        admin_settings.total_disputes_resolved = Dispute.objects.filter(status='resolved').count()
        admin_settings.save()
        
    except Exception as e:
        messages.error(request, f'Error resolving dispute: {str(e)}')
    
    return redirect('admin_panel:disputes_management')


@login_required
@user_passes_test(is_admin)
def dispute_statistics(request):
    """Dispute Statistics View"""
    
    # Get date range filters
    date_filter = request.GET.get('period', '30')  # Default last 30 days
    
    try:
        days = int(date_filter)
    except (ValueError, TypeError):
        days = 30
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)
    
    # Basic dispute metrics
    total_disputes = Dispute.objects.count()
    period_disputes = Dispute.objects.filter(created_at__gte=start_date).count()
    
    # Status breakdown
    status_stats = Dispute.objects.values('status').annotate(count=Count('id'))
    status_dict = {item['status']: item['count'] for item in status_stats}
    
    # Recent disputes activity
    recent_disputes = Dispute.objects.select_related(
        'order__buyer', 'order__seller', 'order__product', 'created_by'
    ).order_by('-created_at')[:10]
    
    # Monthly trend data for chart
    monthly_data = []
    for i in range(6):  # Last 6 months
        month_start = (end_date.replace(day=1) - timedelta(days=32*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        month_disputes = Dispute.objects.filter(
            created_at__range=[month_start, month_end]
        ).count()
        monthly_data.append({
            'month': month_start.strftime('%b %Y'),
            'disputes': month_disputes
        })
    
    monthly_data.reverse()  # Show chronologically
    
    context = {
        'total_disputes': total_disputes,
        'period_disputes': period_disputes,
        'status_stats': status_dict,
        'recent_disputes': recent_disputes,
        'monthly_data': monthly_data,
        'selected_period': date_filter,
    }
    
    return render(request, 'admin_panel/dispute_statistics.html', context)


# ==========================
# ORDER MANAGEMENT VIEWS
# ==========================

@login_required
@user_passes_test(is_admin)
def orders_management(request):
    """Orders Management - Main orders list with filtering and search"""
    
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('search', '').strip()
    payment_method_filter = request.GET.get('payment_method', '')
    date_filter = request.GET.get('date_range', '')
    
    # Base queryset with related data
    orders = Order.objects.select_related(
        'buyer', 'seller', 'product', 'payment_link'
    ).order_by('-date_created')
    
    # Apply filters
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    if payment_method_filter:
        orders = orders.filter(method_of_payment=payment_method_filter)
    
    if search_query:
        orders = orders.filter(
            Q(buyer__username__icontains=search_query) |
            Q(seller__username__icontains=search_query) |
            Q(product__name__icontains=search_query) |
            Q(ref_number__icontains=search_query) |
            Q(id__icontains=search_query)
        )
    
    # Date range filter
    if date_filter:
        try:
            days = int(date_filter)
            start_date = timezone.now() - timedelta(days=days)
            orders = orders.filter(date_created__gte=start_date)
        except (ValueError, TypeError):
            pass
    
    # Pagination
    paginator = Paginator(orders, 25)  # 25 orders per page
    page_number = request.GET.get('page')
    page_orders = paginator.get_page(page_number)
    
    # Statistics for the current filtered set
    stats = {
        'total_orders': orders.count(),
        'total_revenue': orders.aggregate(total=Sum('price_paid'))['total'] or 0,
        'status_breakdown': orders.values('status').annotate(count=Count('id')),
        'payment_method_breakdown': orders.values('method_of_payment').annotate(count=Count('id')),
    }
    
    # Convert to dictionary for easier template access
    status_dict = {item['status']: item['count'] for item in stats['status_breakdown']}
    payment_dict = {item['method_of_payment']: item['count'] for item in stats['payment_method_breakdown']}
    
    context = {
        'orders': page_orders,
        'stats': stats,
        'status_dict': status_dict,
        'payment_dict': payment_dict,
        'status_choices': Order.STATUS_CHOICES,
        'payment_method_choices': Order.PAYMENT_METHOD_CHOICES,
        
        # Filter values for form persistence
        'current_status': status_filter,
        'current_search': search_query,
        'current_payment_method': payment_method_filter,
        'current_date_range': date_filter,
        
        'page_title': 'Orders Management',
    }
    
    return render(request, 'admin_panel/orders_management.html', context)


@login_required
@user_passes_test(is_admin)
def order_detail(request, order_id):
    """Order Detail View with actions"""
    
    try:
        order = Order.objects.select_related(
            'buyer', 'seller', 'product', 'payment_link'
        ).get(id=order_id)
    except Order.DoesNotExist:
        messages.error(request, 'Order not found.')
        return redirect('admin_panel:orders_management')
    
    # Get any related dispute
    dispute = None
    try:
        dispute = order.dispute
    except Dispute.DoesNotExist:
        dispute = None
    
    # Order timeline events
    timeline_events = []
    
    # Add creation event
    timeline_events.append({
        'date': order.date_created,
        'event': 'Order Created',
        'description': f'Order created by {order.buyer.username}',
        'status': 'info'
    })
    
    # Add shipping event
    if order.date_shipped:
        timeline_events.append({
            'date': order.date_shipped,
            'event': 'Order Shipped',
            'description': f'Shipped via {order.delivery_company or "Unknown carrier"}',
            'status': 'primary'
        })
    
    # Add delivery event
    if order.date_delivered:
        timeline_events.append({
            'date': order.date_delivered,
            'event': 'Order Delivered',
            'description': 'Order marked as delivered',
            'status': 'success'
        })
    
    # Add confirmation event
    if order.date_confirmed:
        timeline_events.append({
            'date': order.date_confirmed,
            'event': 'Order Confirmed',
            'description': f'Confirmed by {order.buyer.username}',
            'status': 'success'
        })
    
    # Add dispute events
    if dispute:
        timeline_events.append({
            'date': dispute.created_at,
            'event': 'Dispute Created',
            'description': f'Dispute: {dispute.dispute_reason}',
            'status': 'warning'
        })
        
        if dispute.resolved_at:
            timeline_events.append({
                'date': dispute.resolved_at,
                'event': 'Dispute Resolved',
                'description': f'Resolution: {dispute.resolution}',
                'status': 'success'
            })
    
    # Sort timeline by date
    timeline_events.sort(key=lambda x: x['date'], reverse=True)
    
    # Handle form submissions
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_status':
            new_status = request.POST.get('status')
            if new_status in dict(Order.STATUS_CHOICES).keys():
                try:
                    old_status = order.status
                    order.status = new_status
                    order.save()
                    messages.success(request, f'Order status updated from {old_status} to {new_status}')
                    return redirect('admin_panel:order_detail', order_id=order_id)
                except Exception as e:
                    messages.error(request, f'Error updating status: {str(e)}')
        
        elif action == 'update_shipping':
            order.delivery_company = request.POST.get('delivery_company', '').strip()
            order.ref_number = request.POST.get('ref_number', '').strip()
            order.other_info = request.POST.get('other_info', '').strip()
            try:
                order.save()
                messages.success(request, 'Shipping information updated successfully')
                return redirect('admin_panel:order_detail', order_id=order_id)
            except Exception as e:
                messages.error(request, f'Error updating shipping info: {str(e)}')
        
        elif action == 'add_note':
            note = request.POST.get('note', '').strip()
            if note:
                if order.notes:
                    order.notes += f"\n[{timezone.now().strftime('%Y-%m-%d %H:%M')}] {note}"
                else:
                    order.notes = f"[{timezone.now().strftime('%Y-%m-%d %H:%M')}] {note}"
                try:
                    order.save()
                    messages.success(request, 'Note added successfully')
                    return redirect('admin_panel:order_detail', order_id=order_id)
                except Exception as e:
                    messages.error(request, f'Error adding note: {str(e)}')
    
    context = {
        'order': order,
        'dispute': dispute,
        'timeline_events': timeline_events,
        'status_choices': Order.STATUS_CHOICES,
        'page_title': f'Order #{str(order.id)[:8]}',
    }
    
    return render(request, 'admin_panel/order_detail.html', context)


@login_required
@user_passes_test(is_admin)
def orders_analytics(request):
    """Orders Analytics Dashboard"""
    
    # Date range filter
    date_filter = request.GET.get('period', '30')
    try:
        days = int(date_filter)
    except (ValueError, TypeError):
        days = 30
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)
    
    # Basic metrics
    total_orders = Order.objects.count()
    period_orders = Order.objects.filter(date_created__gte=start_date)
    period_orders_count = period_orders.count()
    
    # Revenue metrics
    total_revenue = Order.objects.aggregate(total=Sum('price_paid'))['total'] or 0
    period_revenue = period_orders.aggregate(total=Sum('price_paid'))['total'] or 0
    avg_order_value = period_orders.aggregate(avg=Avg('price_paid'))['avg'] or 0
    
    # Status distribution
    status_stats = period_orders.values('status').annotate(count=Count('id'))
    status_dict = {item['status']: item['count'] for item in status_stats}
    
    # Payment method distribution
    payment_stats = period_orders.values('method_of_payment').annotate(count=Count('id'))
    payment_dict = {item['method_of_payment']: item['count'] for item in payment_stats}
    
    # Daily orders trend (last 30 days)
    daily_data = []
    for i in range(min(days, 30)):
        date = end_date - timedelta(days=i)
        day_orders = Order.objects.filter(date_created__date=date.date()).count()
        day_revenue = Order.objects.filter(date_created__date=date.date()).aggregate(
            total=Sum('price_paid')
        )['total'] or 0
        daily_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'orders': day_orders,
            'revenue': float(day_revenue)
        })
    
    daily_data.reverse()  # Show chronologically
    
    # Top products by orders
    top_products = period_orders.values(
        'product__name', 'product__id'
    ).annotate(
        order_count=Count('id'),
        total_revenue=Sum('price_paid')
    ).order_by('-order_count')[:10]
    
    # Top sellers by orders
    top_sellers = period_orders.values(
        'seller__username', 'seller__id'
    ).annotate(
        order_count=Count('id'),
        total_revenue=Sum('price_paid')
    ).order_by('-order_count')[:10]
    
    # Average delivery time (for delivered orders)
    delivered_orders = period_orders.filter(
        status='delivered', 
        date_delivered__isnull=False
    )
    
    avg_delivery_time = None
    if delivered_orders.exists():
        delivery_times = []
        for order in delivered_orders:
            if order.date_shipped and order.date_delivered:
                delivery_time = (order.date_delivered - order.date_shipped).days
                delivery_times.append(delivery_time)
        
        if delivery_times:
            avg_delivery_time = sum(delivery_times) / len(delivery_times)
    
    # Conversion rate (if we have payment links data)
    total_payment_links = ProductLink.objects.filter(created_at__gte=start_date).count()
    orders_from_links = period_orders.filter(payment_link__isnull=False).count()
    conversion_rate = 0
    if total_payment_links > 0:
        conversion_rate = (orders_from_links / total_payment_links) * 100
    
    context = {
        'total_orders': total_orders,
        'period_orders_count': period_orders_count,
        'total_revenue': total_revenue,
        'period_revenue': period_revenue,
        'avg_order_value': avg_order_value,
        'avg_delivery_time': avg_delivery_time,
        'conversion_rate': conversion_rate,
        
        'status_dict': status_dict,
        'payment_dict': payment_dict,
        'daily_data': daily_data,
        'top_products': top_products,
        'top_sellers': top_sellers,
        
        'selected_period': date_filter,
        'page_title': 'Orders Analytics',
    }
    
    return render(request, 'admin_panel/orders_analytics.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def bulk_order_action(request):
    """Bulk actions for orders"""
    import csv
    from django.http import HttpResponse
    
    action = request.POST.get('action')
    order_ids = request.POST.getlist('order_ids')
    
    if not order_ids:
        messages.error(request, 'No orders selected.')
        return redirect('admin_panel:orders_management')
    
    try:
        orders = Order.objects.filter(id__in=order_ids)
        
        if action == 'mark_shipped':
            updated_count = 0
            for order in orders:
                if order.status == 'paid':
                    order.status = 'shipped'
                    order.date_shipped = timezone.now()
                    order.save()
                    updated_count += 1
            
            if updated_count > 0:
                messages.success(request, f'{updated_count} orders marked as shipped.')
            else:
                messages.warning(request, 'No orders were eligible to be marked as shipped.')
        
        elif action == 'mark_delivered':
            updated_count = 0
            for order in orders:
                if order.status == 'shipped':
                    order.status = 'delivered'
                    order.date_delivered = timezone.now()
                    order.save()
                    updated_count += 1
            
            if updated_count > 0:
                messages.success(request, f'{updated_count} orders marked as delivered.')
            else:
                messages.warning(request, 'No orders were eligible to be marked as delivered.')
        
        elif action == 'export_csv':
            # Implement CSV export functionality
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="orders_export.csv"'
            
            writer = csv.writer(response)
            writer.writerow([
                'Order ID', 'Buyer', 'Seller', 'Product', 'Status', 
                'Price Paid', 'Payment Method', 'Date Created', 
                'Date Shipped', 'Date Delivered'
            ])
            
            for order in orders:
                writer.writerow([
                    str(order.id),
                    order.buyer.username,
                    order.seller.username,
                    order.product.name,
                    order.status,
                    order.price_paid,
                    order.method_of_payment,
                    order.date_created.strftime('%Y-%m-%d %H:%M'),
                    order.date_shipped.strftime('%Y-%m-%d %H:%M') if order.date_shipped else '',
                    order.date_delivered.strftime('%Y-%m-%d %H:%M') if order.date_delivered else '',
                ])
            
            return response
        
        else:
            messages.error(request, 'Invalid action selected.')
    
    except Exception as e:
        messages.error(request, f'Error performing bulk action: {str(e)}')
    
    return redirect('admin_panel:orders_management')
