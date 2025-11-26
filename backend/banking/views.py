from rest_framework import viewsets, status, generics, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.http import HttpResponse
import csv
from io import StringIO

from .models import User, CompteBancaire, CarteBancaire, Transaction, NotificationFraude, Decision
from .serializers import (
    UserSerializer, UserProfileSerializer, ChangePasswordSerializer,
    CompteBancaireSerializer, CarteBancaireSerializer, TransactionSerializer,
    NotificationFraudeSerializer, DecisionSerializer, RegisterSerializer,
    CustomTokenObtainPairSerializer
)
from .permissions import (
    IsAdmin, IsBanquier, IsClient, IsAdminOrBanquier,
    IsOwnerOrAdmin, IsOwnerCompteOrStaff
)


# ============ AUTHENTICATION VIEWS ============

class RegisterView(generics.CreateAPIView):
    """Inscription utilisateur"""
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = serializer.save()
        
        # Générer les tokens JWT
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'message': 'Inscription réussie'
        }, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """Connexion utilisateur"""
    permission_classes = [AllowAny]
    serializer_class = CustomTokenObtainPairSerializer


class ChangePasswordView(generics.UpdateAPIView):
    """Changement de mot de passe"""
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {"old_password": "Mot de passe incorrect."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({"message": "Mot de passe modifié avec succès."})


class LogoutView(generics.GenericAPIView):
    """Déconnexion avec blacklist du token"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({"message": "Déconnexion réussie"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ============ USER VIEWSETS ============

class UserViewSet(viewsets.ModelViewSet):
    """CRUD utilisateurs (Admin uniquement)"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'phone']
    ordering_fields = ['date_joined', 'username']

    @action(detail=False, methods=['get', 'put'], permission_classes=[IsAuthenticated])
    def profile(self, request):
        """Récupérer/mettre à jour le profil de l'utilisateur connecté"""
        if request.method == 'GET':
            serializer = UserProfileSerializer(request.user)
            return Response(serializer.data)
        elif request.method == 'PUT':
            serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)


# ============ COMPTE BANCAIRE VIEWSETS ============

class CompteBancaireViewSet(viewsets.ModelViewSet):
    """CRUD comptes bancaires"""
    queryset = CompteBancaire.objects.all()
    serializer_class = CompteBancaireSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['proprietaire']
    search_fields = ['iban']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin':
            return CompteBancaire.objects.all()
        elif user.user_type == 'banquier':
            return CompteBancaire.objects.all()
        else:  # client
            return CompteBancaire.objects.filter(proprietaire=user)

    def get_permissions(self):
        if self.action == 'create':
            return [IsAdmin()]
        return [IsAuthenticated()]


# ============ CARTE BANCAIRE VIEWSETS ============

class CarteBancaireViewSet(viewsets.ModelViewSet):
    """CRUD cartes bancaires"""
    queryset = CarteBancaire.objects.all()
    serializer_class = CarteBancaireSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['compte', 'statut']
    search_fields = ['numero']

    def get_queryset(self):
        user = self.request.user
        if user.user_type in ['admin', 'banquier']:
            return CarteBancaire.objects.all()
        else:  # client
            return CarteBancaire.objects.filter(compte__proprietaire=user)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update']:
            return [IsAdminOrBanquier()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrBanquier])
    def bloquer(self, request, pk=None):
        """Bloquer une carte bancaire"""
        carte = self.get_object()
        carte.statut = 'bloquee'
        carte.save()
        return Response({'message': 'Carte bloquée avec succès'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrBanquier])
    def debloquer(self, request, pk=None):
        """Débloquer une carte bancaire"""
        carte = self.get_object()
        carte.statut = 'active'
        carte.save()
        return Response({'message': 'Carte débloquée avec succès'})


# ============ TRANSACTION VIEWSETS ============

