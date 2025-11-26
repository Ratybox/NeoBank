from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from django.contrib.auth import get_user_model
from ckeditor.fields import RichTextField

User = get_user_model()

class AdminSettings(models.Model):
    """Configuration globale de l'admin"""
    
    # Frais de plateforme
    platform_fee_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('2.50'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('50.00'))],
        help_text="Pourcentage de commission de la plateforme (0-50%)",
        verbose_name="Taux de commission (%)"
    )
    
    # TVA
    vat_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('15.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('50.00'))],
        help_text="Taux de TVA (0-50%)",
        verbose_name="Taux de TVA (%)"
    )
    
    # Frais de passerelle
    gateway_fee_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('2.90'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('10.00'))],
        help_text="Taux de frais de passerelle (%)",
        verbose_name="Taux passerelle (%)"
    )
    
    gateway_fixed_fee = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('1.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Frais fixes de passerelle (SAR)",
        verbose_name="Frais fixes passerelle (SAR)"
    )
    
    # Limites
    max_product_images = models.IntegerField(
        default=10,
        validators=[MinValueValidator(1), MaxValueValidator(50)],
        help_text="Nombre maximum d'images par produit",
        verbose_name="Max images par produit"
    )
    
    max_image_size_mb = models.IntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(50)],
        help_text="Taille maximale des images en MB",
        verbose_name="Taille max image (MB)"
    )
    
    # Durée par défaut des liens
    default_link_expiry_days = models.IntegerField(
        default=30,
        validators=[MinValueValidator(1), MaxValueValidator(365)],
        help_text="Durée par défaut d'expiration des liens (jours)",
        verbose_name="Expiration liens (jours)"
    )
    
    # Notifications
    email_notifications_enabled = models.BooleanField(
        default=True,
        help_text="Activer les notifications par email",
        verbose_name="Notifications email"
    )
    
    admin_email = models.EmailField(
        default="admin@rabit.sa",
        help_text="Email de l'admin pour recevoir les notifications de disputes",
        verbose_name="Email Admin"
    )
    
    sms_notifications_enabled = models.BooleanField(
        default=True,
        help_text="Activer les notifications par SMS",
        verbose_name="Notifications SMS"
    )
    
    # Maintenance
    maintenance_mode = models.BooleanField(
        default=False,
        help_text="Mode maintenance (désactive l'accès sellers)",
        verbose_name="Mode maintenance"
    )
    
    maintenance_message = models.TextField(
        blank=True,
        null=True,
        help_text="Message affiché en mode maintenance",
        verbose_name="Message maintenance"
    )
    
    # Métadonnées
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type': 'admin'},
        verbose_name="Last Updated By"
    )
    
    class Meta:
        verbose_name = "Configuration Admin"
        verbose_name_plural = "Configurations Admin"
    
    def __str__(self):
        return f"Config Admin - Commission: {self.platform_fee_rate}%"
    
    @classmethod
    def get_settings(cls):
        """Récupère ou crée les paramètres uniques"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings
    
    def save(self, *args, **kwargs):
        """Assure qu'il n'y a qu'une seule instance"""
        self.pk = 1
        super().save(*args, **kwargs)
        
    def delete(self, *args, **kwargs):
        """Empêche la suppression"""
        pass

class LandingPageSettings(models.Model):
    # English Content
    terms_conditions_en = RichTextField(
        verbose_name="Terms and Conditions (English)", 
        default="",
        blank=True,
        config_name='landing_page'
    )
    privacy_policy_en = RichTextField(
        verbose_name="Privacy Policy (English)", 
        default="",
        blank=True,
        config_name='landing_page'
    )
    faq_en = models.JSONField(verbose_name="FAQ (English)", help_text="List of questions and answers in JSON format", default=list)
    
    # Arabic Content
    terms_conditions_ar = RichTextField(
        verbose_name="Terms and Conditions (Arabic)", 
        default="",
        blank=True,
        config_name='landing_page'
    )
    privacy_policy_ar = RichTextField(
        verbose_name="Privacy Policy (Arabic)", 
        default="",
        blank=True,
        config_name='landing_page'
    )
    faq_ar = models.JSONField(verbose_name="FAQ (Arabic)", help_text="List of questions and answers in JSON format", default=list)
    
    # Social Media Links
    instagram_link = models.URLField(verbose_name="Instagram Link", blank=True, default="")
    tiktok_link = models.URLField(verbose_name="TikTok Link", blank=True, default="")
    facebook_link = models.URLField(verbose_name="Facebook Link", blank=True, default="")
    twitter_link = models.URLField(verbose_name="Twitter Link", blank=True, default="")
    youtube_link = models.URLField(verbose_name="YouTube Link", blank=True, default="")
    linkedin_link = models.URLField(verbose_name="LinkedIn Link", blank=True, default="")
    
    # Contact Information
    whatsapp_number = models.CharField(max_length=20, verbose_name="WhatsApp Number", default="")
    
    # Metadata
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Last Updated By")
    
    class Meta:
        verbose_name = "Landing Page Settings"
        verbose_name_plural = "Landing Page Settings"
    
    @classmethod
    def get_settings(cls):
        """Get or create the settings instance"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings
    
    def __str__(self):
        return "Landing Page Settings"
