from pathlib import Path
from datetime import timedelta
import os
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

# Security settings
SECRET_KEY = config('SECRET_KEY', default='django-insecure-d8f&#7066iyd3667=d*k+@qhcss9(r=!ayj!hmq$yg2to0cavq')

DEBUG = config('DEBUG', default=True, cast=bool)

# Configuration des hosts autorisés
if DEBUG:
    ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')
else:
    # En production, autoriser les domaines Rabit + fallback
    ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='admin.rabit.sa,www.admin.rabit.sa,rabit.sa,www.rabit.sa,localhost,127.0.0.1,156.244.12.174').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party apps
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'drf_yasg',
    'ckeditor',
    'ckeditor_uploader',
    
    # Local apps
    'apps.core',
    'apps.users',
    'apps.kyc',
    'apps.products',
    'apps.orders',
    'apps.payments',
    'apps.disputes',
    'apps.admin_panel',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # For static files
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'apps.users.middleware.JWTCookieMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'RabetBackend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'RabetBackend.wsgi.application'

# Database - Version simplifiée avec uniquement SQLite
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Riyadh'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Add these lines for better static files handling
STATICFILES_DIRS = [
    BASE_DIR / 'static',
] if (BASE_DIR / 'static').exists() else []

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Custom User Model
AUTH_USER_MODEL = 'users.User'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=30),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': None,
    'JWK_URL': None,
    'LEEWAY': 0,
    
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
    
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'TOKEN_USER_CLASS': 'rest_framework_simplejwt.models.TokenUser',
    
    'JTI_CLAIM': 'jti',
    
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=60),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
}

# CORS Settings
if DEBUG:
    CORS_ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ]
else:
    CORS_ALLOWED_ORIGINS = [
        "https://admin.rabit.sa",
        "https://www.admin.rabit.sa",
        "https://rabit.sa",
        "https://www.rabit.sa",
        "https://app.rabit.sa",
        "https://www.app.rabit.sa",
    ]

CORS_ALLOW_ALL_ORIGINS = DEBUG  # Allow all origins in development only
CORS_ALLOW_CREDENTIALS = True

# Add these CORS headers for better API support
CORS_ALLOWED_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'access-control-allow-origin',  # Ajout pour preflight
    'access-control-allow-methods',  # Ajout pour preflight
    'access-control-allow-headers',  # Ajout pour preflight
]

# Ajout pour supporter toutes les méthodes HTTP nécessaires
CORS_ALLOWED_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# Configuration additionnelle pour CORS
CORS_PREFLIGHT_MAX_AGE = 86400  # Cache preflight for 24 hours

# Security Settings
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
    SECURE_HSTS_SECONDS = config('SECURE_HSTS_SECONDS', default=31536000, cast=int)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# Static files configuration for production
if not DEBUG:
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
    # Add this for better static files serving
    WHITENOISE_USE_FINDERS = True
    WHITENOISE_AUTOREFRESH = True

# Logging
LOGS_DIR = BASE_DIR / 'logs'
if not LOGS_DIR.exists():
    LOGS_DIR.mkdir()

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': LOGS_DIR / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

# Rabet specific settings
RABET_SETTINGS = {
    'OTP_EXPIRY_MINUTES': 10,
    'PAYMENT_LINK_EXPIRY_DAYS': 30,
    'AUTO_DELIVERY_DAYS': 3,
    'AUTO_RELEASE_DAYS': 10,
    'SUPPORTED_IMAGE_FORMATS': ['JPEG', 'JPG', 'PNG', 'PDF'],
    'MAX_UPLOAD_SIZE': 5 * 1024 * 1024,  # 5MB
    'KSA_COUNTRY_CODE': '+966',
}

# CKEditor Configuration
CKEDITOR_UPLOAD_PATH = "ckeditor_uploads/"
CKEDITOR_IMAGE_BACKEND = "pillow"
CKEDITOR_RESTRICT_BY_USER = True
CKEDITOR_BROWSE_SHOW_DIRS = True
CKEDITOR_JQUERY_URL = None  # Disable jQuery
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'Custom',
        'toolbar_Custom': [
            ['Bold', 'Italic', 'Underline', 'Strike'],
            ['NumberedList', 'BulletedList', '-', 'Outdent', 'Indent'],
            ['Link', 'Unlink'],
            ['RemoveFormat', 'Source'],
            ['Format', 'Font', 'FontSize'],
            ['TextColor', 'BGColor'],
            ['JustifyLeft', 'JustifyCenter', 'JustifyRight', 'JustifyBlock'],
        ],
        'height': 300,
        'width': '100%',
        'extraAllowedContent': '*(*){*};div(*){*}',
        'removeButtons': 'Image,Flash,Table,HorizontalRule,Smiley,SpecialChar,PageBreak,Iframe',
        'versionCheck': False,  # Disable version check
    },
    'landing_page': {
        'toolbar': 'Custom',
        'toolbar_Custom': [
            ['Bold', 'Italic', 'Underline', 'Strike'],
            ['Format', 'Styles'],
            ['NumberedList', 'BulletedList', '-', 'Outdent', 'Indent'],
            ['Link', 'Unlink'],
            ['JustifyLeft', 'JustifyCenter', 'JustifyRight', 'JustifyBlock'],
            ['TextColor', 'BGColor'],
            ['RemoveFormat', 'Source'],
        ],
        'format_tags': 'p;h1;h2;h3;h4;h5;h6;pre;address;div',
        'stylesSet': [
            {'name': 'Main Title', 'element': 'h1', 'styles': {'color': '#2c3e50', 'font-weight': 'bold'}},
            {'name': 'Section Title', 'element': 'h2', 'styles': {'color': '#34495e', 'font-weight': 'bold'}},
            {'name': 'Subsection Title', 'element': 'h3', 'styles': {'color': '#7f8c8d', 'font-weight': 'bold'}},
            {'name': 'Highlighted Text', 'element': 'span', 'styles': {'background-color': '#f39c12', 'color': 'white', 'padding': '2px 5px', 'border-radius': '3px'}},
            {'name': 'Important Note', 'element': 'div', 'styles': {'background-color': '#ecf0f1', 'padding': '10px', 'border-left': '4px solid #3498db', 'margin': '10px 0'}},
        ],
        'height': 400,
        'width': '100%',
        'extraAllowedContent': '*(*){*};div(*){*}',
        'removeButtons': 'Image,Flash,Table,HorizontalRule,Smiley,SpecialChar,PageBreak,Iframe',
        'versionCheck': False,  # Disable version check
    },
}

# Email Configuration for Zoho Mail
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.zoho.sa'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'donotreply@rabit.sa'
EMAIL_HOST_PASSWORD = 'eY@jvq6s'
DEFAULT_FROM_EMAIL = 'donotreply@rabit.sa'
EMAIL_USE_SSL = False

# Email settings for OTP
OTP_EMAIL_SETTINGS = {
    'FROM_NAME': 'Rabet Team',
    'FROM_EMAIL': 'donotreply@rabit.sa',
    'SUBJECT_PREFIX': '[Rabet] ',
}
