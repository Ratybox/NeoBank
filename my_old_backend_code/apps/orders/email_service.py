from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
from apps.admin_panel.models import AdminSettings


class OrderEmailService:
    """Service pour gérer les notifications email des commandes"""
    
    @staticmethod
    def get_from_email():
        """Récupère l'email expéditeur depuis les settings"""
        return getattr(settings, 'DEFAULT_FROM_EMAIL', 'donotreply@rabit.sa')
    
    @staticmethod
    def get_from_name():
        """Récupère le nom expéditeur depuis les settings"""
        otp_settings = getattr(settings, 'OTP_EMAIL_SETTINGS', {})
        return otp_settings.get('FROM_NAME', 'Rabit Team')
    
    @classmethod
    def send_status_update_notification(cls, order, old_status, new_status):
        """
        Envoie une notification au buyer quand le statut de la commande change
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Vérifier si le buyer a un email
            if not order.buyer.email:
                return False
            
            # Mapper les statuts vers des émojis et textes en arabe
            status_mapping = {
                'paid': {'emoji': '💰', 'ar': 'تم الدفع', 'en': 'Paid'},
                'shipped': {'emoji': '📦', 'ar': 'تم الشحن', 'en': 'Shipped'},
                'delivered': {'emoji': '🎉', 'ar': 'تم التسليم', 'en': 'Delivered'},
                'canceled': {'emoji': '❌', 'ar': 'ملغي', 'en': 'Canceled'},
                'refunded': {'emoji': '💸', 'ar': 'مسترد', 'en': 'Refunded'}
            }
            
            old_status_info = status_mapping.get(old_status, {'emoji': '📋', 'ar': old_status, 'en': old_status})
            new_status_info = status_mapping.get(new_status, {'emoji': '📋', 'ar': new_status, 'en': new_status})
            
            # Préparer le contexte pour les templates
            context = {
                'order': order,
                'product': order.product,
                'buyer': order.buyer,
                'seller': order.seller,
                'buyer_name': order.buyer.full_name or order.buyer.username,
                'seller_name': (order.seller.business_name or 
                               order.seller.full_name or 
                               order.seller.username),
                'old_status': old_status,
                'new_status': new_status,
                'old_status_info': old_status_info,
                'new_status_info': new_status_info,
                'site_name': 'Rabit',
                'has_delivery_info': new_status == 'shipped' and order.delivery_company,
                'delivery_company': order.delivery_company,
                'ref_number': order.ref_number,
                'other_info': order.other_info,
                'is_final_status': new_status in ['delivered', 'canceled', 'refunded']
            }
            
            # Rendre les templates HTML et texte
            html_message = render_to_string('emails/order_status_update.html', context)
            text_message = render_to_string('emails/order_status_update.txt', context)
            
            # Envoyer l'email
            result = send_mail(
                subject=f'{new_status_info["emoji"]} [RABIT] تحديث حالة الطلب {order.id}',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[order.buyer.email],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email mise à jour statut: {e}")
            return False
    
    @classmethod
    def send_order_confirmation_notification(cls, order):
        """
        Envoie une notification au seller quand l'ordre est confirmé par le buyer
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Vérifier si le seller a un email
            if not order.seller.email:
                return False
            
            # Préparer le contexte pour les templates
            context = {
                'order': order,
                'product': order.product,
                'buyer': order.buyer,
                'seller': order.seller,
                'buyer_name': order.buyer.full_name or order.buyer.username,
                'seller_name': (order.seller.business_name or 
                               order.seller.full_name or 
                               order.seller.username),
                'site_name': 'Rabit',
                'confirmation_date': order.date_confirmed
            }
            
            # Rendre les templates HTML et texte
            html_message = render_to_string('emails/order_confirmed_seller.html', context)
            text_message = render_to_string('emails/order_confirmed_seller.txt', context)
            
            # Envoyer l'email
            result = send_mail(
                subject=f'✅ [RABIT] تم تأكيد استلام الطلب {order.id}',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[order.seller.email],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email confirmation ordre: {e}")
            return False
    
    @classmethod
    def send_order_created_notification(cls, order):
        """
        Envoie une notification au seller quand une nouvelle commande est créée
        """
        try:
            admin_settings = AdminSettings.get_settings()
            
            # Vérifier si les notifications email sont activées
            if not admin_settings.email_notifications_enabled:
                return False
            
            # Vérifier si le seller a un email
            if not order.seller.email:
                return False
            
            # Préparer le contexte pour les templates
            context = {
                'order': order,
                'product': order.product,
                'buyer': order.buyer,
                'seller': order.seller,
                'buyer_name': order.buyer.full_name or order.buyer.username,
                'seller_name': (order.seller.business_name or 
                               order.seller.full_name or 
                               order.seller.username),
                'site_name': 'Rabit'
            }
            
            # Rendre les templates HTML et texte
            html_message = render_to_string('emails/order_created_seller.html', context)
            text_message = render_to_string('emails/order_created_seller.txt', context)
            
            # Envoyer l'email
            result = send_mail(
                subject=f'🎉 [RABIT] طلب جديد - {order.product.name}',
                message=text_message,
                from_email=f"{cls.get_from_name()} <{cls.get_from_email()}>",
                recipient_list=[order.seller.email],
                html_message=html_message,
                fail_silently=False
            )
            
            return result > 0
            
        except Exception as e:
            print(f"Erreur envoi email nouveau ordre: {e}")
            return False 