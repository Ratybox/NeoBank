from django.shortcuts import render
from django.contrib.auth import authenticate
from rest_framework import generics, permissions, viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from django.db import models
from datetime import datetime, timedelta
from django.conf import settings
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.core.exceptions import ValidationError

from .models import User
from .serializers import (
    AdminLoginSerializer,
    SellerOTPRequestSerializer,
    BuyerOTPRequestSerializer,
    SellerOTPVerificationSerializer,
    BuyerOTPVerificationSerializer,
    PhoneEmailVerificationSerializer,
    KYCDocumentUploadSerializer,
    UserProfileSerializer,
    UserKYCStatusSerializer,
    AdminPasswordChangeSerializer,
    UserListSerializer,
    OTPRequestSerializer,
    UserMinimalAuthSerializer,
    SellerLoginSerializer,
    BuyerLoginSerializer,
    # New multi-step registration serializers
    PhoneRegistrationSerializer,
    EmailRegistrationSerializer,
    EmailVerificationSerializer,
    PasswordSetupSerializer,
    CompleteSellerRegistrationSerializer,
    CompleteBuyerRegistrationSerializer,
    ResendOTPSerializer,
    # Password Reset serializers
    PasswordResetRequestSerializer,
    PasswordResetVerifyOTPSerializer,
    PasswordResetConfirmSerializer
)
from .email_service import EmailService

# Variable globale pour stocker les access tokens des sellers
GLOBAL_SELLER_ACCESS_TOKENS = {}


def set_jwt_cookies(response, refresh_token, access_token, is_seller=False):
    """
    Configure les cookies JWT pour tous les utilisateurs (sellers, admins, buyers)
    """
    # Calculer les durées d'expiration
    refresh_expiration = datetime.now() + settings.SIMPLE_JWT.get('REFRESH_TOKEN_LIFETIME', timedelta(days=30))
    access_expiration = datetime.now() + settings.SIMPLE_JWT.get('ACCESS_TOKEN_LIFETIME', timedelta(minutes=15))

    # Configurer le cookie pour le token de rafraîchissement (toujours en HTTP-only)
    response.set_cookie(
        'refresh_token',
        refresh_token,
        expires=refresh_expiration,
        httponly=True,
        secure=not settings.DEBUG,  # Secure en production
        samesite='Lax'
    )
    # Configurer le cookie pour le token d'accès (toujours en HTTP-only)
    response.set_cookie(
        'access_token',
        access_token,
        expires=access_expiration,
        httponly=True,
        secure=not settings.DEBUG,
        samesite='Lax'
    )
    return response





