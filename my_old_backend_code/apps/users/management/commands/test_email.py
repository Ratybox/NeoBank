from django.core.management.base import BaseCommand
from apps.users.email_service import EmailService


class Command(BaseCommand):
    help = 'Test email configuration and send test OTP email'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            help='Email address to send test email to',
        )
        parser.add_argument(
            '--connection-only',
            action='store_true',
            help='Only test connection without sending email',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Testing email configuration...')
        )
        
        # Test connection
        connection_status = EmailService.test_email_connection()
        
        if connection_status['success']:
            self.stdout.write(
                self.style.SUCCESS(f"✓ {connection_status['message']}")
            )
            self.stdout.write(f"  Host: {connection_status['host']}")
            self.stdout.write(f"  Port: {connection_status['port']}")
            self.stdout.write(f"  TLS: {connection_status['use_tls']}")
            self.stdout.write(f"  User: {connection_status['user']}")
        else:
            self.stdout.write(
                self.style.ERROR(f"✗ {connection_status['message']}")
            )
            return
        
        # If connection-only flag is set, stop here
        if options['connection_only']:
            return
            
        # Send test email
        test_email = options.get('email')
        if not test_email:
            self.stdout.write(
                self.style.WARNING('No email address provided. Use --email option to send test email.')
            )
            return
            
        self.stdout.write(f"\nSending test OTP email to {test_email}...")
        
        success = EmailService.send_otp_email(
            email=test_email,
            otp_code='123456',
            user_name='مستخدم تجريبي',
            purpose='test'
        )
        
        if success:
            self.stdout.write(
                self.style.SUCCESS(f'✓ Test email sent successfully to {test_email}')
            )
        else:
            self.stdout.write(
                self.style.ERROR(f'✗ Failed to send test email to {test_email}')
            ) 