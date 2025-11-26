from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
import random
import string
from datetime import timedelta
import os
from django.conf import settings

User = get_user_model()


def generate_unique_link():
    """Génère un code unique de type 'aaa-aaa-aaa' (9 caractères avec tirets)"""
    while True:
        # Génère 3 groupes de 3 caractères alphanumériques
        part1 = ''.join(random.choices(string.ascii_lowercase + string.digits, k=3))
        part2 = ''.join(random.choices(string.ascii_lowercase + string.digits, k=3))
        part3 = ''.join(random.choices(string.ascii_lowercase + string.digits, k=3))
        
        link_code = f"{part1}-{part2}-{part3}"
        
        # Vérifier l'unicité
        if not ProductLink.objects.filter(link_code=link_code).exists():
            return link_code


def get_default_expiry_date():
    """Retourne la date d'expiration par défaut (30 jours à partir de maintenant)"""
    return timezone.now() + timedelta(days=30)


def product_image_upload_path(instance, filename):
    """Chemin d'upload pour les images de produits"""
    return f'products/{instance.product.seller.id}/{instance.product.id}/{filename}'


class Product(models.Model):
    """Modèle pour les produits créés par les vendeurs"""
    
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='products',
        verbose_name="Vendeur"
    )
    
    name = models.CharField(
        max_length=200,
        verbose_name="Nom du produit"
    )
    
    description = models.TextField(
        verbose_name="Description"
    )
    
    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Prix de base"
    )
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_archived = models.BooleanField(
        default=False,
        verbose_name="Archivé",
        help_text="Les produits archivés ne sont plus visibles publiquement mais préservent les commandes"
    )
    archived_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date d'archivage"
    )
    
    # Statistiques
    total_views = models.IntegerField(default=0)
    total_sales = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.seller.username}"
    
    def get_main_image(self):
        """Retourne l'image principale du produit"""
        return self.images.filter(is_main=True).first()
    
    def get_active_links_count(self):
        """Retourne le nombre de liens actifs pour ce produit"""
        return self.links.filter(is_active=True, expiry_date__gt=timezone.now()).count()
    
    def archive(self):
        """Archive le produit au lieu de le supprimer"""
        self.is_archived = True
        self.is_active = False
        self.archived_at = timezone.now()
        self.save(update_fields=['is_archived', 'is_active', 'archived_at'])
        
        # Désactiver tous les liens du produit
        self.links.filter(is_active=True).update(
            is_active=False,
            deactivated_at=timezone.now()
        )
    
    def unarchive(self):
        """Désarchive le produit"""
        self.is_archived = False
        self.is_active = True
        self.archived_at = None
        self.save(update_fields=['is_archived', 'is_active', 'archived_at'])
    
    def recalculate_stats(self):
        """Recalcule les statistiques basées uniquement sur les commandes confirmées"""
        confirmed_orders = self.orders.filter(status='confirmed')
        self.total_sales = confirmed_orders.count()
        self.total_revenue = confirmed_orders.aggregate(
            total=models.Sum('price_paid')
        )['total'] or Decimal('0.00')
        self.save(update_fields=['total_sales', 'total_revenue'])


class ProductImage(models.Model):
    """Images des produits"""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="Produit"
    )
    
    image = models.ImageField(
        upload_to=product_image_upload_path,
        verbose_name="Image"
    )
    
    is_main = models.BooleanField(
        default=False,
        verbose_name="Image principale"
    )
    
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Texte alternatif"
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Ordre d'affichage"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Image de produit"
        verbose_name_plural = "Images de produits"
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return f"Image de {self.product.name}"
    
    def save(self, *args, **kwargs):
        # Si c'est la première image ou marquée comme principale
        if self.is_main or not self.product.images.exists():
            # Désactiver les autres images principales
            self.product.images.update(is_main=False)
            self.is_main = True
        super().save(*args, **kwargs)