class AdminLoginView(APIView):
    """
    Connexion admin avec mot de passe
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="تسجيل دخول المدير",
        request_body=AdminLoginSerializer,
        responses={200: "تم تسجيل الدخول بنجاح"}
    )
    def post(self, request):
        serializer = AdminLoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Générer des tokens JWT
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Créer la réponse
            response = Response({
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'message': 'تم تسجيل الدخول بنجاح'
            })
            
            # Configurer les cookies (admin utilise les cookies pour access token)
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=False)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SellerOTPRequestView(APIView):
    """
    Demande d'OTP pour seller (connexion)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="طلب رمز OTP للبائع",
        request_body=SellerOTPRequestSerializer,
        responses={200: "تم إرسال رمز OTP"}
    )
    def post(self, request):
        serializer = SellerOTPRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Générer et envoyer l'OTP
            otp_code = user.generate_otp()
            
            # TODO: Intégrer service SMS/Email pour envoyer l'OTP
            # Pour le développement, on retourne l'OTP dans la réponse
            
            return Response({
                'message': f'تم إرسال رمز OTP إلى {user.phone or user.email}',
                'otp_code': otp_code,  # À supprimer en production!
                'expires_in': '10 دقائق'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SellerOTPVerificationView(APIView):
    """
    Vérification OTP et connexion seller
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="التحقق من رمز OTP وتسجيل دخول البائع",
        request_body=SellerOTPVerificationSerializer,
        responses={200: "تم تسجيل الدخول بنجاح"}
    )
    def post(self, request):
        serializer = SellerOTPVerificationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Marquer le téléphone/email comme vérifié
            if user.phone:
                user.is_phone_verified = True
            if user.email:
                user.is_email_verified = True
            
            # Effacer l'OTP après utilisation
            user.clear_otp()
            
            # Générer des tokens JWT
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Stocker l'access token pour les sellers
            GLOBAL_SELLER_ACCESS_TOKENS[user.id] = access_token
            
            # Créer la réponse
            response = Response({
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'access_token': access_token,
                'message': 'تم تسجيل الدخول بنجاح'
            })
            
            # Configurer les cookies (seller utilise access token dans le body)
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=True)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





class BuyerOTPRequestView(APIView):
    """
    Demande d'OTP pour buyer (connexion)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="طلب رمز OTP للمشتري",
        request_body=BuyerOTPRequestSerializer,
        responses={200: "تم إرسال رمز OTP"}
    )
    def post(self, request):
        serializer = BuyerOTPRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Générer et envoyer l'OTP
            otp_code = user.generate_otp()
            
            # TODO: Intégrer service SMS/Email pour envoyer l'OTP
            # Pour le développement, on retourne l'OTP dans la réponse
            
            return Response({
                'message': f'تم إرسال رمز OTP إلى {user.phone or user.email}',
                'otp_code': otp_code,  # À supprimer en production!
                'expires_in': '10 دقائق'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BuyerOTPVerificationView(APIView):
    """
    Vérification OTP et connexion buyer
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="التحقق من رمز OTP وتسجيل دخول المشتري",
        request_body=BuyerOTPVerificationSerializer,
        responses={200: "تم تسجيل الدخول بنجاح"}
    )
    def post(self, request):
        serializer = BuyerOTPVerificationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Marquer le téléphone/email comme vérifié
            if user.phone:
                user.is_phone_verified = True
            if user.email:
                user.is_email_verified = True
            
            # Effacer l'OTP après utilisation
            user.clear_otp()
            
            # Générer des tokens JWT
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Stocker l'access token pour les buyers (comme les sellers)
            GLOBAL_SELLER_ACCESS_TOKENS[user.id] = access_token
            
            # Créer la réponse
            response = Response({
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'access_token': access_token,
                'message': 'تم تسجيل الدخول بنجاح'
            })
            
            # Configurer les cookies (buyer utilise access token dans le body comme seller)
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=True)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class KYCDocumentUploadView(APIView):
    """
    Upload des documents KYC pour les sellers
    """
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="رفع وثائق التحقق من الهوية",
        request_body=KYCDocumentUploadSerializer,
        responses={200: "تم رفع الوثائق بنجاح"}
    )
    def post(self, request):
        if request.user.user_type != 'seller':
            return Response(
                {'error': 'هذه الخدمة مخصصة للبائعين فقط'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = KYCDocumentUploadSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        
        if serializer.is_valid():
            user = serializer.save()
            
            return Response({
                'message': 'تم رفع الوثائق بنجاح',
                'kyc_status': user.kyc_status,
                'kyc_complete': user.is_kyc_complete()
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """
    Profil utilisateur (seller ou admin)
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserProfileSerializer(request.user, context={'request': request})
        
        # Pour les sellers, ajouter un nouveau access token si nécessaire
        response_data = serializer.data
        
        if request.user.user_type == 'seller' and 'refresh_token' in request.COOKIES:
            refresh_token = request.COOKIES.get('refresh_token')
            
            try:
                refresh = RefreshToken(refresh_token)
                access_token = str(refresh.access_token)
                response_data['access_token'] = access_token
            except Exception:
                pass
        
        return Response(response_data)
    
    def put(self, request):
        serializer = UserProfileSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminKYCManagementView(APIView):
    """
    Gestion KYC par l'admin
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Liste des demandes KYC"""
        if request.user.user_type != 'admin':
            return Response(
                {'error': 'غير مصرح لك بالوصول'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Filtrer par statut si spécifié
        kyc_status = request.query_params.get('status', None)
        queryset = User.objects.filter(user_type='seller')
        
        if kyc_status:
            queryset = queryset.filter(kyc_status=kyc_status)
        
        serializer = UserKYCStatusSerializer(queryset, many=True)
        return Response(serializer.data)
    
    def patch(self, request, user_id):
        """Approuver/Rejeter une demande KYC"""
        if request.user.user_type != 'admin':
            return Response(
                {'error': 'غير مصرح لك بالوصول'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            seller = User.objects.get(id=user_id, user_type='seller')
        except User.DoesNotExist:
            return Response(
                {'error': 'البائع غير موجود'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = UserKYCStatusSerializer(
            seller, 
            data=request.data, 
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            
            # TODO: Envoyer notification email/SMS au seller
            
            return Response({
                'message': 'تم تحديث حالة التحقق بنجاح',
                'kyc_status': seller.kyc_status
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminPasswordChangeView(APIView):
    """
    Changement de mot de passe admin
    """
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="تغيير كلمة مرور المدير",
        request_body=AdminPasswordChangeSerializer,
        responses={200: "تم تغيير كلمة المرور بنجاح"}
    )
    def post(self, request):
        if request.user.user_type != 'admin':
            return Response(
                {'error': 'هذه الخدمة مخصصة للمديرين فقط'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = AdminPasswordChangeSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            # Changer le mot de passe
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            
            # Générer de nouveaux tokens
            refresh = RefreshToken.for_user(request.user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            response = Response({
                'message': 'تم تغيير كلمة المرور بنجاح'
            })
            
            # Configurer les nouveaux cookies
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=False)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TokenRefreshCookieAPIView(APIView):
    """
    Rafraîchissement des tokens JWT via cookies
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        refresh_token = request.COOKIES.get('refresh_token')
        
        if not refresh_token:
            return Response(
                {'error': 'لم يتم العثور على رمز التحديث'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Créer un nouveau token d'accès
            refresh = RefreshToken(refresh_token)
            access_token = str(refresh.access_token)
            
            # Créer la réponse (no access_token in body)
            response = Response({'message': 'تم تحديث الرمز بنجاح'})
            
            # Set only the new access_token in the cookie, keep the same refresh_token
            access_expiration = datetime.now() + settings.SIMPLE_JWT.get('ACCESS_TOKEN_LIFETIME', timedelta(minutes=15))
            response.set_cookie(
                'access_token',
                access_token,
                expires=access_expiration,
                httponly=True,
                secure=not settings.DEBUG,
                samesite='Lax'
            )
            return response
        
        except Exception as e:
            return Response(
                {'error': f'رمز غير صالح: {str(e)}'},
                status=status.HTTP_401_UNAUTHORIZED
            )


class VerifyCookieAuthView(APIView):
    """
    Vérification de l'authentification via cookies
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Si cette vue est atteinte, c'est que l'utilisateur est authentifié
        response = Response({
            'authenticated': True,
            'user': UserMinimalAuthSerializer(request.user).data
        })
        
        # Pour les sellers, ajouter un nouveau access token
        if request.user.user_type == 'seller' and 'refresh_token' in request.COOKIES:
            refresh_token = request.COOKIES.get('refresh_token')
            
            try:
                refresh = RefreshToken(refresh_token)
                access_token = str(refresh.access_token)
                
                # Ajouter l'access token à la réponse
                response.data['access_token'] = access_token
            except Exception:
                pass
        
        return response


class LogoutView(APIView):
    """
    Déconnexion avec blacklist des tokens
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        try:
            # 1. Récupérer l'access token du header
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            access_token_str = None
            if auth_header and auth_header.startswith('Bearer '):
                access_token_str = auth_header[7:]
            
            # 2. Récupérer le refresh token
            refresh_token = request.COOKIES.get('refresh_token')
            if not refresh_token:
                refresh_token = request.data.get('refresh')
            
            if not refresh_token:
                return Response({'error': 'مطلوب رمز التحديث'}, status=400)
            
            # 3. Préparer la réponse
            response = Response({'message': 'تم تسجيل الخروج بنجاح'}, status=200)
            
            # 4. Supprimer les cookies
            if request.COOKIES.get('refresh_token'):
                response.delete_cookie('refresh_token')
                response.delete_cookie('access_token')
            
            # 5. Blacklister les tokens
            refresh = RefreshToken(refresh_token)
            refresh.blacklist()
            
            # Blacklister l'access token s'il existe
            if access_token_str:
                try:
                    access_token = AccessToken(access_token_str)
                    
                    token_record, created = OutstandingToken.objects.get_or_create(
                        jti=access_token['jti'],
                        defaults={
                            'token': access_token_str,
                            'user_id': access_token['user_id'],
                            'expires_at': timezone.make_aware(
                                datetime.fromtimestamp(access_token['exp'])
                            )
                        }
                    )
                    
                    BlacklistedToken.objects.get_or_create(token=token_record)
                except Exception as e:
                    print(f"Error while blacklisting access token: {str(e)}")
                    pass
            
            return response
        
        except TokenError as e:
            return Response({'error': str(e)}, status=400)
        except Exception as e:
            return Response({'error': f'خطأ أثناء تسجيل الخروج: {str(e)}'}, status=400)


class UserListView(generics.ListAPIView):
    """
    Liste des utilisateurs (admin seulement)
    """
    serializer_class = UserListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.user_type != 'admin':
            return User.objects.none()
        
        user_type = self.request.query_params.get('type', None)
        queryset = User.objects.all()
        
        if user_type:
            queryset = queryset.filter(user_type=user_type)
        
        return queryset.order_by('-date_joined')


class PhoneEmailVerificationView(APIView):
    """
    Vérification générale de téléphone/email avec OTP
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = PhoneEmailVerificationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Marquer comme vérifié
            if user.phone and request.data.get('phone'):
                user.is_phone_verified = True
            if user.email and request.data.get('email'):
                user.is_email_verified = True
            
            user.clear_otp()
            
            return Response({
                'message': 'تم التحقق بنجاح',
                'verified': True
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OTPRequestView(APIView):
    """
    Demande générale d'OTP
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            email = serializer.validated_data.get('email')
            phone = serializer.validated_data.get('phone')
            purpose = serializer.validated_data.get('purpose', 'login')
            
            # Trouver l'utilisateur
            user = None
            if email:
                try:
                    user = User.objects.get(email=email)
                except User.DoesNotExist:
                    return Response(
                        {'error': 'المستخدم غير موجود'},
                        status=status.HTTP_404_NOT_FOUND
                    )
            elif phone:
                try:
                    user = User.objects.get(phone=phone)
                except User.DoesNotExist:
                    return Response(
                        {'error': 'المستخدم غير موجود'},
                        status=status.HTTP_404_NOT_FOUND
                    )
            
            if user:
                otp_code = user.generate_otp()
                
                # TODO: Envoyer OTP via SMS/Email
                
                return Response({
                    'message': f'تم إرسال رمز OTP إلى {phone or email}',
                    'otp_code': otp_code,  # À supprimer en production!
                    'purpose': purpose
                })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SellerLoginView(APIView):
    """
    Login for sellers with password or OTP
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="تسجيل دخول البائع",
        request_body=SellerLoginSerializer,
        responses={200: "تم تسجيل الدخول بنجاح"}
    )
    def post(self, request):
        serializer = SellerLoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Store access token for sellers
            GLOBAL_SELLER_ACCESS_TOKENS[user.id] = access_token
            
            # Create response (no access_token in body)
            response = Response({
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'message': 'تم تسجيل الدخول بنجاح'
            })
            
            # Set cookies for both tokens
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=True)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BuyerLoginView(APIView):
    """
    Login for buyers with password or OTP
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="تسجيل دخول المشتري",
        request_body=BuyerLoginSerializer,
        responses={200: "تم تسجيل الدخول بنجاح"}
    )
    def post(self, request):
        serializer = BuyerLoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Create response (no access_token in body)
            response = Response({
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'message': 'تم تسجيل الدخول بنجاح'
            })
            
            # Set cookies for both tokens
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=True)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# NEW MULTI-STEP REGISTRATION VIEWS

class PhoneRegistrationView(APIView):
    """
    Step 1: Register phone number (no OTP verification)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="تسجيل رقم الهاتف - الخطوة الأولى",
        request_body=PhoneRegistrationSerializer,
        responses={201: "تم تسجيل رقم الهاتف بنجاح"}
    )
    def post(self, request):
        serializer = PhoneRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            phone = serializer.validated_data['phone']
            user_type = serializer.validated_data['user_type']
            
            # Create a temporary user with phone only (no OTP needed)
            if user_type == 'seller':
                # Generate a temporary username for seller
                temp_username = f"temp_seller_{phone.replace('+', '').replace(' ', '')}"
                user = User.objects.create_seller(
                    username=temp_username,
                    phone=phone,
                    full_name="",  # Will be filled later
                )
            else:  # buyer
                user = User.objects.create_buyer(
                    phone=phone,
                    full_name="",  # Will be filled later
                )
            
            # Mark phone as verified directly (no OTP verification)
            user.is_phone_verified = True
            user.save()
            
            return Response({
                'message': f'تم تسجيل رقم الهاتف {phone} بنجاح',
                'phone': phone,
                'user_type': user_type,
                'is_phone_verified': True,
                'next_step': 'إدخال البريد الإلكتروني'
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmailRegistrationView(APIView):
    """
    Step 2: Add email and send OTP (previously step 3)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="تسجيل البريد الإلكتروني - الخطوة الثانية",
        request_body=EmailRegistrationSerializer,
        responses={200: "تم إرسال رمز OTP إلى البريد الإلكتروني"}
    )
    def post(self, request):
        serializer = EmailRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            email = serializer.validated_data['email']
            
            # Add email to user
            user.email = email
            user.save()
            
            # Generate and send OTP
            otp_code = user.generate_otp()
            
            # Send OTP email
            email_sent = EmailService.send_otp_email(
                email=email,
                otp_code=otp_code,
                user_name=user.full_name or "عزيزي المستخدم",
                purpose='registration'
            )
            
            if email_sent:
                return Response({
                    'message': f'تم إرسال رمز OTP إلى {email}',
                    'phone': user.phone,
                    'email': email,
                    'user_type': user.user_type,
                    'expires_in': '10 دقائق',
                    'next_step': 'التحقق من رمز OTP للبريد الإلكتروني',
                    'email_sent': True
                })
            else:
                return Response({
                    'message': f'تم إنشاء رمز OTP ولكن حدث خطأ في إرسال البريد الإلكتروني',
                    'phone': user.phone,
                    'email': email,
                    'user_type': user.user_type,
                    'otp_code': otp_code,  # Include OTP in response if email failed
                    'expires_in': '10 دقائق',
                    'next_step': 'التحقق من رمز OTP للبريد الإلكتروني',
                    'email_sent': False
                })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmailVerificationView(APIView):
    """
    Step 3: Verify email OTP (previously step 4)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="التحقق من رمز OTP للبريد الإلكتروني - الخطوة الثالثة",
        request_body=EmailVerificationSerializer,
        responses={200: "تم التحقق من البريد الإلكتروني بنجاح"}
    )
    def post(self, request):
        serializer = EmailVerificationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Mark email as verified
            user.is_email_verified = True
            user.save()
            user.clear_otp()
            
            return Response({
                'message': 'تم التحقق من البريد الإلكتروني بنجاح',
                'phone': user.phone,
                'email': user.email,
                'user_type': user.user_type,
                'is_phone_verified': True,
                'is_email_verified': True,
                'next_step': 'إعداد كلمة المرور'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordSetupView(APIView):
    """
    Step 4: Setup password (previously step 5)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="إعداد كلمة المرور - الخطوة الرابعة",
        request_body=PasswordSetupSerializer,
        responses={200: "تم إعداد كلمة المرور بنجاح"}
    )
    def post(self, request):
        serializer = PasswordSetupSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            password = serializer.validated_data['password']
            
            # Set password
            user.set_password(password)
            user.save()
            
            return Response({
                'message': 'تم إعداد كلمة المرور بنجاح',
                'phone': user.phone,
                'email': user.email,
                'user_type': user.user_type,
                'is_phone_verified': True,
                'is_email_verified': True,
                'password_set': True,
                'next_step': 'إكمال المعلومات الشخصية'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CompleteSellerRegistrationView(APIView):
    """
    Step 5: Complete seller registration with personal info (previously step 6)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="إكمال تسجيل البائع - الخطوة الأخيرة",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['phone', 'email', 'username', 'full_name', 'iban', 'identity_number'],
            properties={
                'phone': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='رقم الهاتف المسجل مسبقاً',
                    example='+966501234567'
                ),
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_EMAIL,
                    description='البريد الإلكتروني المسجل والمُفعَّل مسبقاً',
                    example='seller@example.com'
                ),
                'username': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='اسم المستخدم (أحرف لاتينية فقط، 3-150 حرف)',
                    min_length=3,
                    max_length=150,
                    example='seller_123'
                ),
                'full_name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='الاسم الكامل (مطلوب، حد أقصى 100 حرف)',
                    max_length=100,
                    example='أحمد محمد العلي'
                ),
                'business_name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='اسم النشاط التجاري (اختياري، حد أقصى 100 حرف)',
                    max_length=100,
                    example='متجر أحمد للإلكترونيات'
                ),
                'iban': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='رقم الآيبان (مطلوب، حد أقصى 34 حرف)',
                    max_length=34,
                    example='SA0380000000608010167519'
                ),
                'identity_number': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='رقم الهوية (مطلوب، 10 أرقام)',
                    max_length=10,
                    example='1234567890'
                ),
                'profile_image': openapi.Schema(
                    type=openapi.TYPE_FILE,
                    description='صورة الملف الشخصي (اختياري)',
                    format=openapi.FORMAT_BINARY
                )
            }
        ),
        responses={
            201: openapi.Response(
                description="تم إكمال تسجيل البائع بنجاح",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'user': openapi.Schema(type=openapi.TYPE_OBJECT),
                        'authenticated': openapi.Schema(type=openapi.TYPE_BOOLEAN),
                        'next_step': openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            400: openapi.Response(description="خطأ في البيانات المدخلة")
        }
    )
    def post(self, request):
        serializer = CompleteSellerRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Update user information
            user.username = serializer.validated_data['username']
            user.full_name = serializer.validated_data['full_name']
            user.business_name = serializer.validated_data.get('business_name', '')
            user.iban = serializer.validated_data['iban']
            user.identity_number = serializer.validated_data['identity_number']
            
            # Set profile image if provided
            profile_image = serializer.validated_data.get('profile_image')
            if profile_image:
                user.profile_image = profile_image
            
            user.save()
            
            # Generate JWT tokens for login
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Store access token for sellers
            GLOBAL_SELLER_ACCESS_TOKENS[user.id] = access_token
            
            # Create response
            response = Response({
                'message': 'تم إكمال تسجيل البائع بنجاح',
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'next_step': 'رفع وثائق التحقق من الهوية (KYC) - اختياري'
            }, status=status.HTTP_201_CREATED)
            
            # Configure cookies
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=True)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CompleteBuyerRegistrationView(APIView):
    """
    Step 5: Complete buyer registration with personal info (previously step 6)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="إكمال تسجيل المشتري - الخطوة الأخيرة",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['phone', 'email', 'full_name'],
            properties={
                'phone': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='رقم الهاتف المسجل مسبقاً',
                    example='+966501234567'
                ),
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_EMAIL,
                    description='البريد الإلكتروني المسجل والمُفعَّل مسبقاً',
                    example='buyer@example.com'
                ),
                'full_name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='الاسم الكامل (مطلوب، حد أقصى 100 حرف)',
                    max_length=100,
                    example='فاطمة أحمد السالم'
                ),
                'profile_image': openapi.Schema(
                    type=openapi.TYPE_FILE,
                    description='صورة الملف الشخصي (اختياري)',
                    format=openapi.FORMAT_BINARY
                )
            }
        ),
        responses={
            201: openapi.Response(
                description="تم إكمال تسجيل المشتري بنجاح",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'user': openapi.Schema(type=openapi.TYPE_OBJECT),
                        'authenticated': openapi.Schema(type=openapi.TYPE_BOOLEAN),
                        'registration_complete': openapi.Schema(type=openapi.TYPE_BOOLEAN)
                    }
                )
            ),
            400: openapi.Response(description="خطأ في البيانات المدخلة")
        }
    )
    def post(self, request):
        serializer = CompleteBuyerRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Update user information
            user.full_name = serializer.validated_data['full_name']
            
            # Set profile image if provided
            profile_image = serializer.validated_data.get('profile_image')
            if profile_image:
                user.profile_image = profile_image
            
            user.save()
            
            # Generate JWT tokens for login
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Create response
            response = Response({
                'message': 'تم إكمال تسجيل المشتري بنجاح',
                'user': UserMinimalAuthSerializer(user).data,
                'authenticated': True,
                'registration_complete': True
            }, status=status.HTTP_201_CREATED)
            
            # Configure cookies (buyer uses access token in body like seller)
            response = set_jwt_cookies(response, refresh_token, access_token, is_seller=True)
            
            return response
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ResendOTPView(APIView):
    """
    Resend OTP during registration process (only for email now)
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="إعادة إرسال رمز OTP أثناء التسجيل",
        request_body=ResendOTPSerializer,
        responses={200: "تم إعادة إرسال رمز OTP"}
    )
    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            step = serializer.validated_data['step']
            
            # Only email OTP is supported now (phone verification removed)
            if step != 'email':
                return Response({
                    'error': 'Only email OTP resending is supported'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Generate and send OTP
            otp_code = user.generate_otp()
            
            # Send OTP email
            email_sent = EmailService.send_otp_email(
                email=user.email,
                otp_code=otp_code,
                user_name=user.full_name or "عزيزي المستخدم",
                purpose='verification'
            )
            
            if email_sent:
                return Response({
                    'message': f'تم إعادة إرسال رمز OTP إلى {user.email}',
                    'expires_in': '10 دقائق',
                    'step': step,
                    'contact': user.email,
                    'email_sent': True
                })
            else:
                return Response({
                    'message': f'تم إنشاء رمز OTP ولكن حدث خطأ في إرسال البريد الإلكتروني',
                    'otp_code': otp_code,  # Include OTP in response if email failed
                    'expires_in': '10 دقائق',
                    'step': step,
                    'contact': user.email,
                    'email_sent': False
                })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmailTestView(APIView):
    """
    Test email connection and send a test email (Admin only)
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Test email connection"""
        if request.user.user_type != 'admin':
            return Response({
                'error': 'غير مصرح لك بالوصول'
            }, status=status.HTTP_403_FORBIDDEN)
        
        connection_status = EmailService.test_email_connection()
        return Response(connection_status)
    
    def post(self, request):
        """Send a test email"""
        if request.user.user_type != 'admin':
            return Response({
                'error': 'غير مصرح لك بالوصول'
            }, status=status.HTTP_403_FORBIDDEN)
        
        test_email = request.data.get('email')
        if not test_email:
            return Response({
                'error': 'Email address is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Send test OTP email
        success = EmailService.send_otp_email(
            email=test_email,
            otp_code='123456',
            user_name='مستخدم تجريبي',
            purpose='test'
        )
        
        if success:
            return Response({
                'message': f'تم إرسال بريد إلكتروني تجريبي إلى {test_email}',
                'success': True
            })
        else:
            return Response({
                'message': f'فشل في إرسال البريد الإلكتروني إلى {test_email}',
                'success': False
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# PASSWORD RESET VIEWS

class PasswordResetRequestView(APIView):
    """
    Step 1: Request password reset - send OTP to email
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="طلب إعادة تعيين كلمة المرور - إرسال رمز OTP",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email'],
            properties={
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_EMAIL,
                    description='البريد الإلكتروني للحساب المراد إعادة تعيين كلمة المرور له',
                    example='user@example.com'
                )
            }
        ),
        responses={
            200: openapi.Response(
                description="تم إرسال رمز OTP إلى البريد الإلكتروني",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'email': openapi.Schema(type=openapi.TYPE_STRING),
                        'expires_in': openapi.Schema(type=openapi.TYPE_STRING),
                        'next_step': openapi.Schema(type=openapi.TYPE_STRING),
                        'email_sent': openapi.Schema(type=openapi.TYPE_BOOLEAN)
                    }
                )
            ),
            400: openapi.Response(description="خطأ في البيانات المدخلة")
        }
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generate and send OTP
            otp_code = user.generate_otp()
            
            # Send OTP email
            email_sent = EmailService.send_otp_email(
                email=user.email,
                otp_code=otp_code,
                user_name=user.full_name or "عزيزي المستخدم",
                purpose='password_reset'
            )
            
            if email_sent:
                return Response({
                    'message': f'تم إرسال رمز OTP إلى {user.email}',
                    'email': user.email,
                    'expires_in': '10 دقائق',
                    'next_step': 'التحقق من رمز OTP',
                    'email_sent': True
                })
            else:
                return Response({
                    'message': f'تم إنشاء رمز OTP ولكن حدث خطأ في إرسال البريد الإلكتروني',
                    'email': user.email,
                    'otp_code': otp_code,  # Include OTP in response if email failed
                    'expires_in': '10 دقائق',
                    'next_step': 'التحقق من رمز OTP',
                    'email_sent': False
                })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetVerifyOTPView(APIView):
    """
    Step 2: Verify OTP for password reset
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="التحقق من رمز OTP لإعادة تعيين كلمة المرور",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email', 'otp_code'],
            properties={
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_EMAIL,
                    description='البريد الإلكتروني للحساب',
                    example='user@example.com'
                ),
                'otp_code': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='رمز OTP المُرسل إلى البريد الإلكتروني (6 أرقام)',
                    max_length=6,
                    example='123456'
                )
            }
        ),
        responses={
            200: openapi.Response(
                description="تم التحقق من رمز OTP بنجاح",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'email': openapi.Schema(type=openapi.TYPE_STRING),
                        'verified': openapi.Schema(type=openapi.TYPE_BOOLEAN),
                        'next_step': openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            400: openapi.Response(description="رمز OTP غير صحيح أو منتهي الصلاحية")
        }
    )
    def post(self, request):
        serializer = PasswordResetVerifyOTPSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            return Response({
                'message': 'تم التحقق من رمز OTP بنجاح',
                'email': user.email,
                'verified': True,
                'next_step': 'إدخال كلمة المرور الجديدة'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmView(APIView):
    """
    Step 3: Set new password after OTP verification
    """
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="تعيين كلمة المرور الجديدة بعد التحقق من OTP",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email', 'otp_code', 'new_password', 'new_password_confirm'],
            properties={
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_EMAIL,
                    description='البريد الإلكتروني للحساب',
                    example='user@example.com'
                ),
                'otp_code': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='رمز OTP المُرسل إلى البريد الإلكتروني (6 أرقام)',
                    max_length=6,
                    example='123456'
                ),
                'new_password': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='كلمة المرور الجديدة (8 أحرف على الأقل)',
                    min_length=8,
                    example='newpassword123'
                ),
                'new_password_confirm': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='تأكيد كلمة المرور الجديدة',
                    min_length=8,
                    example='newpassword123'
                )
            }
        ),
        responses={
            200: openapi.Response(
                description="تم تغيير كلمة المرور بنجاح",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'email': openapi.Schema(type=openapi.TYPE_STRING),
                        'success': openapi.Schema(type=openapi.TYPE_BOOLEAN)
                    }
                )
            ),
            400: openapi.Response(description="خطأ في البيانات أو رمز OTP غير صحيح")
        }
    )
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            new_password = serializer.validated_data['new_password']
            
            # Set new password
            user.set_password(new_password)
            user.save()
            
            # Clear OTP after successful password reset
            user.clear_otp()
            
            return Response({
                'message': 'تم تغيير كلمة المرور بنجاح',
                'email': user.email,
                'success': True
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
