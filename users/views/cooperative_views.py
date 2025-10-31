from django.shortcuts import render, redirect
from users.models import User, Cooperative

def dashboard_cooperative(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = User.objects.get(id=user_id)
    cooperative = Cooperative.objects.filter(membres=user).first()

    return render(request, "users/cooperative/dashboard.html", {
        "user": user,
        "cooperative": cooperative
    })