class ProductLink(models.Model):
    """Liens de paiement pour les produits"""
    
    FEE_CHOICES = (
        ('seller', 'Vendeur paie'),
        ('buyer', 'Acheteur paie'),
        ('split', 'Partagé'),
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='links',
        verbose_name="Produit"
    )
    
    link_code = models.CharField(
        max_length=11,  # Format: aaa-aaa-aaa
        unique=True,
        default=generate_unique_link,
        verbose_name="Code du lien"
    )
    
    # Paramètres du lien
    custom_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix personnalisé",
        help_text="Si vide, utilise le prix de base du produit"
    )
    
    fee_bearer = models.CharField(
        max_length=10,
        choices=FEE_CHOICES,
        default='seller',
        verbose_name="Qui paie les frais"
    )
    
    # Calculs des frais (en pourcentage)
    platform_fee_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('2.50'),  # 2.5% par défaut
        verbose_name="Taux de commission plateforme"
    )
    
    vat_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('15.00'),  # 15% TVA KSA
        verbose_name="Taux TVA"
    )
    
    gateway_fee_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('2.90'),  # 2.9% frais passerelle
        verbose_name="Taux frais passerelle"
    )
    
    gateway_fixed_fee = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('1.00'),  # 1 SAR fixe
        verbose_name="Frais fixe passerelle"
    )
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateTimeField(
        default=get_default_expiry_date,
        verbose_name="Date d'expiration"
    )
    
    # État du lien
    is_active = models.BooleanField(default=True)
    deactivated_at = models.DateTimeField(null=True, blank=True)
    
    # Statistiques
    view_count = models.IntegerField(default=0)
    click_count = models.IntegerField(default=0)
    conversion_count = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    class Meta:
        verbose_name = "Lien de produit"
        verbose_name_plural = "Liens de produits"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Lien {self.link_code} - {self.product.name}"
    
    @property
    def final_price(self):
        """Prix final à utiliser (personnalisé ou prix de base)"""
        return self.custom_price if self.custom_price else self.product.base_price
    
    @property
    def is_expired(self):
        """Vérifie si le lien a expiré"""
        return timezone.now() > self.expiry_date
    
    @property
    def is_available(self):
        """Vérifie si le lien est disponible pour achat"""
        return self.is_active and not self.is_expired
    
    def calculate_fees(self):
        """Calcule tous les frais et montants"""
        base_amount = self.final_price
        
        # Calcul des frais
        platform_fee = base_amount * (self.platform_fee_rate / 100)
        gateway_fee = (base_amount * (self.gateway_fee_rate / 100)) + self.gateway_fixed_fee
        
        # TVA sur les frais de la plateforme
        platform_fee_vat = platform_fee * (self.vat_rate / 100)
        
        total_fees = platform_fee + platform_fee_vat + gateway_fee
        
        # Calcul selon qui paie les frais
        if self.fee_bearer == 'seller':
            seller_receives = base_amount - total_fees
            buyer_pays = base_amount
        elif self.fee_bearer == 'buyer':
            seller_receives = base_amount
            buyer_pays = base_amount + total_fees
        else:  # split
            half_fees = total_fees / 2
            seller_receives = base_amount - half_fees
            buyer_pays = base_amount + half_fees
        
        return {
            'base_amount': base_amount,
            'platform_fee': platform_fee,
            'platform_fee_vat': platform_fee_vat,
            'gateway_fee': gateway_fee,
            'total_fees': total_fees,
            'seller_receives': max(seller_receives, 0),  # Ne peut pas être négatif
            'buyer_pays': buyer_pays,
            'fee_bearer': self.fee_bearer
        }
    
    def get_absolute_url(self):
        """Retourne l'URL complète du lien de produit"""
        from django.urls import reverse
        return reverse('product_link_detail', kwargs={'link_code': self.link_code})
    
    def increment_view(self):
        """Incrémente le compteur de vues"""
        self.view_count += 1
        self.product.total_views += 1
        self.save(update_fields=['view_count'])
        self.product.save(update_fields=['total_views'])
    
    def increment_click(self):
        """Incrémente le compteur de clics"""
        self.click_count += 1
        self.save(update_fields=['click_count'])
    
    def record_conversion(self, amount):
        """Enregistre une conversion (vente) - seulement pour les commandes confirmées"""
        # Vérifier si cette conversion a déjà été enregistrée
        # en comptant les commandes confirmées liées à ce lien
        confirmed_orders_count = self.orders.filter(status='confirmed').count()
        
        # Si le nombre de conversions est déjà égal au nombre de commandes confirmées,
        # cette conversion a déjà été enregistrée
        if self.conversion_count >= confirmed_orders_count:
            return  # Ne pas enregistrer à nouveau
        
        self.conversion_count += 1
        self.total_revenue += amount
        
        # Mettre à jour les statistiques du produit seulement si nécessaire
        product_confirmed_orders_count = self.product.orders.filter(status='confirmed').count()
        if self.product.total_sales < product_confirmed_orders_count:
            self.product.total_sales = product_confirmed_orders_count
            self.product.total_revenue = self.product.orders.filter(
                status='confirmed'
            ).aggregate(
                total=models.Sum('price_paid')
            )['total'] or Decimal('0.00')
            self.product.save(update_fields=['total_sales', 'total_revenue'])
        
        self.save(update_fields=['conversion_count', 'total_revenue'])
    
    def deactivate(self):
        """Désactive le lien"""
        self.is_active = False
        self.deactivated_at = timezone.now()
        self.save(update_fields=['is_active', 'deactivated_at'])
    
    def recalculate_stats(self):
        """Recalcule les statistiques basées uniquement sur les commandes confirmées"""
        confirmed_orders = self.orders.filter(status='confirmed')
        self.conversion_count = confirmed_orders.count()
        self.total_revenue = confirmed_orders.aggregate(
            total=models.Sum('price_paid')
        )['total'] or Decimal('0.00')
        
        # Recalculer les vues basées sur les analytics
        self.view_count = self.analytics.filter(event_type='view').count()
        
        # Recalculer les clics basés sur les analytics
        self.click_count = self.analytics.filter(event_type='click').count()
        
        self.save(update_fields=['conversion_count', 'total_revenue', 'view_count', 'click_count'])
    
    def get_real_view_count(self):
        """Retourne le nombre réel de vues basé sur les analytics"""
        return self.analytics.filter(event_type='view').count()
    
    def get_real_click_count(self):
        """Retourne le nombre réel de clics basé sur les analytics"""
        return self.analytics.filter(event_type='click').count()
    
    def get_real_conversion_count(self):
        """Retourne le nombre réel de conversions basé sur les commandes confirmées"""
        return self.orders.filter(status='confirmed').count()
    
    def get_real_total_revenue(self):
        """Retourne le revenu réel basé sur les commandes confirmées"""
        return self.orders.filter(status='confirmed').aggregate(
            total=models.Sum('price_paid')
        )['total'] or Decimal('0.00')
    
    def get_conversion_rate(self):
        """Calcule le taux de conversion réel"""
        real_views = self.get_real_view_count()
        real_conversions = self.get_real_conversion_count()
        return (real_conversions / real_views * 100) if real_views > 0 else 0
    
    def get_click_through_rate(self):
        """Calcule le taux de clic réel"""
        real_views = self.get_real_view_count()
        real_clicks = self.get_real_click_count()
        return (real_clicks / real_views * 100) if real_views > 0 else 0
    
    def get_avg_revenue_per_sale(self):
        """Calcule le revenu moyen par vente"""
        real_conversions = self.get_real_conversion_count()
        real_revenue = self.get_real_total_revenue()
        return (real_revenue / real_conversions) if real_conversions > 0 else Decimal('0.00')
    
    def get_public_url(self):
        """Retourne l'URL publique du lien"""
        from django.conf import settings
        domain = getattr(settings, 'DOMAIN_NAME', 'localhost:8000')
        protocol = 'https' if getattr(settings, 'USE_TLS', False) else 'http'
        return f"{protocol}://{domain}/p/{self.link_code}/"
    
    def save(self, *args, **kwargs):
        # Générer un nouveau code si nécessaire
        if not self.link_code:
            self.link_code = generate_unique_link()
        super().save(*args, **kwargs)


class ProductLinkAnalytics(models.Model):
    """Analytics détaillées pour les liens de produits"""
    
    link = models.ForeignKey(
        ProductLink,
        on_delete=models.CASCADE,
        related_name='analytics',
        verbose_name="Lien"
    )
    
    event_type = models.CharField(
        max_length=20,
        choices=(
            ('view', 'Vue'),
            ('click', 'Clic'),
            ('purchase', 'Achat'),
        ),
        verbose_name="Type d'événement"
    )
    
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    referrer = models.URLField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Analytics de lien"
        verbose_name_plural = "Analytics de liens"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.event_type} - {self.link.link_code} - {self.created_at}"
