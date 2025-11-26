from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MinValueValidator
from decimal import Decimal
import random
import string


class UserManager(BaseUserManager):
    def create_user(self, username, email=None, password=None, **extra_fields):
        if not username:
            raise ValueError('The username must be set')
        email = self.normalize_email(email) if email else None
        user = self.model(username=username, email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('user_type', 'admin')
        return self.create_user(username, email, password, **extra_fields)


class User(AbstractUser):
    USER_TYPES = (
        ('admin', 'Admin/Staff'),
        ('banquier', 'Banquier'),
        ('client', 'Client'),
    )
    
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='client')
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    objects = UserManager()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    def is_admin(self):
        return self.user_type == 'admin'

    def is_banquier(self):
        return self.user_type == 'banquier'

    def is_client(self):
        return self.user_type == 'client'


def generate_iban():
    """Génère un IBAN français fictif"""
    country_code = "FR"
    check_digits = str(random.randint(10, 99))
    bank_code = ''.join(random.choices(string.digits, k=5))
    branch_code = ''.join(random.choices(string.digits, k=5))
    account_number = ''.join(random.choices(string.digits, k=11))
    control_key = str(random.randint(10, 99))
    return f"{country_code}{check_digits}{bank_code}{branch_code}{account_number}{control_key}"


class CompteBancaire(models.Model):
    iban = models.CharField(max_length=34, unique=True, db_index=True)
    proprietaire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comptes')
    solde = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Compte Bancaire"
        verbose_name_plural = "Comptes Bancaires"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.iban} - {self.proprietaire.username}"

    def save(self, *args, **kwargs):
        if not self.iban:
            self.iban = generate_iban()
            # Vérifier l'unicité
            while CompteBancaire.objects.filter(iban=self.iban).exists():
                self.iban = generate_iban()
        super().save(*args, **kwargs)


def generate_card_number():
    """Génère un numéro de carte bancaire fictif (16 chiffres)"""
    return ''.join(random.choices(string.digits, k=16))


class CarteBancaire(models.Model):
    STATUT_CHOICES = (
        ('active', 'Active'),
        ('bloquee', 'Bloquée'),
        ('expiree', 'Expirée'),
    )
    
    numero = models.CharField(max_length=16, unique=True, db_index=True)
    compte = models.ForeignKey(CompteBancaire, on_delete=models.CASCADE, related_name='cartes')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='active')
    limite_journaliere = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('1000.00'))
    limite_mensuelle = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('5000.00'))
    date_creation = models.DateTimeField(auto_now_add=True)
    date_expiration = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Carte Bancaire"
        verbose_name_plural = "Cartes Bancaires"
        ordering = ['-date_creation']

    def __str__(self):
        return f"Carte {self.numero_masque()} - {self.compte.proprietaire.username}"

    def numero_masque(self):
        """Retourne le numéro masqué (**** **** **** 1234)"""
        if len(self.numero) >= 4:
            return f"**** **** **** {self.numero[-4:]}"
        return "**** **** **** ****"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = generate_card_number()
            # Vérifier l'unicité
            while CarteBancaire.objects.filter(numero=self.numero).exists():
                self.numero = generate_card_number()
        super().save(*args, **kwargs)


class Transaction(models.Model):
    STATUT_CHOICES = (
        ('en_attente', 'En attente'),
        ('approuvee', 'Approuvée'),
        ('rejetee', 'Rejetée'),
        ('bloquee', 'Bloquée'),
    )
    
    compte_source = models.ForeignKey(CompteBancaire, on_delete=models.CASCADE, related_name='transactions_sortantes')
    compte_destination = models.ForeignKey(CompteBancaire, on_delete=models.CASCADE, related_name='transactions_entrantes', null=True, blank=True)
    montant = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    pays = models.CharField(max_length=100, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_transaction = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)
    flag_fraude = models.BooleanField(default=False)
    raison_blocage = models.TextField(blank=True)

    class Meta:
        verbose_name = "Transaction"
        verbose_name_plural = "Transactions"
        ordering = ['-date_transaction']

    def __str__(self):
        return f"Transaction {self.id} - {self.montant}€ - {self.statut}"


class NotificationFraude(models.Model):
    TYPE_ALERTE_CHOICES = (
        ('transaction_suspecte', 'Transaction suspecte'),
        ('carte_bloquee', 'Carte bloquée'),
        ('limite_depassee', 'Limite dépassée'),
        ('pays_risque', 'Pays à risque'),
    )
    
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    type_alerte = models.CharField(max_length=50, choices=TYPE_ALERTE_CHOICES)
    message = models.TextField()
    lu = models.BooleanField(default=False)
    archivee = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notification Fraude"
        verbose_name_plural = "Notifications Fraude"
        ordering = ['-date_creation']

    def __str__(self):
        return f"Notification {self.type_alerte} - {self.client.username}"


class Decision(models.Model):
    ACTION_CHOICES = (
        ('approuver', 'Approuver'),
        ('rejeter', 'Rejeter'),
        ('bloquer', 'Bloquer'),
        ('surveiller', 'Surveiller'),
    )
    
    banquier = models.ForeignKey(User, on_delete=models.CASCADE, related_name='decisions')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='decisions')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    notes = models.TextField(blank=True)
    commentaires = models.TextField(blank=True)
    date_decision = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Décision"
        verbose_name_plural = "Décisions"
        ordering = ['-date_decision']

    def __str__(self):
        return f"Décision {self.action} - Transaction {self.transaction.id} - {self.banquier.username}"
