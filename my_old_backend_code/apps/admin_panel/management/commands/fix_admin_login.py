from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate
from django.db import IntegrityError

User = get_user_model()


class Command(BaseCommand):
    help = 'Diagnostiquer et corriger les problèmes de connexion admin'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Nom d\'utilisateur de l\'admin à vérifier',
            default='admin'
        )
        parser.add_argument(
            '--new-password',
            type=str,
            help='Nouveau mot de passe à définir',
            default=None
        )
        parser.add_argument(
            '--create-if-missing',
            action='store_true',
            help='Créer l\'admin s\'il n\'existe pas'
        )

    def handle(self, *args, **options):
        username = options['username']
        new_password = options['new_password']
        create_if_missing = options['create_if_missing']

        self.stdout.write(
            self.style.HTTP_INFO('🔍 Diagnostic de la connexion admin...\n')
        )

        # 1. Vérifier si l'utilisateur existe
        try:
            user = User.objects.get(username=username)
            self.stdout.write(
                self.style.SUCCESS(f'✅ Utilisateur trouvé: {username}')
            )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'❌ Utilisateur {username} non trouvé')
            )
            
            if create_if_missing:
                self.stdout.write('🔧 Création de l\'admin...')
                self._create_admin(username, new_password or 'admin123')
                return
            else:
                self.stdout.write(
                    self.style.WARNING(
                        'Utilisez --create-if-missing pour créer l\'admin automatiquement'
                    )
                )
                return

        # 2. Vérifier les propriétés de l'utilisateur
        self._check_user_properties(user)

        # 3. Tester l'authentification
        if new_password:
            self._reset_password(user, new_password)
        
        self._test_authentication(user, new_password or 'admin123')

        # 4. Suggestions
        self._provide_suggestions(user)

    def _check_user_properties(self, user):
        """Vérifier les propriétés importantes de l'utilisateur"""
        self.stdout.write('\n📊 Propriétés de l\'utilisateur:')
        
        # User type
        if user.user_type == 'admin':
            self.stdout.write(
                self.style.SUCCESS(f'✅ Type d\'utilisateur: {user.user_type}')
            )
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Type d\'utilisateur incorrect: {user.user_type} (attendu: admin)')
            )
            user.user_type = 'admin'
            user.save()
            self.stdout.write(self.style.SUCCESS('🔧 Type corrigé en "admin"'))

        # Is active
        if user.is_active:
            self.stdout.write(
                self.style.SUCCESS(f'✅ Compte actif: {user.is_active}')
            )
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Compte inactif: {user.is_active}')
            )
            user.is_active = True
            user.save()
            self.stdout.write(self.style.SUCCESS('🔧 Compte activé'))

        # Has usable password
        if user.has_usable_password():
            self.stdout.write(
                self.style.SUCCESS('✅ Mot de passe utilisable')
            )
        else:
            self.stdout.write(
                self.style.ERROR('❌ Pas de mot de passe utilisable')
            )

        # Staff status
        if user.is_staff:
            self.stdout.write(
                self.style.SUCCESS(f'✅ Staff: {user.is_staff}')
            )
        else:
            user.is_staff = True
            user.save()
            self.stdout.write(self.style.SUCCESS('🔧 Statut staff activé'))

    def _reset_password(self, user, new_password):
        """Réinitialiser le mot de passe"""
        self.stdout.write(f'\n🔑 Réinitialisation du mot de passe...')
        user.set_password(new_password)
        user.save()
        self.stdout.write(
            self.style.SUCCESS(f'✅ Mot de passe réinitialisé')
        )

    def _test_authentication(self, user, password):
        """Tester l'authentification"""
        self.stdout.write(f'\n🔐 Test d\'authentification...')
        
        auth_user = authenticate(username=user.username, password=password)
        
        if auth_user is not None:
            self.stdout.write(
                self.style.SUCCESS('✅ Authentification réussie!')
            )
            self.stdout.write(
                self.style.HTTP_INFO(
                    f'📝 Identifiants de connexion:\n'
                    f'   Username: {user.username}\n'
                    f'   Password: {password}'
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR('❌ Échec de l\'authentification')
            )

    def _create_admin(self, username, password):
        """Créer un nouvel admin"""
        try:
            admin_user = User.objects.create_user(
                username=username,
                email=f'{username}@rabet.com',
                password=password,
                user_type='admin',
                is_staff=True,
                is_superuser=True,
                is_active=True,
                full_name='Administrateur Rabet'
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f'✅ Admin créé avec succès!\n'
                    f'   Username: {username}\n'
                    f'   Password: {password}\n'
                    f'   Email: {admin_user.email}'
                )
            )

        except IntegrityError as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur lors de la création: {str(e)}')
            )

    def _provide_suggestions(self, user):
        """Fournir des suggestions pour résoudre les problèmes"""
        self.stdout.write(f'\n💡 Suggestions:')
        
        self.stdout.write(
            '1. Vérifiez que vous utilisez les bons identifiants'
        )
        self.stdout.write(
            '2. Assurez-vous que JavaScript est activé dans votre navigateur'
        )
        self.stdout.write(
            '3. Videz le cache de votre navigateur'
        )
        self.stdout.write(
            '4. Vérifiez la console de développement pour les erreurs JavaScript'
        )
        self.stdout.write(
            '5. Essayez avec un autre navigateur'
        )
        
        self.stdout.write(
            f'\n🌐 URL de connexion:'
        )
        self.stdout.write(
            f'   http://localhost:8000/admin/login/'
        ) 