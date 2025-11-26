from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages


class AdminPanelMiddleware:
    """
    Middleware pour s'assurer que seuls les administrateurs peuvent accéder au panel admin
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Vérifier si l'URL commence par /admin-panel/
        if request.path.startswith('/admin-panel/'):
            # Exclure la page de login de cette vérification
            if not request.path.startswith('/admin-panel/login/'):
                # Vérifier si l'utilisateur est connecté
                if not request.user.is_authenticated:
                    # Rediriger vers la page de login admin avec next parameter
                    login_url = reverse('admin_panel:login')
                    return redirect(f"{login_url}?next={request.path}")
                
                # Vérifier si l'utilisateur est admin
                elif request.user.user_type != 'admin':
                    # Rediriger vers la page de login avec un message d'erreur
                    messages.error(request, 'Accès refusé. Seuls les administrateurs peuvent accéder à ce panel.')
                    return redirect('admin_panel:login')
        
        response = self.get_response(request)
        return response 