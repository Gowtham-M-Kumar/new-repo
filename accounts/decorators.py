from django.shortcuts import redirect
from django.http import HttpResponseForbidden

def app_required(app_name):
    """
    Restrict access to a specific app
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):

            user = request.user

            if not user.is_authenticated:
                return redirect('accounts:login')

            if user.is_superuser:
                return view_func(request, *args, **kwargs)

            if user.app_access != app_name:
                return HttpResponseForbidden("You are not allowed to access this module.")

            return view_func(request, *args, **kwargs)

        return _wrapped_view
    return decorator
