from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError as DjangoValidationError
import datetime
import random
import string
import re
from .models import User, validate_phone, validate_iban, validate_identity_number
from datetime import datetime, timedelta
from django.conf import settings





class AdminLoginSerializer(serializers.Serializer):
    """Serializer for admin login (with password)"""
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        try:
            user = User.objects.get(username=username, user_type='admin')
        except User.DoesNotExist:
            raise serializers.ValidationError("Admin not found")
        
        if not user.check_password(password):
            raise serializers.ValidationError("Incorrect password")
        
        if not user.is_active:
            raise serializers.ValidationError("Account disabled")
        
        attrs['user'] = user
        return attrs


class SellerOTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        # Validate phone if provided
        if phone:
            try:
                validate_phone(phone)
            except DjangoValidationError as e:
                raise serializers.ValidationError({'phone': e.message})
        
        user = None
        if email:
            try:
                user = User.objects.get(email=email, user_type='seller')
            except User.DoesNotExist:
                raise serializers.ValidationError("Seller not found with this email")
        elif phone:
            try:
                user = User.objects.get(phone=phone, user_type='seller')
            except User.DoesNotExist:
                raise serializers.ValidationError("Seller not found with this phone")
        
        if not user.is_active:
            raise serializers.ValidationError("Account disabled")
        
        attrs['user'] = user
        return attrs


class BuyerOTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        # Validate phone if provided
        if phone:
            try:
                validate_phone(phone)
            except DjangoValidationError as e:
                raise serializers.ValidationError({'phone': e.message})
        
        user = None
        if email:
            try:
                user = User.objects.get(email=email, user_type='buyer')
            except User.DoesNotExist:
                raise serializers.ValidationError("Buyer not found with this email")
        elif phone:
            try:
                user = User.objects.get(phone=phone, user_type='buyer')
            except User.DoesNotExist:
                raise serializers.ValidationError("Buyer not found with this phone")
        
        if not user.is_active:
            raise serializers.ValidationError("Account disabled")
        
        attrs['user'] = user
        return attrs


class SellerOTPVerificationSerializer(serializers.Serializer):
    """Serializer for OTP verification (seller login)"""
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    otp_code = serializers.CharField(max_length=6)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        otp_code = attrs.get('otp_code')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        # Find seller user
        user = None
        if email:
            try:
                user = User.objects.get(email=email, user_type='seller')
            except User.DoesNotExist:
                raise serializers.ValidationError("Seller not found")
        elif phone:
            try:
                user = User.objects.get(phone=phone, user_type='seller')
            except User.DoesNotExist:
                raise serializers.ValidationError("Seller not found")
        
        # Verify OTP code
        if not user.verify_otp(otp_code):
            raise serializers.ValidationError("Invalid or expired OTP code")
        
        attrs['user'] = user
        return attrs


class BuyerOTPVerificationSerializer(serializers.Serializer):
    """Serializer for OTP verification (buyer login)"""
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    otp_code = serializers.CharField(max_length=6)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        otp_code = attrs.get('otp_code')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        # Find buyer user
        user = None
        if email:
            try:
                user = User.objects.get(email=email, user_type='buyer')
            except User.DoesNotExist:
                raise serializers.ValidationError("Buyer not found")
        elif phone:
            try:
                user = User.objects.get(phone=phone, user_type='buyer')
            except User.DoesNotExist:
                raise serializers.ValidationError("Buyer not found")
        
        # Verify OTP code
        if not user.verify_otp(otp_code):
            raise serializers.ValidationError("Invalid or expired OTP code")
        
        attrs['user'] = user
        return attrs


class PhoneEmailVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    otp_code = serializers.CharField(max_length=6)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        otp_code = attrs.get('otp_code')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        # Find user
        user = None
        if email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                raise serializers.ValidationError("User not found")
        elif phone:
            try:
                user = User.objects.get(phone=phone)
            except User.DoesNotExist:
                raise serializers.ValidationError("User not found")
        
        if not user.verify_otp(otp_code):
            raise serializers.ValidationError("Invalid or expired OTP code")
        
        attrs['user'] = user
        return attrs


class KYCDocumentUploadSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = User
        fields = [
            'national_id', 'iban_document', 'business_license',
            'iban', 'account_holder_name'
        ]
    
    def validate_iban(self, value):
        if value:
            try:
                validate_iban(value)
            except DjangoValidationError as e:
                raise serializers.ValidationError(e.message)
        return value
    
    def validate(self, attrs):
        # Remove required validation for file fields
        if not attrs.get('iban'):
            raise serializers.ValidationError("IBAN is required")
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    kyc_complete = serializers.SerializerMethodField()
    can_create_links = serializers.SerializerMethodField()
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone', 'user_type',
            'full_name', 'business_name', 'kyc_status',
            'is_phone_verified', 'is_email_verified',
            'kyc_submitted_at', 'kyc_approved_at', 'kyc_rejected_at',
            'kyc_rejection_reason', 'total_revenue', 'total_orders',
            'kyc_complete', 'can_create_links', 'profile_image_url', 'profile_image'
        ]
        read_only_fields = [
            'id', 'username', 'user_type', 'kyc_status',
            'is_phone_verified', 'is_email_verified',
            'kyc_submitted_at', 'kyc_approved_at', 'kyc_rejected_at',
            'kyc_rejection_reason', 'total_revenue', 'total_orders', 'profile_image_url'
        ]
    
    def get_kyc_complete(self, obj):
        return obj.is_kyc_complete()
    
    def get_can_create_links(self, obj):
        return obj.can_create_payment_links()
    
    def get_profile_image_url(self, obj):
        """Get the profile image URL"""
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None
    
    def validate_phone(self, value):
        if value:
            try:
                validate_phone(value)
            except DjangoValidationError as e:
                raise serializers.ValidationError(e.message)
        return value


class UserAuthResponseSerializer(serializers.ModelSerializer):
    """Serializer pour les réponses d'authentification - évite les champs d'images"""
    kyc_complete = serializers.SerializerMethodField()
    can_create_links = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone', 'user_type',
            'full_name', 'business_name', 'kyc_status',
            'is_phone_verified', 'is_email_verified',
            'kyc_submitted_at', 'kyc_approved_at', 'kyc_rejected_at',
            'total_revenue', 'total_orders',
            'kyc_complete', 'can_create_links'
        ]
        read_only_fields = [
            'id', 'username', 'user_type', 'kyc_status',
            'is_phone_verified', 'is_email_verified',
            'kyc_submitted_at', 'kyc_approved_at', 'kyc_rejected_at',
            'total_revenue', 'total_orders'
        ]
    
    def get_kyc_complete(self, obj):
        return obj.is_kyc_complete()
    
    def get_can_create_links(self, obj):
        return obj.can_create_payment_links()


class UserKYCStatusSerializer(serializers.ModelSerializer):
    # Champs d'images sérialisés de manière sécurisée
    national_id_url = serializers.SerializerMethodField()
    iban_document_url = serializers.SerializerMethodField()
    business_license_url = serializers.SerializerMethodField()
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'full_name', 'business_name',
            'kyc_status', 'kyc_submitted_at', 'kyc_rejection_reason',
            'national_id_url', 'iban_document_url', 'business_license_url',
            'iban', 'account_holder_name', 'profile_image_url'
        ]
        read_only_fields = [
            'id', 'username', 'full_name', 'business_name',
            'kyc_submitted_at', 'national_id_url', 'iban_document_url',
            'business_license_url', 'iban', 'account_holder_name', 'profile_image_url'
        ]
    
    def get_national_id_url(self, obj):
        if obj.national_id and hasattr(obj.national_id, 'url'):
            return obj.national_id.url
        return None
    
    def get_iban_document_url(self, obj):
        if obj.iban_document and hasattr(obj.iban_document, 'url'):
            return obj.iban_document.url
        return None
    
    def get_business_license_url(self, obj):
        if obj.business_license and hasattr(obj.business_license, 'url'):
            return obj.business_license.url
        return None
    
    def get_profile_image_url(self, obj):
        """Get the profile image URL"""
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None


class AdminPasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    new_password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords do not match")
        return attrs
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if user.user_type != 'admin':
            raise serializers.ValidationError("Only admins can change their password")
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect")
        return value


class UserListSerializer(serializers.ModelSerializer):
    kyc_complete = serializers.SerializerMethodField()
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone', 'user_type',
            'full_name', 'business_name', 'kyc_status',
            'is_active', 'date_joined', 'total_revenue',
            'total_orders', 'kyc_complete', 'is_phone_verified',
            'is_email_verified', 'profile_image_url'
        ]
    
    def get_kyc_complete(self, obj):
        return obj.is_kyc_complete()
    
    def get_profile_image_url(self, obj):
        """Get the profile image URL"""
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None


class OTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    purpose = serializers.ChoiceField(
        choices=[
            ('login', 'Connexion'),
            ('verify_phone', 'Vérifier téléphone'),
            ('verify_email', 'Vérifier email'),
        ],
        default='login'
    )
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        
        if not email and not phone:
            raise serializers.ValidationError("Email ou téléphone requis")
        
        if phone:
            try:
                validate_phone(phone)
            except DjangoValidationError as e:
                raise serializers.ValidationError({'phone': e.message})
        
        return attrs


class UserMinimalAuthSerializer(serializers.ModelSerializer):
    """Serializer minimal pour l'authentification - évite tous les champs d'images et méthodes problématiques"""
    
    profile_image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'phone', 'user_type',
            'full_name', 'business_name', 'kyc_status',
            'is_phone_verified', 'is_email_verified',
            'total_revenue', 'total_orders', 'profile_image_url'
        ]
        read_only_fields = [
            'id', 'username', 'user_type', 'kyc_status',
            'is_phone_verified', 'is_email_verified',
            'total_revenue', 'total_orders', 'profile_image_url'
        ]
    
    def get_profile_image_url(self, obj):
        """Get the profile image URL"""
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None


