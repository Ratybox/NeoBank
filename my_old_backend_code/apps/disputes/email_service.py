from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
from apps.admin_panel.models import AdminSettings


class DisputeEmailService:
    """Service pour gérer les notifications email des disputes"""
    
    @staticmethod
    def get_from_email():
        """Récupère l'email expéditeur depuis les settings"""
        return getattr(settings, 'DEFAULT_FROM_EMAIL', 'donotreply@rabit.sa')
    
    @staticmethod
    def get_from_name():
        """Récupère le nom expéditeur depuis les settings"""
        otp_settings = getattr(settings, 'OTP_EMAIL_SETTINGS', {})
        return otp_settings.get('FROM_NAME', 'Rabet Team')
    
    @staticmethod
    def get_admin_email():
        """Récupère l'email admin depuis AdminSettings"""
        admin_settings = AdminSettings.get_settings()
        return admin_settings.admin_email
    
    @classmethod
    def send_dispute_created_notification(cls, dispute):
        """
        Envoie une notification à l'admin quand un nouveau dispute est créé
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Préparer le contexte pour les templates
            context = {
                'dispute': dispute,
                'order': dispute.order,
                'buyer': dispute.order.buyer,
                'seller': dispute.order.seller,
                'product': dispute.order.product,
                'site_name': 'Rabet',
                'admin_url': f'/admin-panel/disputes/{dispute.id}/'
            }
            
            # Rendre les templates HTML et texte
            html_message = render_to_string('emails/dispute_created_admin.html', context)
            text_message = render_to_string('emails/dispute_created_admin.txt', context)
            
            # Envoyer l'email
            result = send_mail(
                subject=f'🚨 [رابت] نزاع جديد - طلب {dispute.order.id}',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[cls.get_admin_email()],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email admin dispute: {e}")
            return False
    
    @classmethod
    def send_dispute_resolved_notification(cls, dispute, recipient_type='both'):
        """
        Envoie une notification quand un dispute est résolu
        recipient_type: 'buyer', 'seller', 'both'
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Préparer le contexte de base
            base_context = {
                'dispute': dispute,
                'order': dispute.order,
                'buyer': dispute.order.buyer,
                'seller': dispute.order.seller,
                'product': dispute.order.product,
                'site_name': 'Rabet',
                'resolution': dispute.resolution,
                'resolution_notes': dispute.resolution_notes,
            }
            
            emails_sent = 0
            
            # Envoyer au buyer
            if recipient_type in ['buyer', 'both']:
                buyer_context = {
                    **base_context,
                    'recipient_name': dispute.order.buyer.full_name or dispute.order.buyer.username,
                    'recipient_type': 'buyer',
                    'is_winner': dispute.resolution == 'refund_buyer'
                }
                
                html_message = render_to_string('emails/dispute_resolved.html', buyer_context)
                text_message = render_to_string('emails/dispute_resolved.txt', buyer_context)
                
                result = send_mail(
                    subject=f'⚖️ [رابت] تم حل النزاع - طلب {dispute.order.id}',
                    message=text_message,
                    from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                    recipient_list=[dispute.order.buyer.email],
                    html_message=html_message,
                    fail_silently=False
                )
                emails_sent += result
            
            # Envoyer au seller
            if recipient_type in ['seller', 'both']:
                seller_context = {
                    **base_context,
                    'recipient_name': (dispute.order.seller.business_name or 
                                     dispute.order.seller.full_name or 
                                     dispute.order.seller.username),
                    'recipient_type': 'seller',
                    'is_winner': dispute.resolution == 'release_seller'
                }
                
                html_message = render_to_string('emails/dispute_resolved.html', seller_context)
                text_message = render_to_string('emails/dispute_resolved.txt', seller_context)
                
                result = send_mail(
                    subject=f'⚖️ [رابت] تم حل النزاع - طلب {dispute.order.id}',
                    message=text_message,
                    from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                    recipient_list=[dispute.order.seller.email],
                    html_message=html_message,
                    fail_silently=False
                )
                emails_sent += result
            
            return emails_sent > 0
            
        except Exception as e:
            print(f"Erreur envoi email résolution dispute: {e}")
            return False
    
    @classmethod
    def send_test_email(cls, recipient_email):
        """Envoie un email de test pour vérifier la configuration"""
        try:
            context = {
                'site_name': 'Rabet',
                'recipient_email': recipient_email
            }
            
            html_message = render_to_string('emails/test_email.html', context)
            text_message = render_to_string('emails/test_email.txt', context)
            
            result = send_mail(
                subject='✅ [رابت] اختبار إعدادات البريد الإلكتروني',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email test: {e}")
            return False
    
    @classmethod
    def send_order_created_notification(cls, order):
        """
        Envoie une notification au vendeur quand une nouvelle commande est créée
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Préparer le contexte pour les templates
            context = {
                'order': order,
                'product': order.product,
                'buyer': order.buyer,
                'seller': order.seller,
                'seller_name': (order.seller.business_name or 
                               order.seller.full_name or 
                               order.seller.username),
                'site_name': 'Rabet'
            }
            
            # Rendre les templates HTML et texte
            html_message = render_to_string('emails/order_created_seller.html', context)
            text_message = render_to_string('emails/order_created_seller.txt', context)
            
            # Envoyer l'email
            result = send_mail(
                subject=f'🎉 [رابت] طلب جديد على منتجك - {order.product.name}',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[order.seller.email],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email nouvelle commande vendeur: {e}")
            return False
    
    @classmethod
    def send_dispute_created_seller_notification(cls, dispute):
        """
        Envoie une notification au vendeur quand un dispute est créé contre lui
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Préparer le contexte pour les templates
            context = {
                'dispute': dispute,
                'order': dispute.order,
                'buyer': dispute.order.buyer,
                'seller': dispute.order.seller,
                'product': dispute.order.product,
                'seller_name': (dispute.order.seller.business_name or 
                               dispute.order.seller.full_name or 
                               dispute.order.seller.username),
                'site_name': 'Rabet'
            }
            
            # Rendre les templates HTML et texte
            html_message = render_to_string('emails/dispute_created_seller.html', context)
            text_message = render_to_string('emails/dispute_created_seller.txt', context)
            
            # Envoyer l'email
            result = send_mail(
                subject=f'⚠️ [رابت] نزاع على طلب - {dispute.order.product.name}',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[dispute.order.seller.email],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email dispute vendeur: {e}")
            return False
