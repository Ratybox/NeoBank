# apps/users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
import random
import string
from django.utils import timezone
import re
import os
from django.core.files.storage import FileSystemStorage
from django.conf import settings


def validate_phone(value):
    """Valid number for KSA"""
    if value:
        pattern = r'^\+966[5][0-9]{8}$'
        if not re.match(pattern, value):
            raise ValidationError(
                "The phone number must be in the international format for KSA: starts with +966 followed by the number"
            )


def validate_iban(value):
    if value:
        iban = value.replace(' ', '').upper()
        pattern = r'^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$'
        if not re.match(pattern, iban):
            raise ValidationError("Format IBAN invalide")


def validate_identity_number(value):
    """Validate Saudi identity number (10 digits)"""
    if value:
        pattern = r'^[0-9]{10}$'
        if not re.match(pattern, value):
            raise ValidationError("Identity number must be exactly 10 digits")


def generate_otp():
    """Génère un code OTP à 6 chiffres"""
    return ''.join(random.choices(string.digits, k=6))


class UserManager(BaseUserManager):
    def create_user(self, username=None, email=None, phone=None, password=None, **extra_fields):
        if not email and not phone:
            raise ValueError('At least one email or phone must be provided')
            
        if email:
            email = self.normalize_email(email)
        
        if phone:
            validate_phone(phone)
        
        # For sellers, username is required and should be provided
        # For others, generate username if not provided
        if not username:
            if extra_fields.get('user_type') == 'seller':
                raise ValueError('Username is required for sellers')
                
            if email:
                username = email.split('@')[0]
            elif phone:
                username = phone.replace('+', '').replace(' ', '')
            
            base_username = username
            counter = 1
            while self.model.objects.filter(username=username).exists():
                username = f"{base_username}_{counter}"
                counter += 1
        
        user = self.model(
            username=username,
            email=email,
            phone=phone,
            **extra_fields
        )
        
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('user_type', 'admin')
        
        if not password:
            raise ValueError('Admin must have a password')
        
        return self.create_user(username, password=password, **extra_fields)
    
    def create_seller(self, username, email=None, phone=None, password=None, **extra_fields):
        """Create a seller with required username and optional password"""
        if not username:
            raise ValueError('Username is required for sellers')
            
        extra_fields.setdefault('user_type', 'seller')
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('kyc_status', 'pending')
        
        return self.create_user(
            username=username,
            email=email,
            phone=phone,
            password=password,
            **extra_fields
        )

    def create_buyer(self, email=None, phone=None, password=None, **extra_fields):
        """Create a buyer with optional password"""
        extra_fields.setdefault('user_type', 'buyer')
        extra_fields.setdefault('is_active', True)
        
        return self.create_user(
            email=email,
            phone=phone,
            password=password,
            **extra_fields
        )


class User(AbstractUser):
    USER_TYPES = (
        ('admin', 'مدير'),
        ('seller', 'بائع'),
        ('buyer', 'مشتري'),
    )
    
    KYC_STATUS_CHOICES = (
        ('pending', 'في الانتظار'),
        ('under_review', 'قيد المراجعة'),
        ('approved', 'موافق عليه'),
        ('rejected', 'مرفوض'),
    )
    
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='buyer')
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        validators=[validate_phone],
        help_text="KSA format: +966XXXXXXXXX"
    )
    email = models.EmailField(blank=True, null=True)
    
    # Profile image (for both sellers and buyers)
    profile_image = models.ImageField(
        upload_to='profile_images/',
        null=True,
        blank=True,
        verbose_name="Profile Image"
    )
    
    # Identity number (for sellers during registration)
    identity_number = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        validators=[validate_identity_number],
        verbose_name="Identity Number"
    )
    
    kyc_status = models.CharField(
        max_length=20, 
        choices=KYC_STATUS_CHOICES, 
        default='pending',
        verbose_name="Statut KYC"
    )
    
    # Documents KYC (seulement pour les sellers)
    national_id = models.ImageField(
        upload_to='kyc/national_ids/',
        null=True,
        blank=True,
        verbose_name="ID Number"
    )
    
    iban_document = models.ImageField(
        upload_to='kyc/iban_docs/',
        null=True, 
        blank=True,
        verbose_name="Document IBAN"
    )
    
    business_license = models.ImageField(
        upload_to='kyc/business_licenses/',
        null=True,
        blank=True,
        verbose_name="Commerce Register / Freelance License (optional)"
    )
    
    # Informations IBAN (seulement pour les sellers)
    iban = models.CharField(
        max_length=34,
        blank=True,
        null=True,
        validators=[validate_iban],
        verbose_name="IBAN"
    )
    
    account_holder_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Nom du titulaire du compte"
    )
    
    # Personal/business informations
    full_name = models.CharField(max_length=100, blank=True, null=True)
    business_name = models.CharField(max_length=100, blank=True, null=True)
    
    # OTP verification fields
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_expiry = models.DateTimeField(null=True, blank=True)
    is_phone_verified = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    
    # Important dates
    kyc_submitted_at = models.DateTimeField(null=True, blank=True)
    kyc_approved_at = models.DateTimeField(null=True, blank=True)
    kyc_rejected_at = models.DateTimeField(null=True, blank=True)
    kyc_rejection_reason = models.TextField(blank=True, null=True)
    
    # Seller statistics
    total_revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_orders = models.IntegerField(default=0)

    objects = UserManager()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def clean(self):
        super().clean()
        
        # Validation pour les sellers et buyers
        if self.user_type in ['seller', 'buyer']:
            if not self.email and not self.phone:
                raise ValidationError(f"{self.get_user_type_display()} must have at least one email or phone")
        
        # Validation IBAN (seulement pour sellers)
        if self.iban and self.user_type == 'seller':
            validate_iban(self.iban)

    def save(self, *args, **kwargs):
        # KYC logic seulement pour les sellers
        if self.user_type == 'seller' and self.national_id and self.iban_document:
            if not self.kyc_submitted_at and self.kyc_status == 'pending':
                self.kyc_submitted_at = timezone.now()
                self.kyc_status = 'under_review'
        
        super().save(*args, **kwargs)

    def __str__(self):
        if self.full_name:
            return f"{self.full_name} ({self.get_user_type_display()})"
        return f"{self.username} ({self.get_user_type_display()})"

    def generate_otp(self):
        self.otp_code = generate_otp()
        self.otp_expiry = timezone.now() + timezone.timedelta(minutes=10)  # Expire in 10min
        self.save(update_fields=['otp_code', 'otp_expiry'])
        return self.otp_code

    def verify_otp(self, otp_code):
        """Vérifie le code OTP"""
        if not self.otp_code or self.otp_code != otp_code:
            return False
        
        if self.otp_expiry and timezone.now() > self.otp_expiry:
            return False
        
        return True

    def clear_otp(self):
        """Efface le code OTP après utilisation"""
        self.otp_code = None
        self.otp_expiry = None
        self.save(update_fields=['otp_code', 'otp_expiry'])

    def is_kyc_complete(self):
        """KYC seulement requis pour les sellers"""
        return (
            self.user_type == 'seller' and
            self.kyc_status == 'approved' and
            self.iban
        )

    def can_create_payment_links(self):
        """Seulement les sellers avec KYC complet peuvent créer des liens de paiement"""
        return self.user_type == 'seller' and self.is_kyc_complete()

    def is_buyer(self):
        """Vérifie si l'utilisateur est un buyer"""
        return self.user_type == 'buyer'

    def is_seller(self):
        """Vérifie si l'utilisateur est un seller"""
        return self.user_type == 'seller'
