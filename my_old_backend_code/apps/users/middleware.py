from django.utils.functional import SimpleLazyObject
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
import jwt
import logging
import re

logger = logging.getLogger(__name__)

class JWTCookieMiddleware(MiddlewareMixin):
    """
    Middleware that extracts JWT tokens from cookies for authentication.
    Supports both admin (cookie-based) and seller (header-based) authentication.
    Excludes registration and login routes from automatic authentication.
    """
    
    # Paths that should not have automatic JWT authentication
    EXCLUDED_PATHS = [
        r'^/api/users/auth/register/.*$',  # All registration routes
        r'^/api/users/auth/seller/login/$',  # Seller login
        r'^/api/users/auth/buyer/login/$',   # Buyer login
        r'^/api/users/auth/admin/login/$',   # Admin login
        r'^/api/users/auth/seller/otp-request/$',  # Seller OTP request
        r'^/api/users/auth/seller/otp-verify/$',   # Seller OTP verify
        r'^/api/users/auth/buyer/otp-request/$',   # Buyer OTP request
        r'^/api/users/auth/buyer/otp-verify/$',    # Buyer OTP verify
        r'^/api/users/auth/password-reset/.*$',    # Password reset routes
        r'^/api/users/auth/otp/request/$',         # General OTP request
        r'^/api/users/auth/verify/phone-email/$',  # Phone/email verification
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
        
    def _should_exclude_path(self, path):
        """Check if the current path should be excluded from JWT authentication"""
        for pattern in self.EXCLUDED_PATHS:
            if re.match(pattern, path):
                return True
        return False
        
    def __call__(self, request):
        # Check if the current path should be excluded from JWT authentication
        if self._should_exclude_path(request.path):
            logger.debug(f"Excluding path {request.path} from JWT authentication")
            response = self.get_response(request)
            return response
        
        # Check if access token is in cookies (mainly for admin)
        access_token = request.COOKIES.get('access_token')
        
        # If token found in cookies, add it to Authorization header
        if access_token and not request.META.get('HTTP_AUTHORIZATION'):
            try:
                # Verify token validity before adding to header
                AccessToken(access_token)
                auth_header = f'Bearer {access_token}'
                request.META['HTTP_AUTHORIZATION'] = auth_header
                logger.debug("JWT token extracted from cookie and added to Authorization header")
                
            except TokenError as e:
                logger.warning(f"Invalid access token in cookie: {str(e)}")
                # Token is invalid, do not add header, but do not delete cookies
                pass
            except Exception as e:
                logger.error(f"Error processing JWT token from cookie: {str(e)}")
                pass
        
        response = self.get_response(request)
        
        # Do NOT delete cookies if access token is invalid/expired
        return response


class RabetAuthenticationMiddleware(MiddlewareMixin):
    """
    Custom authentication middleware for Rabet project.
    Handles different authentication flows for admin and sellers.
    Excludes registration and login routes from automatic authentication.
    """
    
    # Paths that should not have automatic authentication
    EXCLUDED_PATHS = [
        r'^/api/users/auth/register/.*$',  # All registration routes
        r'^/api/users/auth/seller/login/$',  # Seller login
        r'^/api/users/auth/buyer/login/$',   # Buyer login
        r'^/api/users/auth/admin/login/$',   # Admin login
        r'^/api/users/auth/seller/otp-request/$',  # Seller OTP request
        r'^/api/users/auth/seller/otp-verify/$',   # Seller OTP verify
        r'^/api/users/auth/buyer/otp-request/$',   # Buyer OTP request
        r'^/api/users/auth/buyer/otp-verify/$',    # Buyer OTP verify
        r'^/api/users/auth/password-reset/.*$',    # Password reset routes
        r'^/api/users/auth/otp/request/$',         # General OTP request
        r'^/api/users/auth/verify/phone-email/$',  # Phone/email verification
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
        
    def _should_exclude_path(self, path):
        """Check if the current path should be excluded from authentication"""
        for pattern in self.EXCLUDED_PATHS:
            if re.match(pattern, path):
                return True
        return False
        
    def process_request(self, request):
        """
        Process the request to set up authentication context
        """
        # Check if the current path should be excluded from authentication
        if self._should_exclude_path(request.path):
            logger.debug(f"Excluding path {request.path} from authentication middleware")
            # Set user as AnonymousUser for excluded paths
            from django.contrib.auth.models import AnonymousUser
            request.user = AnonymousUser()
            return None
        
        # Initialize user as AnonymousUser
        request.user = SimpleLazyObject(lambda: self._get_user(request))
        
    def _get_user(self, request):
        """
        Get the authenticated user from the request
        """
        try:
            # Try JWT authentication first
            jwt_auth = JWTAuthentication()
            auth_result = jwt_auth.authenticate(request)
            
            if auth_result:
                user, token = auth_result
                return user
                
        except Exception as e:
            logger.debug(f"JWT authentication failed: {str(e)}")
            
        # Fall back to AnonymousUser
        from django.contrib.auth.models import AnonymousUser
        return AnonymousUser()
        
    def __call__(self, request):
        self.process_request(request)
        response = self.get_response(request)
        return response 