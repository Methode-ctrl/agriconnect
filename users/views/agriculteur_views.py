from django.shortcuts import render, redirect ,get_object_or_404
from django.contrib import messages
from users.models import User, Agriculteur ,Culture
from users.forms import CultureForm


def dashboard_agriculteur(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = User.objects.get(id=user_id)
    agriculteur = Agriculteur.objects.get(user=user)
    return render(request, "users/agriculteur/dashboard.html", {"user": user, "agriculteur": agriculteur})


def gestion_cultures_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    user = User.objects.get(id=user_id)
    agriculteur = Agriculteur.objects.get(user=user)

    # Exemple de message pour test
    messages.info(request, "📊 Page de gestion des cultures en cours de développement.")
    return render(request, "users/agriculteur/gestion_cultures.html", {"user": user, "agriculteur": agriculteur})


#Gestion des cultures

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from users.models import Culture, Agriculteur, User
from users.forms import CultureForm

def gestion_cultures(request):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.error(request, "Session expirée. Veuillez vous reconnecter.")
        return redirect("login")

    user = User.objects.get(id=user_id)
    agriculteur = Agriculteur.objects.get(user=user)
    cultures = Culture.objects.filter(agriculteur=agriculteur)

    if request.method == "POST":
        form = CultureForm(request.POST, request.FILES)
        if form.is_valid():
            culture = form.save(commit=False)
            culture.agriculteur = agriculteur
            culture.save()
            messages.success(request, "🌾 Nouvelle culture enregistrée avec succès.")
            return redirect("gestion_cultures")
    else:
        form = CultureForm()

    return render(request, "users/agriculteur/gestion_cultures.html", {
        "form": form,
        "cultures": cultures,
        "user": user,
    })



def edit_culture(request, id):
    culture = get_object_or_404(Culture, id=id)
    form = CultureForm(request.POST or None, instance=culture)
    if form.is_valid():
        form.save()
        messages.success(request, "✅ Culture mise à jour avec succès !")
        return redirect("gestion_cultures")
    return render(request, "users/agriculteur/edit_culture.html", {"form": form, "culture": culture})


def delete_culture(request, id):
    culture = get_object_or_404(Culture, id=id)
    if request.method == "POST":
        culture.delete()
        messages.warning(request, "🗑️ Culture supprimée avec succès.")
        return redirect("gestion_cultures")
    return render(request, "users/agriculteur/delete_culture.html", {"culture": culture})


def actualites_agriculteur(request):
    return render(request, "users/agriculteur/actualites_agriculteur.html")
