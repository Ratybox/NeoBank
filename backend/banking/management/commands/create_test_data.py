from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import random
from banking.models import User, CompteBancaire, CarteBancaire, Transaction, NotificationFraude, Decision


class Command(BaseCommand):
    help = 'Crée des données de test complètes (admin, banquier, 2 clients avec comptes, cartes, transactions, etc.)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Création des données de test...'))

        # Supprimer les données existantes (optionnel)
        # User.objects.filter(user_type__in=['admin', 'banquier', 'client']).delete()

        # 1. Créer l'admin
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@neobank.com',
                'first_name': 'Jean',
                'last_name': 'Dupont',
                'phone': '+33 1 23 45 67 89',
                'user_type': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Admin cree: {admin.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'[INFO] Admin existe deja: {admin.username}'))

        # 2. Créer le banquier
        banquier, created = User.objects.get_or_create(
            username='banquier',
            defaults={
                'email': 'banquier@neobank.com',
                'first_name': 'Marie',
                'last_name': 'Martin',
                'phone': '+33 1 23 45 67 90',
                'user_type': 'banquier',
                'is_staff': True,
                'is_active': True,
            }
        )
        if created:
            banquier.set_password('banquier123')
            banquier.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Banquier cree: {banquier.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'[INFO] Banquier existe deja: {banquier.username}'))

        # 3. Créer le premier client
        client1, created = User.objects.get_or_create(
            username='client1',
            defaults={
                'email': 'client1@example.com',
                'first_name': 'Sophie',
                'last_name': 'Bernard',
                'phone': '+33 6 12 34 56 78',
                'user_type': 'client',
                'is_active': True,
            }
        )
        if created:
            client1.set_password('client123')
            client1.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Client 1 cree: {client1.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'[INFO] Client 1 existe deja: {client1.username}'))

        # 4. Créer le deuxième client
        client2, created = User.objects.get_or_create(
            username='client2',
            defaults={
                'email': 'client2@example.com',
                'first_name': 'Pierre',
                'last_name': 'Dubois',
                'phone': '+33 6 98 76 54 32',
                'user_type': 'client',
                'is_active': True,
            }
        )
        if created:
            client2.set_password('client123')
            client2.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Client 2 cree: {client2.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'[INFO] Client 2 existe deja: {client2.username}'))

        # 5. Créer les comptes bancaires pour les clients
        self.stdout.write(self.style.SUCCESS('\nCréation des comptes bancaires...'))

        # Compte pour client1
        compte1, created = CompteBancaire.objects.get_or_create(
            proprietaire=client1,
            defaults={'solde': Decimal('12500.50')}
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Compte cree pour {client1.username}: {compte1.iban} - Solde: {compte1.solde} EUR'))
        else:
            compte1.solde = Decimal('12500.50')
            compte1.save()
            self.stdout.write(self.style.WARNING(f'[INFO] Compte existe deja pour {client1.username}, solde mis a jour'))

        # Compte pour client2
        compte2, created = CompteBancaire.objects.get_or_create(
            proprietaire=client2,
            defaults={'solde': Decimal('8750.25')}
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Compte cree pour {client2.username}: {compte2.iban} - Solde: {compte2.solde} EUR'))
        else:
            compte2.solde = Decimal('8750.25')
            compte2.save()
            self.stdout.write(self.style.WARNING(f'[INFO] Compte existe deja pour {client2.username}, solde mis a jour'))

        # 6. Créer les cartes bancaires
        self.stdout.write(self.style.SUCCESS('\nCréation des cartes bancaires...'))

        # Carte pour client1
        carte1, created = CarteBancaire.objects.get_or_create(
            compte=compte1,
            defaults={
                'statut': 'active',
                'limite_journaliere': Decimal('2000.00'),
                'limite_mensuelle': Decimal('10000.00'),
                'date_expiration': timezone.now() + timedelta(days=1095),  # 3 ans
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Carte creee pour {client1.username}: {carte1.numero_masque()}'))
        else:
            self.stdout.write(self.style.WARNING(f'[INFO] Carte existe deja pour {client1.username}'))

        # Carte premium pour client1
        carte1_premium, created = CarteBancaire.objects.get_or_create(
            compte=compte1,
            numero__startswith='5',  # Mastercard
            defaults={
                'statut': 'active',
                'limite_journaliere': Decimal('5000.00'),
                'limite_mensuelle': Decimal('25000.00'),
                'date_expiration': timezone.now() + timedelta(days=1095),
            }
        )
        if not created:
            # Créer une deuxième carte si elle n'existe pas
            carte1_premium = CarteBancaire.objects.create(
                compte=compte1,
                statut='active',
                limite_journaliere=Decimal('5000.00'),
                limite_mensuelle=Decimal('25000.00'),
                date_expiration=timezone.now() + timedelta(days=1095),
            )
            self.stdout.write(self.style.SUCCESS(f'[OK] Carte premium creee pour {client1.username}: {carte1_premium.numero_masque()}'))

        # Carte pour client2
        carte2, created = CarteBancaire.objects.get_or_create(
            compte=compte2,
            defaults={
                'statut': 'active',
                'limite_journaliere': Decimal('1500.00'),
                'limite_mensuelle': Decimal('7500.00'),
                'date_expiration': timezone.now() + timedelta(days=730),  # 2 ans
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Carte creee pour {client2.username}: {carte2.numero_masque()}'))
        else:
            self.stdout.write(self.style.WARNING(f'[INFO] Carte existe deja pour {client2.username}'))

        # 7. Créer des transactions
        self.stdout.write(self.style.SUCCESS('\nCréation des transactions...'))

        transactions_data = [
            # Transactions pour client1
            {'compte': compte1, 'montant': Decimal('150.00'), 'description': 'Achat Amazon', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte1, 'montant': Decimal('45.50'), 'description': 'Restaurant Le Gourmet', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte1, 'montant': Decimal('1200.00'), 'description': 'Virement salaire', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False, 'credit': True},
            {'compte': compte1, 'montant': Decimal('89.99'), 'description': 'Netflix', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte1, 'montant': Decimal('2500.00'), 'description': 'Achat suspect', 'pays': 'Nigeria', 'statut': 'en_attente', 'flag_fraude': True},
            {'compte': compte1, 'montant': Decimal('35.00'), 'description': 'Uber', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte1, 'montant': Decimal('120.00'), 'description': 'Fnac', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte1, 'montant': Decimal('500.00'), 'description': 'Virement vers client2', 'compte_dest': compte2, 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            
            # Transactions pour client2
            {'compte': compte2, 'montant': Decimal('75.00'), 'description': 'Carrefour', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte2, 'montant': Decimal('2000.00'), 'description': 'Virement salaire', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False, 'credit': True},
            {'compte': compte2, 'montant': Decimal('500.00'), 'description': 'Virement reçu de client1', 'compte_dest': compte1, 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False, 'credit': True},
            {'compte': compte2, 'montant': Decimal('29.99'), 'description': 'Spotify', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte2, 'montant': Decimal('150.00'), 'description': 'Décathlon', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
            {'compte': compte2, 'montant': Decimal('800.00'), 'description': 'Transaction suspecte', 'pays': 'Russie', 'statut': 'en_attente', 'flag_fraude': True},
            {'compte': compte2, 'montant': Decimal('45.00'), 'description': 'McDonald\'s', 'pays': 'France', 'statut': 'approuvee', 'flag_fraude': False},
        ]

        transactions_created = 0
        for tx_data in transactions_data:
            # Créer la transaction avec date aléatoire dans les 30 derniers jours
            days_ago = random.randint(0, 30)
            date_tx = timezone.now() - timedelta(days=days_ago)
            
            montant = tx_data['montant']
            if tx_data.get('credit', False):
                # Pour les crédits, le montant est positif
                montant = abs(montant)
            else:
                # Pour les débits, le montant est négatif
                montant = -abs(montant)

            transaction = Transaction.objects.create(
                compte_source=tx_data['compte'],
                compte_destination=tx_data.get('compte_dest'),
                montant=montant,
                description=tx_data['description'],
                pays=tx_data['pays'],
                statut=tx_data['statut'],
                flag_fraude=tx_data['flag_fraude'],
                date_transaction=date_tx,
            )
            transactions_created += 1

        self.stdout.write(self.style.SUCCESS(f'[OK] {transactions_created} transactions creees'))

        # 8. Créer des notifications de fraude
        self.stdout.write(self.style.SUCCESS('\nCréation des notifications de fraude...'))

        # Notifications pour les transactions suspectes
        transactions_fraude = Transaction.objects.filter(flag_fraude=True)
        notifications_created = 0
        
        for tx in transactions_fraude:
            notification, created = NotificationFraude.objects.get_or_create(
                client=tx.compte_source.proprietaire,
                transaction=tx,
                defaults={
                    'type_alerte': 'transaction_suspecte',
                    'message': f'Transaction suspecte détectée: {tx.description} d\'un montant de {abs(tx.montant)}€ depuis {tx.pays}. Veuillez vérifier.',
                    'lu': False,
                    'archivee': False,
                }
            )
            if created:
                notifications_created += 1

        # Notification supplémentaire pour client1
        NotificationFraude.objects.get_or_create(
            client=client1,
            defaults={
                'type_alerte': 'limite_depassee',
                'message': 'Votre limite mensuelle de carte est presque atteinte. 85% utilisés.',
                'lu': False,
                'archivee': False,
            }
        )
        notifications_created += 1

        self.stdout.write(self.style.SUCCESS(f'[OK] {notifications_created} notifications creees'))

        # 9. Créer des décisions du banquier
        self.stdout.write(self.style.SUCCESS('\nCréation des décisions du banquier...'))

        decisions_created = 0
        transactions_en_attente = Transaction.objects.filter(statut='en_attente', flag_fraude=True)[:2]
        
        for tx in transactions_en_attente:
            decision, created = Decision.objects.get_or_create(
                banquier=banquier,
                transaction=tx,
                defaults={
                    'action': 'surveiller',
                    'notes': 'Transaction suspecte nécessitant une surveillance accrue',
                    'commentaires': f'Transaction de {abs(tx.montant)}€ vers {tx.pays}. Le client a été contacté pour vérification.',
                }
            )
            if created:
                decisions_created += 1

        # Décision d'approbation pour une transaction normale
        tx_normale = Transaction.objects.filter(statut='approuvee', flag_fraude=False).first()
        if tx_normale:
            Decision.objects.get_or_create(
                banquier=banquier,
                transaction=tx_normale,
                defaults={
                    'action': 'approuver',
                    'notes': 'Transaction validée automatiquement',
                    'commentaires': 'Aucun problème détecté, transaction approuvée.',
                }
            )
            decisions_created += 1

        self.stdout.write(self.style.SUCCESS(f'[OK] {decisions_created} decisions creees'))

        # Résumé final
        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('RESUME DES DONNEES CREEES:'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(f'[OK] Utilisateurs: {User.objects.count()}')
        self.stdout.write(f'  - Admins: {User.objects.filter(user_type="admin").count()}')
        self.stdout.write(f'  - Banquiers: {User.objects.filter(user_type="banquier").count()}')
        self.stdout.write(f'  - Clients: {User.objects.filter(user_type="client").count()}')
        self.stdout.write(f'[OK] Comptes bancaires: {CompteBancaire.objects.count()}')
        self.stdout.write(f'[OK] Cartes bancaires: {CarteBancaire.objects.count()}')
        self.stdout.write(f'[OK] Transactions: {Transaction.objects.count()}')
        self.stdout.write(f'[OK] Notifications: {NotificationFraude.objects.count()}')
        self.stdout.write(f'[OK] Decisions: {Decision.objects.count()}')
        self.stdout.write(self.style.SUCCESS('\nIdentifiants de connexion:'))
        self.stdout.write(self.style.SUCCESS('  Admin: admin / admin123'))
        self.stdout.write(self.style.SUCCESS('  Banquier: banquier / banquier123'))
        self.stdout.write(self.style.SUCCESS('  Client 1: client1 / client123'))
        self.stdout.write(self.style.SUCCESS('  Client 2: client2 / client123'))
        self.stdout.write(self.style.SUCCESS('\n[OK] Donnees de test creees avec succes!'))

