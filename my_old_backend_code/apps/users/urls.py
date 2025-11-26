from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Authentication Endpoints
    
    # NEW MULTI-STEP REGISTRATION
    path('auth/register/step1/phone/', views.PhoneRegistrationView.as_view(), name='phone_registration'),
    path('auth/register/step2/email/', views.EmailRegistrationView.as_view(), name='email_registration'),
    path('auth/register/step3/email-verify/', views.EmailVerificationView.as_view(), name='email_verification'),
    path('auth/register/step4/password/', views.PasswordSetupView.as_view(), name='password_setup'),
    path('auth/register/step5/complete-seller/', views.CompleteSellerRegistrationView.as_view(), name='complete_seller_registration'),
    path('auth/register/step5/complete-buyer/', views.CompleteBuyerRegistrationView.as_view(), name='complete_buyer_registration'),
    path('auth/register/resend-otp/', views.ResendOTPView.as_view(), name='resend_otp'),
    

    
    # Seller Authentication (OTP-based and Password-based)
    path('auth/seller/login/', views.SellerLoginView.as_view(), name='seller_login'),
    path('auth/seller/otp-request/', views.SellerOTPRequestView.as_view(), name='seller_otp_request'),
    path('auth/seller/otp-verify/', views.SellerOTPVerificationView.as_view(), name='seller_otp_verify'),
    
    # Buyer Authentication (OTP-based and Password-based)
    path('auth/buyer/login/', views.BuyerLoginView.as_view(), name='buyer_login'),
    path('auth/buyer/otp-request/', views.BuyerOTPRequestView.as_view(), name='buyer_otp_request'),
    path('auth/buyer/otp-verify/', views.BuyerOTPVerificationView.as_view(), name='buyer_otp_verify'),
    
    # Admin Authentication (Password-based)
    path('auth/admin/login/', views.AdminLoginView.as_view(), name='admin_login'),
    path('auth/admin/password-change/', views.AdminPasswordChangeView.as_view(), name='admin_password_change'),
    
    # General Authentication
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('auth/token/refresh/', views.TokenRefreshCookieAPIView.as_view(), name='token_refresh'),
    path('auth/verify/', views.VerifyCookieAuthView.as_view(), name='verify_auth'),
    
    # Password Reset
    path('auth/password-reset/request/', views.PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('auth/password-reset/verify-otp/', views.PasswordResetVerifyOTPView.as_view(), name='password_reset_verify_otp'),
    path('auth/password-reset/confirm/', views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # OTP Management
    path('auth/otp/request/', views.OTPRequestView.as_view(), name='otp_request'),
    path('auth/verify/phone-email/', views.PhoneEmailVerificationView.as_view(), name='verify_phone_email'),
    
    # User Profile Management
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
    
    # KYC Management
    path('kyc/upload/', views.KYCDocumentUploadView.as_view(), name='kyc_upload'),
    
    # Admin-only Endpoints
    path('admin/users/', views.UserListView.as_view(), name='admin_user_list'),
    path('admin/kyc/', views.AdminKYCManagementView.as_view(), name='admin_kyc_list'),
    path('admin/kyc/<int:user_id>/', views.AdminKYCManagementView.as_view(), name='admin_kyc_manage'),
    path('admin/email-test/', views.EmailTestView.as_view(), name='admin_email_test'),
] 