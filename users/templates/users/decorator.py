# users/decorators.py
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def user_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("user_id"):
            messages.warning(request, "⚠️ Veuillez vous connecter pour accéder à cette page.")
            return redirect("login")
        return view_func(request, *args, **kwargs)
    return wrapper
