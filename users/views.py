from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout  # ← Ajoutez ceci
from django.contrib.auth.decorators import login_required  # ← Ajoutez ceci
from users.models import User, Agriculteur, Acheteur, Cooperative
from users.forms import RegisterForm, LoginForm, AgriculteurForm, AcheteurForm
from marketplace.models import OffreProduit
from django.apps import apps


def accueil(request):
    return render(request, "users/accueil.html")


# 🧾 INSCRIPTION GLOBALE
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data

            if data["password"] != data["confirm_password"]:
                messages.error(request, "❌ Les mots de passe ne correspondent pas.")
                return render(request, "users/register.html", {"form": form})

            user = form.save(commit=False)
            user.set_password(data["password"])  # ← Hashage du mot de passe
            user.save()

            # Stocker l'utilisateur dans la session
            request.session["user_id"] = user.id
            request.session["user_role"] = user.role

            # Redirection selon le rôle pour compléter le profil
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

            # ← CONNECTER L'UTILISATEUR APRÈS L'INSCRIPTION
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

            # ← CONNECTER L'UTILISATEUR APRÈS L'INSCRIPTION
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

        # ← CONNECTER L'UTILISATEUR APRÈS L'INSCRIPTION
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')

        messages.success(request, "✅ Coopérative enregistrée avec succès !")
        return redirect("dashboard_cooperative")

    return render(request, "users/register_cooperative.html", {"user": user})


# 🔐 CONNEXION (VERSION CORRIGÉE)
def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            # ← UTILISER authenticate() au lieu de get()
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                # ← UTILISER login() de Django
                login(request, user)
                
                # Stocker aussi dans la session pour compatibilité
                request.session["user_id"] = user.id
                request.session["user_role"] = user.role

                # Vérifie si l'utilisateur a complété son profil
                if user.role == "agriculteur" and hasattr(user, "agriculteur_profile"):
                    return redirect("dashboard_agriculteur")
                elif user.role == "acheteur" and hasattr(user, "acheteur_profile"):
                    return redirect("dashboard_acheteur")
                elif user.role == "cooperative" and user.cooperatives.exists():
                    return redirect("dashboard_cooperative")
                else:
                    messages.warning(request, "⚠️ Veuillez compléter votre profil avant d'accéder au tableau de bord.")
                    if user.role == "agriculteur":
                        return redirect("register_agriculteur")
                    elif user.role == "acheteur":
                        return redirect("register_acheteur")
                    elif user.role == "cooperative":
                        return redirect("register_cooperative")
            else:
                messages.error(request, "❌ Email ou mot de passe incorrect.")
    else:
        form = LoginForm()

    return render(request, "users/login.html", {"form": form})


# DASHBOARDS - Utilisez @login_required maintenant

def dashboard_agriculteur(request):
    user = request.user  # ← Utilisez request.user au lieu de session
    agriculteur = Agriculteur.objects.get(user=user)
    return render(request, "users/agriculteur/dashboard.html", {"user": user, "agriculteur": agriculteur})


@login_required
def gestion_cultures_view(request):
    user = request.user  # ← Utilisez request.user
    agriculteur = Agriculteur.objects.get(user=user)
    return render(request, "users/agriculteur/gestion_cultures.html", {"user": user, "agriculteur": agriculteur})


@login_required
def dashboard_acheteur(request):
    acheteur = Acheteur.objects.get(utilisateur=request.user)
    offres = OffreProduit.objects.select_related('produit', 'vendeur').filter(statut="disponible")

    # Filtres de recherche
    query = request.GET.get('q')
    localisation = request.GET.get('localisation')
    min_prix = request.GET.get('min_prix')
    max_prix = request.GET.get('max_prix')
    min_quantite = request.GET.get('min_quantite')
    max_quantite = request.GET.get('max_quantite')

    if query:
        offres = offres.filter(produit__nom__icontains=query)
    if localisation:
        offres = offres.filter(produit__localisation__icontains=localisation)
    if min_prix:
        offres = offres.filter(prix__gte=min_prix)
    if max_prix:
        offres = offres.filter(prix__lte=max_prix)
    if min_quantite:
        offres = offres.filter(quantite__gte=min_quantite)
    if max_quantite:
        offres = offres.filter(quantite__lte=max_quantite)

    context = {
        'acheteur': acheteur,
        'offres': offres,
    }
    return render(request, 'acheteur/dashboard.html', context)

@login_required
def dashboard_cooperative(request):
    user = request.user  # ← Utilisez request.user
    cooperative = Cooperative.objects.filter(membres=user).first()
    return render(request, "users/cooperative/dashboard.html", {"user": user, "cooperative": cooperative})





# 🚪 DÉCONNEXION (VERSION CORRIGÉE)
def logout_view(request):
    logout(request)  # ← Utilisez logout() de Django
    request.session.flush()
    messages.info(request, "✅ Déconnexion réussie.")
    return redirect("login")