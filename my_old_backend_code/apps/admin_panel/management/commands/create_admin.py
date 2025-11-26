from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


class Command(BaseCommand):
    help = 'Créer un utilisateur administrateur pour le panel admin'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Nom d\'utilisateur pour l\'admin',
            default='admin'
        )
        parser.add_argument(
            '--password',
            type=str,
            help='Mot de passe pour l\'admin',
            default='admin123'
        )
        parser.add_argument(
            '--email',
            type=str,
            help='Email pour l\'admin',
            default='admin@rabet.com'
        )

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        email = options['email']

        try:
            # Vérifier si l'admin existe déjà
            if User.objects.filter(username=username).exists():
                self.stdout.write(
                    self.style.WARNING(f'L\'utilisateur {username} existe déjà.')
                )
                return

            # Créer l'admin
            admin_user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                user_type='admin',
                is_staff=True,
                is_superuser=True,
                is_active=True,
                full_name='Administrateur Rabet'
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f'Administrateur créé avec succès!\n'
                    f'Username: {username}\n'
                    f'Password: {password}\n'
                    f'Email: {email}\n'
                    f'Vous pouvez maintenant vous connecter au panel admin.'
                )
            )

        except IntegrityError as e:
            self.stdout.write(
                self.style.ERROR(f'Erreur lors de la création de l\'admin: {str(e)}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Erreur inattendue: {str(e)}')
            ) 