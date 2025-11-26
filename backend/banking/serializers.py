from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User, CompteBancaire, CarteBancaire, Transaction, NotificationFraude, Decision


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, validators=[validate_password])
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'user_type', 'first_name', 'last_name', 'password', 'is_active', 'date_joined']
        read_only_fields = ['id', 'date_joined']
        extra_kwargs = {
            'password': {'write_only': True, 'required': False}
        }

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer pour la mise à jour du profil utilisateur"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'first_name', 'last_name', 'user_type', 'date_joined']
        read_only_fields = ['id', 'username', 'user_type', 'date_joined']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({"new_password_confirm": "Les mots de passe ne correspondent pas."})
        return attrs


class CompteBancaireSerializer(serializers.ModelSerializer):
    proprietaire_username = serializers.CharField(source='proprietaire.username', read_only=True)
    
    class Meta:
        model = CompteBancaire
        fields = ['id', 'iban', 'proprietaire', 'proprietaire_username', 'solde', 'date_creation', 'date_modification']
        read_only_fields = ['iban', 'date_creation', 'date_modification']


class CarteBancaireSerializer(serializers.ModelSerializer):
    numero_masque = serializers.SerializerMethodField()
    compte_iban = serializers.CharField(source='compte.iban', read_only=True)
    
    class Meta:
        model = CarteBancaire
        fields = ['id', 'numero', 'numero_masque', 'compte', 'compte_iban', 'statut', 'limite_journaliere', 'limite_mensuelle', 'date_creation', 'date_expiration']
        read_only_fields = ['numero', 'date_creation']

    def get_numero_masque(self, obj):
        return obj.numero_masque()


class TransactionSerializer(serializers.ModelSerializer):
    compte_source_iban = serializers.CharField(source='compte_source.iban', read_only=True)
    compte_destination_iban = serializers.CharField(source='compte_destination.iban', read_only=True, allow_null=True)
    
    class Meta:
        model = Transaction
        fields = ['id', 'compte_source', 'compte_source_iban', 'compte_destination', 'compte_destination_iban', 
                  'montant', 'pays', 'statut', 'date_transaction', 'description', 'flag_fraude', 'raison_blocage']
        read_only_fields = ['date_transaction', 'flag_fraude']


class NotificationFraudeSerializer(serializers.ModelSerializer):
    transaction_id = serializers.IntegerField(source='transaction.id', read_only=True, allow_null=True)
    
    class Meta:
        model = NotificationFraude
        fields = ['id', 'client', 'transaction', 'transaction_id', 'type_alerte', 'message', 'lu', 'archivee', 'date_creation']
        read_only_fields = ['date_creation']


class DecisionSerializer(serializers.ModelSerializer):
    banquier_username = serializers.CharField(source='banquier.username', read_only=True)
    transaction_id = serializers.IntegerField(source='transaction.id', read_only=True)
    
    class Meta:
        model = Decision
        fields = ['id', 'banquier', 'banquier_username', 'transaction', 'transaction_id', 'action', 'notes', 'commentaires', 'date_decision']
        read_only_fields = ['date_decision']


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Serializer personnalisé pour l'authentification JWT"""
    
    def validate(self, attrs):
        # Utiliser la validation parente qui gère l'authentification
        data = super().validate(attrs)
        # Ajouter les données utilisateur à la réponse
        data['user'] = UserSerializer(self.user).data
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'user_type', 'phone', 'first_name', 'last_name']
        extra_kwargs = {
            'username': {'required': True},
            'email': {'required': False, 'allow_blank': True, 'allow_null': True},
            'phone': {'required': False, 'allow_blank': True, 'allow_null': True},
            'first_name': {'required': False, 'allow_blank': True, 'allow_null': True},
            'last_name': {'required': False, 'allow_blank': True, 'allow_null': True},
            'user_type': {'required': False},
        }

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password_confirm'):
            raise serializers.ValidationError({"password_confirm": "Les mots de passe ne correspondent pas."})
        
        # Définir user_type par défaut à 'client' si non spécifié
        if 'user_type' not in attrs or not attrs.get('user_type'):
            attrs['user_type'] = 'client'
        
        # Vérifier que username n'existe pas déjà
        if User.objects.filter(username=attrs.get('username')).exists():
            raise serializers.ValidationError({"username": "Ce nom d'utilisateur est déjà utilisé."})
        
        # Vérifier que email n'existe pas déjà (si fourni)
        if attrs.get('email') and User.objects.filter(email=attrs.get('email')).exists():
            raise serializers.ValidationError({"email": "Cet email est déjà utilisé."})
        
        return attrs

    def create(self, validated_data):
        password_confirm = validated_data.pop('password_confirm', None)
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user
