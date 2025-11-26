from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()


class Dispute(models.Model):
    """Model for order disputes"""
    
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('resolved', 'Resolved'),
    )
    
    RESOLUTION_CHOICES = (
        ('refund_buyer', 'Refund to Buyer'),
        ('release_seller', 'Release to Seller'),
    )
    
    # Primary fields
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relationships
    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='dispute',
        verbose_name="Order"
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_disputes',
        verbose_name="Created By"
    )
    
    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_disputes',
        verbose_name="Resolved By"
    )
    
    # Dispute details
    dispute_reason = models.CharField(
        max_length=200,
        verbose_name="Dispute Reason"
    )
    
    description = models.TextField(
        verbose_name="Description"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open',
        verbose_name="Status"
    )
    
    resolution = models.CharField(
        max_length=20,
        choices=RESOLUTION_CHOICES,
        null=True,
        blank=True,
        verbose_name="Resolution"
    )
    
    resolution_notes = models.TextField(
        blank=True,
        verbose_name="Resolution Notes"
    )
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name="Resolved At")
    
    class Meta:
        verbose_name = "Dispute"
        verbose_name_plural = "Disputes"
        ordering = ['-created_at']
        
    def __str__(self):
        return f"Dispute {str(self.id)[:8]} - Order {str(self.order.id)[:8]}"
    
    def resolve_dispute(self, resolution, resolved_by, resolution_notes=""):
        """Resolve the dispute with the given resolution"""
        self.status = 'resolved'
        self.resolution = resolution
        self.resolved_by = resolved_by
        self.resolution_notes = resolution_notes
        self.resolved_at = timezone.now()
        
        # Update order status based on resolution
        if resolution == 'refund_buyer':
            # Marquer la commande comme remboursée
            self.order.status = 'refunded'
            self.order.save()
        elif resolution == 'release_seller':
            # Confirmer automatiquement la commande et libérer les fonds
            self.order.confirm_receipt(auto_confirmed=True)
            # Remettre le statut de la commande à "confirmed" au lieu de "disputed"
            self.order.status = 'confirmed'
            self.order.save()
        
        self.save()
        
        # TODO: Implement financial transaction logic
        # TODO: Send email notifications to both parties
        
        return True
    
    @property
    def can_be_resolved(self):
        """Check if dispute can be resolved"""
        return self.status == 'open'
    
    @property
    def buyer(self):
        """Get the buyer from the related order"""
        return self.order.buyer
    
    @property
    def seller(self):
        """Get the seller from the related order"""
        return self.order.seller
