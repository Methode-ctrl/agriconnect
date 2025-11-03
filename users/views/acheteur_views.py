from django.shortcuts import render, redirect
from users.models import User, Acheteur
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from marketplace.models import OffreProduit, Commande, AlerteProduit, Negociation, Favori
from django.db.models import Count, Avg, Q



@login_required
def dashboard_acheteur(request):
    """Tableau de bord personnalisé pour l’acheteur"""
    
    # Vérifier que l'utilisateur est un acheteur
    if getattr(request.user, "role", None) != "acheteur":
        messages.error(request, "❌ Accès non autorisé.")
        return redirect("dashboard")

    # Récupérer le profil acheteur
    acheteur = getattr(request.user, "acheteur_profile", None)

    # Offres disponibles sur le marché
    offres = OffreProduit.objects.filter(statut="disponible").select_related("produit", "vendeur")

    # Filtres de recherche
    q = request.GET.get("q", "")
    localisation = request.GET.get("localisation", "")
    min_prix = request.GET.get("min_prix", "")
    max_prix = request.GET.get("max_prix", "")
    min_quantite = request.GET.get("min_quantite", "")
    max_quantite = request.GET.get("max_quantite", "")

    if q:
        offres = offres.filter(Q(produit__nom__icontains=q) | Q(produit__variete__icontains=q))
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

    # Limite d'affichage
    offres = offres.order_by("-date_publication")[:20]

    # Statistiques
    nb_commandes = Commande.objects.filter(acheteur=request.user).count()
    nb_commandes_en_cours = Commande.objects.filter(
        acheteur=request.user, statut__in=["en_attente", "confirmee", "en_livraison"]
    ).count()
    nb_alertes = AlerteProduit.objects.filter(acheteur=request.user).count()
    nb_negociations = Negociation.objects.filter(acheteur=request.user, statut="en_attente").count()

    # Favoris
    favoris_ids = Favori.objects.filter(acheteur=request.user).values_list("offre_id", flat=True)

    context = {
        "acheteur": acheteur,
        "offres": offres,
        "nb_commandes": nb_commandes,
        "nb_commandes_en_cours": nb_commandes_en_cours,
        "nb_alertes": nb_alertes,
        "nb_negociations": nb_negociations,
        "favoris_ids": list(favoris_ids),
        "q": q,
        "localisation": localisation,
        "min_prix": min_prix,
        "max_prix": max_prix,
        "min_quantite": min_quantite,
        "max_quantite": max_quantite,
    }

    return render(request, "users/acheteur/dashboard.html", context)