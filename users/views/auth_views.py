from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from users.models import User, Agriculteur, Acheteur, Cooperative
from users.forms import RegisterForm, LoginForm, AgriculteurForm, AcheteurForm


def accueil(request):
    return render(request, "users/accueil.html")


# 🧾 INSCRIPTION
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data

            if data["password"] != data["confirm_password"]:
                messages.error(request, "❌ Les mots de passe ne correspondent pas.")
                return render(request, "users/register.html", {"form": form})

            user = form.save(commit=False)
            user.set_password(data["password"])  # ✅ Hashage
            user.save()

            request.session["user_id"] = user.id
            request.session["user_role"] = user.role

            if user.role == "agriculteur":
                return redirect("register_agriculteur")
            elif user.role == "acheteur":
                return redirect("register_acheteur")
            elif user.role == "cooperative":
                return redirect("register_cooperative")

            messages.info(request, "Compte créé, veuillez compléter votre profil.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "users/register.html", {"form": form})


# 🌾 AGRICULTEUR
def register_agriculteur_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.error(request, "Session expirée. Veuillez vous reconnecter.")
        return redirect("login")

    user = User.objects.get(id=user_id)

    if request.method == "POST":
        form = AgriculteurForm(request.POST)
        if form.is_valid():
            agriculteur = form.save(commit=False)
            agriculteur.user = user
            agriculteur.save()

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, "✅ Profil agriculteur complété avec succès !")
            return redirect("dashboard_agriculteur")
    else:
        form = AgriculteurForm()

    return render(request, "users/register_agriculteur.html", {"form": form, "user": user})


# 🛒 ACHETEUR
def register_acheteur_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.error(request, "Session expirée. Veuillez vous reconnecter.")
        return redirect("login")

    user = User.objects.get(id=user_id)

    if request.method == "POST":
        form = AcheteurForm(request.POST)
        if form.is_valid():
            acheteur = form.save(commit=False)
            acheteur.user = user
            acheteur.save()

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, "✅ Profil acheteur complété avec succès !")
            return redirect("dashboard_acheteur")
    else:
        form = AcheteurForm()

    return render(request, "users/register_acheteur.html", {"form": form, "user": user})


# 🏢 COOPÉRATIVE
def register_cooperative_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.error(request, "Session expirée. Veuillez vous reconnecter.")
        return redirect("login")

    user = User.objects.get(id=user_id)

    if request.method == "POST":
        nom = request.POST.get("nom")
        description = request.POST.get("description")

        coop = Cooperative.objects.create(nom=nom, description=description)
        coop.membres.add(user)

        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, "✅ Coopérative enregistrée avec succès !")
        return redirect("dashboard_cooperative")

    return render(request, "users/register_cooperative.html", {"user": user})


# 🔐 CONNEXION
def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            try:
                user = User.objects.get(email=email)
                
                if user.check_password(password):
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    
                    request.session["user_id"] = user.id
                    request.session["user_role"] = user.role

                    messages.success(request, f"✅ Bienvenue {user.prenom} !")

                    if user.role == "agriculteur" and hasattr(user, "agriculteur_profile"):
                        return redirect("dashboard_agriculteur")
                    elif user.role == "acheteur" and hasattr(user, "acheteur_profile"):
                        return redirect("dashboard_acheteur")
                    elif user.role == "cooperative" and user.cooperatives.exists():
                        return redirect("dashboard_cooperative")
                    else:
                        messages.warning(request, "⚠️ Veuillez compléter votre profil.")
                        if user.role == "agriculteur":
                            return redirect("register_agriculteur")
                        elif user.role == "acheteur":
                            return redirect("register_acheteur")
                        elif user.role == "cooperative":
                            return redirect("register_cooperative")
                else:
                    messages.error(request, "❌ Email ou mot de passe incorrect.")
                    
            except User.DoesNotExist:
                messages.error(request, "❌ Email ou mot de passe incorrect.")
    else:
        form = LoginForm()

    return render(request, "users/login.html", {"form": form})


# DASHBOARDS
@login_required
def dashboard_agriculteur(request):
    user = request.user
    agriculteur = Agriculteur.objects.get(user=user)
    return render(request, "users/agriculteur/dashboard.html", {"user": user, "agriculteur": agriculteur})


@login_required
def gestion_cultures_view(request):
    user = request.user
    agriculteur = Agriculteur.objects.get(user=user)
    return render(request, "users/agriculteur/gestion_cultures.html", {"user": user, "agriculteur": agriculteur})


@login_required
def dashboard_acheteur(request):
    user = request.user
    acheteur = Acheteur.objects.get(user=user)
    return render(request, "users/acheteur/dashboard.html", {"user": user, "acheteur": acheteur})


@login_required
def dashboard_cooperative(request):
    user = request.user
    cooperative = Cooperative.objects.filter(membres=user).first()
    return render(request, "users/cooperative/dashboard.html", {"user": user, "cooperative": cooperative})


# 🚪 DÉCONNEXION
def logout_view(request):
    logout(request)
    request.session.flush()
    messages.info(request, "✅ Déconnexion réussie.")
    return redirect("login")