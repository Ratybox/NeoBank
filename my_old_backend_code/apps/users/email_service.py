from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class EmailService:
    """Service for sending emails"""
    
    @staticmethod
    def send_otp_email(email, otp_code, user_name=None, purpose='registration'):
        """
        Send OTP email to user
        
        Args:
            email (str): Recipient email address
            otp_code (str): OTP code to send
            user_name (str): User's name (optional)
            purpose (str): Purpose of OTP ('registration', 'login', etc.)
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Get email settings
            email_settings = getattr(settings, 'OTP_EMAIL_SETTINGS', {})
            from_name = email_settings.get('FROM_NAME', 'Rabet Team')
            from_email = email_settings.get('FROM_EMAIL', settings.DEFAULT_FROM_EMAIL)
            subject_prefix = email_settings.get('SUBJECT_PREFIX', '[Rabet] ')
            
            # Determine subject based on purpose
            if purpose == 'registration':
                subject = f"{subject_prefix}رمز التحقق لإكمال التسجيل"
                template_name = 'emails/otp_registration'
            elif purpose == 'password_reset':
                subject = f"{subject_prefix}رمز إعادة تعيين كلمة المرور"
                template_name = 'emails/otp_password_reset'
            else:
                subject = f"{subject_prefix}رمز التحقق"
                template_name = 'emails/otp_verification'
            
            # Prepare context for email template
            context = {
                'otp_code': otp_code,
                'user_name': user_name or 'عزيزي المستخدم',
                'purpose': purpose,
                'company_name': 'Rabet',
                'support_email': from_email,
                'expiry_minutes': getattr(settings, 'RABET_SETTINGS', {}).get('OTP_EXPIRY_MINUTES', 10)
            }
            
            # Render HTML email
            try:
                html_message = render_to_string(f'{template_name}.html', context)
                plain_message = render_to_string(f'{template_name}.txt', context)
            except:
                # Fallback to simple text email if templates don't exist
                plain_message = EmailService._get_fallback_otp_message(otp_code, context)
                html_message = None
            
            # Send email
            success = send_mail(
                subject=subject,
                message=plain_message,
                from_email=f"{from_name} <{from_email}>",
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False
            )
            
            if success:
                logger.info(f"OTP email sent successfully to {email}")
                return True
            else:
                logger.error(f"Failed to send OTP email to {email}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending OTP email to {email}: {str(e)}")
            return False
    
    @staticmethod
    def _get_fallback_otp_message(otp_code, context):
        """
        Fallback text message if templates are not available
        """
        expiry_minutes = context.get('expiry_minutes', 10)
        
        message = f"""
مرحباً {context.get('user_name', 'عزيزي المستخدم')},

رمز التحقق الخاص بك في موقع Rabet هو:

{otp_code}

هذا الرمز صالح لمدة {expiry_minutes} دقائق فقط.

لا تشارك هذا الرمز مع أي شخص آخر.

إذا لم تطلب هذا الرمز، يرجى تجاهل هذا البريد الإلكتروني.

مع تحيات فريق Rabet
{context.get('support_email', 'donotreply@rabit.sa')}
        """.strip()
        
        return message
    
    @staticmethod
    def test_email_connection():
        """
        Test email connection and configuration
        
        Returns:
            dict: Status information about email connection
        """
        try:
            from django.core.mail import get_connection
            
            connection = get_connection()
            connection.open()
            connection.close()
            
            return {
                'success': True,
                'message': 'Email connection successful',
                'host': settings.EMAIL_HOST,
                'port': settings.EMAIL_PORT,
                'use_tls': settings.EMAIL_USE_TLS,
                'user': settings.EMAIL_HOST_USER
            }
            
        except Exception as e:
            logger.error(f"Email connection test failed: {str(e)}")
            return {
                'success': False,
                'message': f'Email connection failed: {str(e)}',
                'host': getattr(settings, 'EMAIL_HOST', None),
                'port': getattr(settings, 'EMAIL_PORT', None),
                'use_tls': getattr(settings, 'EMAIL_USE_TLS', None),
                'user': getattr(settings, 'EMAIL_HOST_USER', None)
            } 