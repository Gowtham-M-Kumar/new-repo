from django.shortcuts import redirect
from django.http import HttpResponseForbidden

class AppAccessMiddleware:
    """
    Restrict app access based on URL prefix
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        user = request.user
        path = request.path

        if not user.is_authenticated:
            return self.get_response(request)

        if user.is_superuser:
            return self.get_response(request)

        # akgt protection
        if path.startswith('/akgt/') and user.app_access != 'akgt':
            return HttpResponseForbidden("Access denied.")

        # akwgt protection
        if path.startswith('/akwgt/') and user.app_access != 'akwgt':
            return HttpResponseForbidden("Access denied.")

        # Loans intentionally skipped for now

        return self.get_response(request)
