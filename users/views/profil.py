from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from users.models import User  
from users.forms import ProfileForm 

@login_required
def profil_vendeur(request, user_id):
    """Affiche le profil d’un vendeur (ou permet à l’utilisateur de modifier le sien)."""
    vendeur = get_object_or_404(User, id=user_id)

    # ✅ Si c’est le profil de l’utilisateur connecté → il peut modifier
    if vendeur == request.user:
        if request.method == "POST":
            form = ProfileForm(request.POST, request.FILES, instance=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, "✅ Profil mis à jour avec succès.")
                return redirect("profil_vendeur", user_id=request.user.id)
        else:
            form = ProfileForm(instance=request.user)
        return render(request, "users/mon_profil.html", {"form": form, "vendeur": vendeur, "editable": True})
    
    # ✅ Sinon → profil public (lecture seule)
    return render(request, "users/profil_public.html", {"vendeur": vendeur, "editable": False})
