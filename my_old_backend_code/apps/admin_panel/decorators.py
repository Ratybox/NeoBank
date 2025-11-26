from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse


def admin_required(view_func):
    """
    Décorateur qui vérifie si l'utilisateur est un admin et le redirige vers 
    la page de login admin si ce n'est pas le cas.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            # Rediriger vers la page de login admin avec next parameter
            login_url = reverse('admin_panel:login')
            return redirect(f"{login_url}?next={request.path}")
        
        if request.user.user_type != 'admin':
            messages.error(request, 'Accès refusé. Seuls les administrateurs peuvent accéder à cette page.')
            return redirect('admin_panel:login')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def staff_required(view_func):
    """
    Décorateur qui vérifie si l'utilisateur est staff (admin ou staff member)
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            login_url = reverse('admin_panel:login')
            return redirect(f"{login_url}?next={request.path}")
        
        if not (request.user.user_type == 'admin' or request.user.is_staff):
            messages.error(request, 'Accès refusé. Permissions insuffisantes.')
            return redirect('admin_panel:login')
        
        return view_func(request, *args, **kwargs)
    return wrapper 