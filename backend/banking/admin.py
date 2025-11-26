from django.contrib import admin
from .models import User, CompteBancaire, CarteBancaire, Transaction, NotificationFraude, Decision


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'user_type', 'is_active', 'date_joined']
    list_filter = ['user_type', 'is_active']
    search_fields = ['username', 'email', 'phone']


@admin.register(CompteBancaire)
class CompteBancaireAdmin(admin.ModelAdmin):
    list_display = ['iban', 'proprietaire', 'solde', 'date_creation']
    list_filter = ['date_creation']
    search_fields = ['iban', 'proprietaire__username']


@admin.register(CarteBancaire)
class CarteBancaireAdmin(admin.ModelAdmin):
    list_display = ['numero_masque', 'compte', 'statut', 'limite_journaliere', 'limite_mensuelle']
    list_filter = ['statut', 'date_creation']
    search_fields = ['numero', 'compte__iban']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'compte_source', 'montant', 'pays', 'statut', 'date_transaction']
    list_filter = ['statut', 'pays', 'date_transaction']
    search_fields = ['compte_source__iban', 'compte_destination__iban']


@admin.register(NotificationFraude)
class NotificationFraudeAdmin(admin.ModelAdmin):
    list_display = ['id', 'client', 'transaction', 'type_alerte', 'lu', 'date_creation']
    list_filter = ['type_alerte', 'lu', 'date_creation']
    search_fields = ['client__username', 'transaction__id']


@admin.register(Decision)
class DecisionAdmin(admin.ModelAdmin):
    list_display = ['id', 'banquier', 'transaction', 'action', 'date_decision']
    list_filter = ['action', 'date_decision']
    search_fields = ['banquier__username', 'transaction__id']