class SellerLoginSerializer(serializers.Serializer):
    """Serializer for seller login with email/phone and password"""
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    password = serializers.CharField(required=False)
    otp_code = serializers.CharField(required=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        password = attrs.get('password')
        otp_code = attrs.get('otp_code')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        if not password and not otp_code:
            raise serializers.ValidationError("Password or OTP code required")
        
        # Find seller user
        user = None
        if email:
            try:
                user = User.objects.get(email=email, user_type='seller')
            except User.DoesNotExist:
                raise serializers.ValidationError("Seller not found")
        elif phone:
            try:
                user = User.objects.get(phone=phone, user_type='seller')
            except User.DoesNotExist:
                raise serializers.ValidationError("Seller not found")
        
        if not user.is_active:
            raise serializers.ValidationError("Account disabled")
        
        # Verify password or OTP
        if password:
            if not user.check_password(password):
                raise serializers.ValidationError("Invalid password")
        elif otp_code:
            if not user.verify_otp(otp_code):
                raise serializers.ValidationError("Invalid or expired OTP code")
        
        attrs['user'] = user
        return attrs


class BuyerLoginSerializer(serializers.Serializer):
    """Serializer for buyer login with email/phone and password"""
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    password = serializers.CharField(required=False)
    otp_code = serializers.CharField(required=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        password = attrs.get('password')
        otp_code = attrs.get('otp_code')
        
        if not email and not phone:
            raise serializers.ValidationError("Email or phone required")
        
        if not password and not otp_code:
            raise serializers.ValidationError("Password or OTP code required")
        
        # Find buyer user
        user = None
        if email:
            try:
                user = User.objects.get(email=email, user_type='buyer')
            except User.DoesNotExist:
                raise serializers.ValidationError("Buyer not found")
        elif phone:
            try:
                user = User.objects.get(phone=phone, user_type='buyer')
            except User.DoesNotExist:
                raise serializers.ValidationError("Buyer not found")
        
        if not user.is_active:
            raise serializers.ValidationError("Account disabled")
        
        # Verify password or OTP
        if password:
            if not user.check_password(password):
                raise serializers.ValidationError("Invalid password")
        elif otp_code:
            if not user.verify_otp(otp_code):
                raise serializers.ValidationError("Invalid or expired OTP code")
        
        attrs['user'] = user
        return attrs


# New serializers for multi-step registration

class PhoneRegistrationSerializer(serializers.Serializer):
    """Step 1: Phone number registration (no OTP verification)"""
    phone = serializers.CharField(required=True)
    user_type = serializers.ChoiceField(choices=[('buyer', 'Buyer'), ('seller', 'Seller')])
    
    def validate_phone(self, value):
        if value:
            try:
                validate_phone(value)
            except DjangoValidationError as e:
                raise serializers.ValidationError(e.message)
        
        # Check if phone already exists
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("This phone number is already registered")
        
        return value


class EmailRegistrationSerializer(serializers.Serializer):
    """Step 2: Email registration (previously step 3)"""
    phone = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        # Check if email already exists
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already registered")
        return value
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        
        try:
            user = User.objects.get(phone=phone)
            # No need to check is_phone_verified anymore since we skip phone verification
        except User.DoesNotExist:
            raise serializers.ValidationError("Phone number not found")
        
        attrs['user'] = user
        return attrs


class EmailVerificationSerializer(serializers.Serializer):
    """Step 3: Email OTP verification (previously step 4)"""
    phone = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    otp_code = serializers.CharField(max_length=6, required=True)
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        email = attrs.get('email')
        otp_code = attrs.get('otp_code')
        
        try:
            user = User.objects.get(phone=phone, email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found with this phone and email")
        
        # No need to check is_phone_verified anymore since we skip phone verification
        
        if not user.verify_otp(otp_code):
            raise serializers.ValidationError("Invalid or expired OTP code")
        
        attrs['user'] = user
        return attrs


class PasswordSetupSerializer(serializers.Serializer):
    """Step 4: Password setup (previously step 5)"""
    phone = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, min_length=8)
    password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        email = attrs.get('email')
        password = attrs.get('password')
        password_confirm = attrs.get('password_confirm')
        
        # Check if passwords match
        if password != password_confirm:
            raise serializers.ValidationError("Passwords do not match")
        
        try:
            user = User.objects.get(phone=phone, email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")
        
        # Only check if email is verified (phone verification is skipped)
        if not user.is_email_verified:
            raise serializers.ValidationError("Email must be verified first")
        
        attrs['user'] = user
        return attrs
    
    def validate_password(self, value):
        """Validate password strength"""
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long")
        return value


class CompleteSellerRegistrationSerializer(serializers.Serializer):
    """Step 5: Complete seller registration (previously step 6)"""
    phone = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    username = serializers.CharField(required=True, min_length=3, max_length=150)
    full_name = serializers.CharField(required=True, max_length=100)
    business_name = serializers.CharField(required=False, max_length=100)
    iban = serializers.CharField(required=True, max_length=34)
    identity_number = serializers.CharField(required=True, max_length=10)
    profile_image = serializers.ImageField(required=False)
    
    def validate_username(self, value):
        """Validate that username contains only Latin characters"""
        if not value:
            raise serializers.ValidationError("Username is required")
        
        # Check if username contains only Latin characters (a-z, A-Z, 0-9, underscore, hyphen, dot)
        latin_pattern = r'^[a-zA-Z0-9._-]+$'
        
        if not re.match(latin_pattern, value):
            raise serializers.ValidationError(
                "Username must contain only Latin characters (a-z, A-Z, 0-9, ., _, -)"
            )
        
        # Check if username already exists
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("This username is already taken")
        
        return value
    
    def validate_iban(self, value):
        """Validate IBAN format"""
        try:
            validate_iban(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message)
        return value
    
    def validate_identity_number(self, value):
        """Validate identity number"""
        try:
            validate_identity_number(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message)
        
        # Check if identity number already exists
        if User.objects.filter(identity_number=value).exists():
            raise serializers.ValidationError("This identity number is already registered")
        
        return value
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        email = attrs.get('email')
        
        try:
            user = User.objects.get(phone=phone, email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")
        
        # Only check if email is verified (phone verification is skipped)
        if not user.is_email_verified:
            raise serializers.ValidationError("Email must be verified first")
        
        if user.user_type != 'seller':
            raise serializers.ValidationError("This endpoint is for sellers only")
        
        # Check if password is already set
        if not user.has_usable_password():
            raise serializers.ValidationError("Password must be set first")
        
        attrs['user'] = user
        return attrs


class CompleteBuyerRegistrationSerializer(serializers.Serializer):
    """Step 5: Complete buyer registration (previously step 6)"""
    phone = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    full_name = serializers.CharField(required=True, max_length=100)
    profile_image = serializers.ImageField(required=False)
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        email = attrs.get('email')
        
        try:
            user = User.objects.get(phone=phone, email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")
        
        # Only check if email is verified (phone verification is skipped)
        if not user.is_email_verified:
            raise serializers.ValidationError("Email must be verified first")
        
        if user.user_type != 'buyer':
            raise serializers.ValidationError("This endpoint is for buyers only")
        
        # Check if password is already set
        if not user.has_usable_password():
            raise serializers.ValidationError("Password must be set first")
        
        attrs['user'] = user
        return attrs


class ResendOTPSerializer(serializers.Serializer):
    """Serializer for resending OTP during registration process (only email now)"""
    phone = serializers.CharField(required=True)
    step = serializers.ChoiceField(choices=[('email', 'Email')])  # Only email step now
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        step = attrs.get('step')
        
        try:
            user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            raise serializers.ValidationError("Phone number not found")
        
        # Only email step is supported now
        if step == 'email' and not user.email:
            raise serializers.ValidationError("Email not set for this user")
        
        attrs['user'] = user
        return attrs


# Password Reset Serializers

class PasswordResetRequestSerializer(serializers.Serializer):
    """Step 1: Request password reset with email"""
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("لا يوجد مستخدم بهذا البريد الإلكتروني")
        
        if not user.is_active:
            raise serializers.ValidationError("هذا الحساب غير مفعل")
        
        return value
    
    def validate(self, attrs):
        email = attrs.get('email')
        user = User.objects.get(email=email)
        attrs['user'] = user
        return attrs


class PasswordResetVerifyOTPSerializer(serializers.Serializer):
    """Step 2: Verify OTP for password reset"""
    email = serializers.EmailField(required=True)
    otp_code = serializers.CharField(max_length=6, required=True)
    
    def validate(self, attrs):
        email = attrs.get('email')
        otp_code = attrs.get('otp_code')
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("لا يوجد مستخدم بهذا البريد الإلكتروني")
        
        if not user.is_active:
            raise serializers.ValidationError("هذا الحساب غير مفعل")
        
        # Verify OTP
        if not user.verify_otp(otp_code):
            raise serializers.ValidationError("رمز OTP غير صحيح أو منتهي الصلاحية")
        
        attrs['user'] = user
        return attrs


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Step 3: Set new password after OTP verification"""
    email = serializers.EmailField(required=True)
    otp_code = serializers.CharField(max_length=6, required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        email = attrs.get('email')
        otp_code = attrs.get('otp_code')
        new_password = attrs.get('new_password')
        new_password_confirm = attrs.get('new_password_confirm')
        
        # Check if passwords match
        if new_password != new_password_confirm:
            raise serializers.ValidationError("كلمات المرور غير متطابقة")
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("لا يوجد مستخدم بهذا البريد الإلكتروني")
        
        if not user.is_active:
            raise serializers.ValidationError("هذا الحساب غير مفعل")
        
        # Verify OTP again for security
        if not user.verify_otp(otp_code):
            raise serializers.ValidationError("رمز OTP غير صحيح أو منتهي الصلاحية")
        
        attrs['user'] = user
        return attrs
    
    def validate_new_password(self, value):
        """Validate password strength"""
        if len(value) < 8:
            raise serializers.ValidationError("كلمة المرور يجب أن تكون 8 أحرف على الأقل")
        return value

