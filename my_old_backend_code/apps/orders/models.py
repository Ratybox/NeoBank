from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
import uuid

User = get_user_model()


class Order(models.Model):
    """Model for orders created after successful payment"""
    
    STATUS_CHOICES = (
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('disputed', 'Disputed'),
        ('confirmed', 'Confirmed'),
        ('refunded', 'Refunded'),
    )
    
    PAYMENT_METHOD_CHOICES = (
        ('card_bank', 'Card/Bank'),
        ('digital_wallet', 'Digital Wallet'),
        ('bank_transfer', 'Bank Transfer'),
    )
    
    PAYMENT_TYPE_CHOICES = (
        ('normal', 'Normal'),
        ('installement', 'Installment'),
    )
    
    # Primary fields
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relationships
    buyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders',
        limit_choices_to={'user_type': 'buyer'},
        verbose_name="Buyer"
    )
    
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sales',
        limit_choices_to={'user_type': 'seller'},
        verbose_name="Seller"
    )
    
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name="Product"
    )
    
    # Payment link that generated this order (optional)
    payment_link = models.ForeignKey(
        'products.ProductLink',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name="Payment Link"
    )
    
    # Order details
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='paid',
        verbose_name="Order Status"
    )
    
    # Payment information
    price_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Price Paid"
    )
    
    method_of_payment = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='card_bank',
        verbose_name="Payment Method"
    )
    
    type_of_payment = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE_CHOICES,
        default='normal',
        verbose_name="Payment Type"
    )
    
    # Delivery information
    delivery_company = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Delivery Company"
    )
    
    ref_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Reference Number"
    )
    
    other_info = models.TextField(
        blank=True,
        verbose_name="Other Delivery Information"
    )
    
    # Dates
    date_created = models.DateTimeField(auto_now_add=True, verbose_name="Order Date")
    date_shipped = models.DateTimeField(null=True, blank=True, verbose_name="Shipped Date")
    date_delivered = models.DateTimeField(null=True, blank=True, verbose_name="Delivered Date")
    date_confirmed = models.DateTimeField(null=True, blank=True, verbose_name="Confirmed Date")
    
    # Confirmation
    is_confirmed_by_buyer = models.BooleanField(default=False, verbose_name="Confirmed by Buyer")
    auto_confirmed = models.BooleanField(default=False, verbose_name="Auto Confirmed")
    
    # Additional fields
    notes = models.TextField(blank=True, verbose_name="Order Notes")
    
    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ['-date_created']
        
    def __str__(self):
        return f"Order {str(self.id)[:8]} - {self.buyer.username} - {self.product.name}"
    
    def clean(self):
        """Validate order data"""
        super().clean()
        
        # Validate status transitions only if updating existing order
        if self.pk and Order.objects.filter(pk=self.pk).exists():
            try:
                old_order = Order.objects.get(pk=self.pk)
                valid_transitions = {
                    'paid': ['shipped'],
                    'shipped': ['delivered'],
                    'delivered': []  # No further transitions
                }
                
                if (old_order.status != self.status and 
                    self.status not in valid_transitions.get(old_order.status, [])):
                    raise ValidationError(
                        f"Invalid status transition from {old_order.status} to {self.status}"
                    )
            except Order.DoesNotExist:
                # This is a new order creation, skip status transition validation
                pass
        
        # Ensure buyer and seller are different users
        if self.buyer and self.seller and self.buyer == self.seller:
            raise ValidationError("Buyer and seller cannot be the same user")
        
        # Ensure product belongs to seller
        if self.product and self.seller and self.product.seller != self.seller:
            raise ValidationError("Product must belong to the seller")
    
    def save(self, *args, **kwargs):
        # Set timestamps for status changes only if updating existing order
        if self.pk and Order.objects.filter(pk=self.pk).exists():
            try:
                old_order = Order.objects.get(pk=self.pk)
                if old_order.status != self.status:
                    if self.status == 'shipped' and not self.date_shipped:
                        self.date_shipped = timezone.now()
                    elif self.status == 'delivered' and not self.date_delivered:
                        self.date_delivered = timezone.now()
            except Order.DoesNotExist:
                # This is a new order creation, skip timestamp logic
                pass
        
        # Set seller from product if not set
        if not self.seller_id and self.product_id:
            self.seller = self.product.seller
        
        super().save(*args, **kwargs)
    
    @property
    def can_be_shipped(self):
        """Check if order can be shipped"""
        return self.status == 'paid'
    
    @property
    def can_be_delivered(self):
        """Check if order can be marked as delivered"""
        return self.status == 'shipped'
    
    @property
    def can_be_confirmed(self):
        """Check if order can be confirmed by buyer"""
        return self.status == 'delivered' and not self.is_confirmed_by_buyer
    
    def ship_order(self, delivery_company=None, ref_number=None, other_info=None):
        """Ship the order with delivery details"""
        if not self.can_be_shipped:
            raise ValidationError("Order cannot be shipped in current status")
        
        self.status = 'shipped'
        self.date_shipped = timezone.now()
        
        if delivery_company:
            self.delivery_company = delivery_company
        if ref_number:
            self.ref_number = ref_number
        if other_info:
            self.other_info = other_info
        
        self.save()
    
    def mark_delivered(self):
        """Mark order as delivered"""
        if not self.can_be_delivered:
            raise ValidationError("Order cannot be marked as delivered in current status")
        
        self.status = 'delivered'
        self.date_delivered = timezone.now()
        self.save()
    
    def confirm_receipt(self, auto_confirmed=False):
        """Confirm receipt by buyer"""
        # Si c'est une confirmation automatique (depuis une dispute), on bypass la validation
        if not auto_confirmed and not self.can_be_confirmed:
            raise ValidationError("Order cannot be confirmed in current status")
        
        self.is_confirmed_by_buyer = True
        self.date_confirmed = timezone.now()
        self.auto_confirmed = auto_confirmed
        self.status = 'confirmed'
        
        # Enregistrer la conversion dans le ProductLink si la commande vient d'un lien
        if self.payment_link:
            self.payment_link.record_conversion(self.price_paid)
        
        self.save()
        
        # Here you would implement escrow release logic
        # TODO: Implement escrow release to seller
        
        return True
    
    def create_dispute(self, dispute_reason, description, created_by):
        """Create a dispute for this order"""
        # Check if order can be disputed
        if self.status not in ['paid', 'shipped', 'delivered']:
            raise ValidationError("Order cannot be disputed in current status")
        
        # Check if dispute already exists
        if hasattr(self, 'dispute'):
            raise ValidationError("Order already has an active dispute")
        
        # Check if user is the buyer
        if created_by != self.buyer:
            raise ValidationError("Only the buyer can create a dispute")
        
        # Create the dispute
        from apps.disputes.models import Dispute
        dispute = Dispute.objects.create(
            order=self,
            created_by=created_by,
            dispute_reason=dispute_reason,
            description=description
        )
        
        # Update order status
        self.status = 'disputed'
        self.save()
        
        return dispute
    
    @property
    def can_be_disputed(self):
        """Check if order can be disputed"""
        return (self.status in ['paid', 'shipped', 'delivered'] and 
                not hasattr(self, 'dispute'))