class TransactionViewSet(viewsets.ModelViewSet):
    """CRUD transactions"""
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['statut', 'pays', 'flag_fraude', 'compte_source', 'compte_destination']
    search_fields = ['description']
    ordering_fields = ['date_transaction', 'montant']

    def get_queryset(self):
        user = self.request.user
        if user.user_type in ['admin', 'banquier']:
            return Transaction.objects.all()
        else:  # client
            return Transaction.objects.filter(
                Q(compte_source__proprietaire=user) | Q(compte_destination__proprietaire=user)
            )

    def get_permissions(self):
        if self.action == 'destroy':
            return [IsAdmin()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], permission_classes=[IsClient])
    def mes_transactions(self, request):
        """Liste des transactions du client connecté"""
        transactions = Transaction.objects.filter(
            Q(compte_source__proprietaire=request.user) | Q(compte_destination__proprietaire=request.user)
        )
        serializer = self.get_serializer(transactions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrBanquier])
    def approuver(self, request, pk=None):
        """Approuver une transaction"""
        transaction = self.get_object()
        transaction.statut = 'approuvee'
        transaction.save()
        return Response({'message': 'Transaction approuvée'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrBanquier])
    def rejeter(self, request, pk=None):
        """Rejeter une transaction"""
        transaction = self.get_object()
        transaction.statut = 'rejetee'
        transaction.raison_blocage = request.data.get('raison', '')
        transaction.save()
        return Response({'message': 'Transaction rejetée'})

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def export_csv(self, request):
        """Exporter les transactions en CSV"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Limite selon le rôle
        if request.user.user_type == 'client':
            limit = None  # Pas de limite pour le client (ses propres transactions)
        elif request.user.user_type == 'banquier':
            limit = 1000
        else:  # admin
            limit = None
        
        if limit:
            queryset = queryset[:limit]
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="transactions.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'Compte Source', 'Compte Destination', 'Montant', 'Pays', 'Statut', 'Date', 'Description'])
        
        for transaction in queryset:
            writer.writerow([
                transaction.id,
                transaction.compte_source.iban,
                transaction.compte_destination.iban if transaction.compte_destination else '',
                transaction.montant,
                transaction.pays,
                transaction.statut,
                transaction.date_transaction,
                transaction.description
            ])
        
        return response


# ============ NOTIFICATION FRAUDE VIEWSETS ============

class NotificationFraudeViewSet(viewsets.ModelViewSet):
    """CRUD notifications de fraude"""
    queryset = NotificationFraude.objects.all()
    serializer_class = NotificationFraudeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['type_alerte', 'lu', 'archivee']
    ordering_fields = ['date_creation']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'client':
            return NotificationFraude.objects.filter(client=user)
        else:  # admin ou banquier peuvent voir toutes les notifications
            return NotificationFraude.objects.all()

    @action(detail=True, methods=['post'])
    def marquer_lu(self, request, pk=None):
        """Marquer une notification comme lue"""
        notification = self.get_object()
        notification.lu = True
        notification.save()
        return Response({'message': 'Notification marquée comme lue'})

    @action(detail=True, methods=['post'])
    def archiver(self, request, pk=None):
        """Archiver une notification"""
        notification = self.get_object()
        notification.archivee = True
        notification.save()
        return Response({'message': 'Notification archivée'})


# ============ DECISION VIEWSETS ============

class DecisionViewSet(viewsets.ModelViewSet):
    """CRUD décisions"""
    queryset = Decision.objects.all()
    serializer_class = DecisionSerializer
    permission_classes = [IsAdminOrBanquier]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['action', 'banquier', 'transaction']
    ordering_fields = ['date_decision']

    def perform_create(self, serializer):
        serializer.save(banquier=self.request.user)


# ============ DASHBOARD VIEWS ============

class DashboardStatsView(generics.RetrieveAPIView):
    """Statistiques pour le dashboard"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        if user.user_type == 'client':
            # Stats pour client
            comptes = CompteBancaire.objects.filter(proprietaire=user)
            total_solde = comptes.aggregate(total=Sum('solde'))['total'] or 0
            transactions_count = Transaction.objects.filter(
                Q(compte_source__proprietaire=user) | Q(compte_destination__proprietaire=user)
            ).count()
            notifications_non_lues = NotificationFraude.objects.filter(client=user, lu=False).count()
            
            return Response({
                'total_solde': float(total_solde),
                'nombre_comptes': comptes.count(),
                'nombre_transactions': transactions_count,
                'notifications_non_lues': notifications_non_lues
            })
        
        elif user.user_type == 'banquier':
            # Stats pour banquier
            transactions_en_attente = Transaction.objects.filter(statut='en_attente').count()
            transactions_flag_fraude = Transaction.objects.filter(flag_fraude=True).count()
            decisions_count = Decision.objects.filter(banquier=user).count()
            transactions_aujourdhui = Transaction.objects.filter(
                date_transaction__date=timezone.now().date()
            ).count()
            
            return Response({
                'transactions_en_attente': transactions_en_attente,
                'transactions_flag_fraude': transactions_flag_fraude,
                'mes_decisions': decisions_count,
                'transactions_aujourdhui': transactions_aujourdhui
            })
        
        else:  # admin
            # Stats pour admin
            total_users = User.objects.count()
            total_comptes = CompteBancaire.objects.count()
            total_transactions = Transaction.objects.count()
            total_cartes = CarteBancaire.objects.count()
            
            return Response({
                'total_users': total_users,
                'total_comptes': total_comptes,
                'total_transactions': total_transactions,
                'total_cartes': total_cartes
            })
