# marketplace/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count, Sum
from decimal import Decimal, InvalidOperation
from datetime import date

# ✅ IMPORTS DES MODÈLES ET FORMULAIRES
from .models import (
    Produit, OffreProduit, DemandeProduit, Commande, 
    Evaluation, Negociation, Favori, AlerteProduit
)
from .forms import ProduitForm, OffreProduitForm
# Notifications (weather app)
from weather.services import NotificationService
from weather.models import NotificationUtilisateur


# ==================== GESTION DES PRODUITS ====================

@login_required
def mes_produits(request):
    """Vue pour gérer les produits de l'agriculteur"""
    
    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES)
        if form.is_valid():
            produit = form.save(commit=False)
            produit.proprietaire = request.user
            produit.save()
            messages.success(request, "✅ Produit ajouté avec succès !")
            return redirect('mes_produits')
        else:
            messages.error(request, "❌ Erreur dans le formulaire. Veuillez vérifier les champs.")
    else:
        form = ProduitForm()
    
    produits = Produit.objects.filter(proprietaire=request.user).order_by('-date_creation')
    
    return render(request, 'marketplace/mes_produits.html', {
        'form': form,
        'produits': produits
    })


@login_required
def modifier_produit(request, produit_id):
    """Modifier un produit existant"""
    produit = get_object_or_404(Produit, id=produit_id, proprietaire=request.user)
    
    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES, instance=produit)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Produit modifié avec succès !")
            return redirect('mes_produits')
    else:
        form = ProduitForm(instance=produit)
    
    return render(request, 'marketplace/modifier_produit.html', {
        'form': form,
        'produit': produit
    })


@login_required
def supprimer_produit(request, produit_id):
    """Supprimer un produit"""
    produit = get_object_or_404(Produit, id=produit_id, proprietaire=request.user)
    
    if request.method == 'POST':
        nom_produit = produit.nom
        produit.delete()
        messages.success(request, f"✅ Le produit '{nom_produit}' a été supprimé avec succès.")
        return redirect('mes_produits')
    
    return render(request, 'marketplace/confirmer_suppression.html', {'produit': produit})


# ==================== PUBLICATION D'OFFRES ====================


@login_required
def publier_offre(request):
    """Vue pour publier une offre en choisissant un produit de l'utilisateur"""
    
    # Récupère les produits du user connecté
    produits = Produit.objects.filter(proprietaire=request.user)

    if request.method == 'POST':
        produit_id = request.POST.get('produit')
        quantite = request.POST.get('quantite')
        prix = request.POST.get('prix')

        # Validation de base
        if not produit_id or not quantite or not prix:
            messages.error(request, "❌ Veuillez remplir tous les champs.")
            return render(request, 'marketplace/formulaire_offre.html', {'produits': produits})

        try:
            # Vérifier que le produit appartient à l'utilisateur
            produit = Produit.objects.get(id=produit_id, proprietaire=request.user)
            
            # Convertir et valider les valeurs numériques
            quantite_float = float(quantite)
            prix_decimal = Decimal(prix)
            
            # Validation des valeurs
            if quantite_float <= 0:
                messages.error(request, "❌ La quantité doit être supérieure à 0.")
                return render(request, 'marketplace/formulaire_offre.html', {'produits': produits})
            
            if prix_decimal <= 0:
                messages.error(request, "❌ Le prix doit être supérieur à 0.")
                return render(request, 'marketplace/formulaire_offre.html', {'produits': produits})
            
            # Vérifier que la quantité ne dépasse pas le stock disponible
            if quantite_float > produit.quantite:
                messages.error(request, f"❌ Quantité insuffisante. Stock disponible : {produit.quantite} kg.")
                return render(request, 'marketplace/formulaire_offre.html', {'produits': produits})
            
            # Créer l'offre
            offre = OffreProduit.objects.create(
                produit=produit,
                vendeur=request.user,
                quantite=quantite_float,
                prix=prix_decimal,
                statut="disponible"
            )
            
            messages.success(request, f"✅ Offre publiée avec succès pour {produit.nom} !")
            return redirect('marche_public')
            
        except Produit.DoesNotExist:
            messages.error(request, "❌ Ce produit n'existe pas ou ne vous appartient pas.")
        except (ValueError, InvalidOperation) as e:
            messages.error(request, f"❌ Veuillez entrer des valeurs numériques valides.")
        except Exception as e:
            messages.error(request, f"❌ Erreur lors de la publication : {str(e)}")
        
        return render(request, 'marketplace/formulaire_offre.html', {'produits': produits})

    # GET request
    return render(request, 'marketplace/formulaire_offre.html', {'produits': produits})


@login_required
def publier_produit(request, produit_id):
    """Vue pour publier une offre directement depuis un produit spécifique"""
    
    produit = get_object_or_404(Produit, id=produit_id, proprietaire=request.user)
    
    if request.method == 'POST':
        quantite = request.POST.get('quantite')
        prix = request.POST.get('prix')

        if not quantite or not prix:
            messages.error(request, "❌ Veuillez remplir tous les champs.")
            return render(request, 'marketplace/publier_produit_specifique.html', {'produit': produit})

        try:
            quantite_float = float(quantite)
            prix_decimal = Decimal(prix)
            
            if quantite_float <= 0 or prix_decimal <= 0:
                messages.error(request, "❌ Les valeurs doivent être positives.")
                return render(request, 'marketplace/publier_produit_specifique.html', {'produit': produit})
            
            if quantite_float > produit.quantite:
                messages.error(request, f"❌ Stock insuffisant. Disponible : {produit.quantite} tonnes.")
                return render(request, 'marketplace/publier_produit_specifique.html', {'produit': produit})
            
            offre = OffreProduit.objects.create(
                produit=produit,
                vendeur=request.user,
                quantite=quantite_float,
                prix=prix_decimal,
                statut="disponible"
            )
            
            messages.success(request, f"✅ Offre publiée pour {produit.nom} !")
            return redirect('marche_public')
            
        except (ValueError, InvalidOperation):
            messages.error(request, f"❌ Valeurs numériques invalides.")
        except Exception as e:
            messages.error(request, f"❌ Erreur : {str(e)}")
        
        return render(request, 'marketplace/publier_produit_specifique.html', {'produit': produit})
    
    return render(request, 'marketplace/publier_produit_specifique.html', {'produit': produit})


# ==================== GESTION DES OFFRES ====================

@login_required
def modifier_offre(request, offre_id):
    """Modifier une offre existante"""
    offre = get_object_or_404(OffreProduit, id=offre_id, vendeur=request.user)
    
    if request.method == 'POST':
        quantite = request.POST.get('quantite')
        prix = request.POST.get('prix')
        
        try:
            offre.quantite = float(quantite)
            offre.prix = Decimal(prix)
            offre.save()
            messages.success(request, "✅ Offre modifiée avec succès !")
            return redirect('marche_public')
        except (ValueError, InvalidOperation):
            messages.error(request, "❌ Valeurs invalides.")
    
    return render(request, 'marketplace/modifier_offre.html', {'offre': offre})


@login_required
def supprimer_offre(request, offre_id):
    """Supprimer une offre"""
    offre = get_object_or_404(OffreProduit, id=offre_id, vendeur=request.user)
    
    if request.method == 'POST':
        offre.delete()
        messages.success(request, "✅ Offre supprimée avec succès.")
        return redirect('marche_public')
    
    return render(request, 'marketplace/confirmer_suppression_offre.html', {'offre': offre})


# ==================== MARCHÉ PUBLIC ====================

@login_required
def marche_public(request):
    """Affiche le marché public avec toutes les offres disponibles"""
    offres = OffreProduit.objects.filter(
        statut="disponible"
    ).select_related('produit', 'vendeur').order_by('-date_publication')
    
    return render(request, 'marketplace/marche_public.html', {'offres': offres})


def liste_produits(request):
    """Affiche le marché public (alias de marche_public)"""
    return marche_public(request)


@login_required
def recherche_avancee(request):
    """Vue pour la recherche avancée de produits dans le marché"""
    query = request.GET.get("q", "")
    localisation = request.GET.get("localisation", "")
    prix_max = request.GET.get("prix_max", "")
    
    # Base : uniquement les offres disponibles
    offres = OffreProduit.objects.filter(statut="disponible").select_related("produit", "vendeur")
    
    # Filtres dynamiques
    if query:
        offres = offres.filter(
            Q(produit__nom__icontains=query) |
            Q(produit__variete__icontains=query)
        )
    if localisation:
        offres = offres.filter(produit__localisation__icontains=localisation)
    if prix_max:
        try:
            offres = offres.filter(prix__lte=float(prix_max))
        except ValueError:
            pass
    
    offres = offres.order_by("-date_publication")
    
    return render(request, "marketplace/recherche_avancee.html", {
        "offres": offres,
        "query": query,
        "localisation": localisation,
        "prix_max": prix_max,
    })


# ==================== GESTION DES COMMANDES ====================

@login_required
def passer_commande(request, offre_id):
    """Permet à un acheteur de passer une commande"""
    offre = get_object_or_404(OffreProduit, id=offre_id, statut='disponible')
    
    if offre.vendeur == request.user:
        messages.error(request, "Vous ne pouvez pas commander votre propre produit.")
        return redirect('marche_public')
    
    if request.method == 'POST':
        quantite = request.POST.get('quantite')
        adresse_livraison = request.POST.get('adresse_livraison')
        date_livraison = request.POST.get('date_livraison_prevue')
        notes = request.POST.get('notes', '')
        
        if not quantite:
            messages.error(request, "❌ La quantité est obligatoire.")
            return render(request, 'marketplace/passer_commande.html', {'offre': offre})
        
        if not adresse_livraison:
            messages.error(request, "❌ L'adresse de livraison est obligatoire.")
            return render(request, 'marketplace/passer_commande.html', {'offre': offre})
        
        try:
            quantite_float = float(quantite)
            
            if quantite_float <= 0:
                messages.error(request, "❌ La quantité doit être supérieure à 0.")
                return render(request, 'marketplace/passer_commande.html', {'offre': offre})
            
            if quantite_float > offre.quantite:
                messages.error(request, f"❌ Quantité non disponible. Maximum : {offre.quantite} kg")
                return render(request, 'marketplace/passer_commande.html', {'offre': offre})
            
            prix_total = offre.prix * Decimal(str(quantite_float))
            
            # ✅ CRÉER LA COMMANDE
            commande = Commande.objects.create(
                acheteur=request.user,
                offre=offre,
                quantite=quantite_float,
                prix_total=prix_total,
                adresse_livraison=adresse_livraison,
                date_livraison_prevue=date_livraison if date_livraison else None,
                notes=notes,
                statut='en_attente'
            )
            
            print(f"✅ Commande créée: ID={commande.id}")
            
            # Mettre à jour le stock
            offre.quantite -= quantite_float
            if offre.quantite == 0:
                offre.statut = 'epuise'
            offre.save()
            
            print(f"✅ Stock mis à jour")
            
            # ✅✅✅ CRÉER LA NOTIFICATION POUR LE VENDEUR ✅✅✅
            try:
                from marketplace.models import Notification
                
                notification = Notification.objects.create(
                    destinataire=offre.vendeur,
                    type_notification='nouvelle_commande',
                    titre='🛒 Nouvelle commande reçue !',
                    message=f"{request.user.prenom} {request.user.nom} a passé une commande de {quantite_float} kg de {offre.produit.nom} pour un montant total de {prix_total} BIF.\n\nAdresse de livraison : {adresse_livraison}",
                    commande=commande,
                    lue=False
                )
                
                print(f"✅✅✅ NOTIFICATION CRÉÉE: ID={notification.id} pour vendeur {offre.vendeur.prenom} (ID={offre.vendeur.id})")
                
                # Vérification immédiate
                count = Notification.objects.filter(destinataire=offre.vendeur).count()
                print(f"✅ Total notifications pour {offre.vendeur.prenom}: {count}")
                
            except Exception as notif_error:
                print(f"❌❌❌ ERREUR NOTIFICATION: {str(notif_error)}")
                import traceback
                traceback.print_exc()
            
            messages.success(request, f"✅ Commande passée avec succès ! Montant : {prix_total} BIF")
            return redirect('mes_commandes')
            
        except ValueError:
            messages.error(request, "❌ Veuillez entrer une quantité valide (nombre).")
        except InvalidOperation:
            messages.error(request, "❌ Erreur dans le calcul du prix.")
        except Exception as e:
            print(f"❌ ERREUR GLOBALE: {str(e)}")
            import traceback
            traceback.print_exc()
            messages.error(request, f"❌ Erreur : {str(e)}")
        
        return render(request, 'marketplace/passer_commande.html', {'offre': offre})
    
    return render(request, 'marketplace/passer_commande.html', {'offre': offre})


@login_required
def commandes_recues(request):
    """Affiche les commandes reçues par le vendeur"""
    commandes = Commande.objects.filter(
        offre__vendeur=request.user
    ).select_related('acheteur', 'offre__produit').order_by('-date_commande')
    
    return render(request, 'marketplace/commandes_recues.html', {'commandes': commandes})


@login_required
def gerer_commande(request, commande_id):
    """Permet au vendeur de gérer une commande"""
    commande = get_object_or_404(Commande, id=commande_id, offre__vendeur=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'confirmer':
            commande.statut = 'confirmee'
            messages.success(request, "✅ Commande confirmée !")
        elif action == 'preparer':
            commande.statut = 'en_preparation'
            messages.success(request, "✅ Commande en préparation !")
        elif action == 'expedier':
            commande.statut = 'en_livraison'
            messages.success(request, "✅ Commande expédiée !")
        elif action == 'livrer':
            commande.statut = 'livree'
            commande.date_livraison_reelle = date.today()
            messages.success(request, "✅ Commande livrée !")
        elif action == 'annuler':
            commande.statut = 'annulee'
            # Remettre le stock
            commande.offre.quantite += commande.quantite
            commande.offre.save()
            messages.warning(request, "⚠️ Commande annulée.")
        
        commande.save()
        return redirect('commandes_recues')
    
    return render(request, 'marketplace/gerer_commande.html', {'commande': commande})


@login_required
def annuler_commande(request, commande_id):
    """Permet à l'acheteur d'annuler sa commande"""
    commande = get_object_or_404(Commande, id=commande_id, acheteur=request.user)
    
    # L'acheteur ne peut annuler que si la commande est en attente
    if commande.statut not in ['en_attente', 'confirmee']:
        messages.error(request, "❌ Cette commande ne peut plus être annulée.")
        return redirect('mes_commandes')
    
    if request.method == 'POST':
        commande.statut = 'annulee'
        commande.save()
        
        # Remettre le stock
        commande.offre.quantite += commande.quantite
        commande.offre.save()
        
        messages.success(request, "✅ Commande annulée avec succès.")
        return redirect('mes_commandes')
    
    return render(request, 'marketplace/confirmer_annulation.html', {'commande': commande})


@login_required
def detail_commande(request, commande_id):
    """Détails d'une commande spécifique"""
    commande = get_object_or_404(Commande, id=commande_id, acheteur=request.user)
    return render(request, "marketplace/detail_commande.html", {"commande": commande})


# ==================== ALERTES PRODUITS ====================

@login_required
def mes_alertes(request):
    """Affiche la liste des alertes de l'acheteur connecté"""
    alertes = AlerteProduit.objects.filter(acheteur=request.user).order_by("-date_creation")
    return render(request, "marketplace/mes_alertes.html", {"alertes": alertes})


@login_required
def creer_alerte(request):
    """Créer une nouvelle alerte produit"""
    if request.method == "POST":
        nom_produit = request.POST.get("nom_produit")
        prix_max = request.POST.get("prix_max")
        quantite_min = request.POST.get("quantite_min")
        localisation = request.POST.get("localisation")

        if not nom_produit:
            messages.error(request, "❌ Le nom du produit est obligatoire.")
        else:
            AlerteProduit.objects.create(
                acheteur=request.user,
                nom_produit=nom_produit,
                prix_max=prix_max if prix_max else None,
                quantite_min=quantite_min if quantite_min else None,
                localisation=localisation if localisation else "",
            )
            messages.success(request, "✅ Alerte créée avec succès !")
            return redirect("mes_alertes")

    return render(request, "marketplace/creer_alerte.html")


@login_required
def supprimer_alerte(request, alerte_id):
    """Supprimer une alerte existante"""
    alerte = get_object_or_404(AlerteProduit, id=alerte_id, acheteur=request.user)
    if request.method == "POST":
        alerte.delete()
        messages.success(request, "✅ Alerte supprimée avec succès.")
        return redirect("mes_alertes")
    return render(request, "marketplace/confirmer_suppression_alerte.html", {"alerte": alerte})


# ==================== FAVORIS ====================

@login_required
def mes_favoris(request):
    """Affiche la liste des offres ajoutées aux favoris"""
    favoris = Favori.objects.filter(acheteur=request.user).select_related('offre', 'offre__produit')
    return render(request, "marketplace/mes_favoris.html", {"favoris": favoris})


@login_required
def ajouter_favori(request, offre_id):
    """Ajoute une offre aux favoris"""
    offre = get_object_or_404(OffreProduit, id=offre_id)
    Favori.objects.get_or_create(acheteur=request.user, offre=offre)
    messages.success(request, "✅ Offre ajoutée à vos favoris.")
    return redirect("mes_favoris")


@login_required
def retirer_favori(request, offre_id):
    """Retire une offre des favoris"""
    favori = get_object_or_404(Favori, offre_id=offre_id, acheteur=request.user)
    favori.delete()
    messages.info(request, "🗑️ Offre retirée des favoris.")
    return redirect("mes_favoris")


# ==================== STATISTIQUES ====================

@login_required
def statistiques_achats(request):
    """Affiche les statistiques d'achat de l'acheteur"""
    stats = Commande.objects.filter(acheteur=request.user).aggregate(
        total_commandes=Count("id"),
        total_depense=Sum("prix_total"),
        moyenne_depense=Avg("prix_total"),
    )
    return render(request, "marketplace/statistiques_achats.html", {"stats": stats})


# ==================== ÉVALUATIONS ====================

@login_required
def mes_evaluations(request):
    """Affiche les évaluations que l'acheteur a laissées"""
    evaluations = Evaluation.objects.filter(auteur=request.user).select_related('commande', 'commande__offre')
    return render(request, "marketplace/mes_evaluations.html", {"evaluations": evaluations})


@login_required
def creer_evaluation(request, commande_id):
    """Créer une évaluation sur une commande terminée"""
    commande = get_object_or_404(Commande, id=commande_id, acheteur=request.user, statut="livree")

    if request.method == "POST":
        note = int(request.POST.get("note", 0))
        commentaire = request.POST.get("commentaire", "")

        if not (1 <= note <= 5):
            messages.error(request, "❌ La note doit être comprise entre 1 et 5.")
        else:
            Evaluation.objects.create(
                auteur=request.user,
                commande=commande,
                note=note,
                commentaire=commentaire
            )
            messages.success(request, "✅ Évaluation enregistrée avec succès !")
            return redirect("mes_evaluations")

    return render(request, "marketplace/creer_evaluation.html", {"commande": commande})


# ==================== NÉGOCIATIONS ====================

@login_required
def mes_negociations(request):
    """Liste des négociations de l'acheteur"""
    negociations = Negociation.objects.filter(acheteur=request.user).select_related('offre', 'offre__produit')
    return render(request, "marketplace/mes_negociations.html", {"negociations": negociations})


@login_required
def proposer_negociation(request, offre_id):
    """Proposer une négociation sur une offre"""
    offre = get_object_or_404(OffreProduit, id=offre_id)

    if request.method == "POST":
        nouveau_prix = request.POST.get("nouveau_prix")
        message = request.POST.get("message")

        if not nouveau_prix:
            messages.error(request, "❌ Vous devez indiquer un prix proposé.")
        else:
            Negociation.objects.create(
                offre=offre,
                acheteur=request.user,
                prix_propose=nouveau_prix,
                message=message
            )
            messages.success(request, "✅ Négociation envoyée à l'agriculteur.")
            return redirect("mes_negociations")

    return render(request, "marketplace/proposer_negociation.html", {"offre": offre})


@login_required
def repondre_negociation(request, nego_id):
    """Répondre à une négociation existante"""
    nego = get_object_or_404(Negociation, id=nego_id, offre__vendeur=request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "accepter":
            nego.statut = "acceptée"
            messages.success(request, "✅ Négociation acceptée !")
        elif action == "refuser":
            nego.statut = "refusée"
            messages.info(request, "ℹ️ Négociation refusée.")
        nego.save()
        return redirect("mes_negociations")

    return render(request, "marketplace/repondre_negociation.html", {"nego": nego})
# ==================== ACTIONS RAPIDES SUR LES NOTIFICATIONS ====================

@login_required
def action_rapide_commande(request, commande_id):
    """Action rapide depuis une notification (confirmer/annuler)"""
    commande = get_object_or_404(Commande, id=commande_id, offre__vendeur=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'confirmer':
            commande.statut = 'confirmee'
            commande.save()
            
            # Notification pour l'acheteur
            # Use NotificationService to create notification for buyer
            NotificationService.creer_notification(
                commande.acheteur,
                'commande_confirmee',
                '✅ Commande confirmée',
                f"Votre commande de {commande.quantite} kg de {commande.offre.produit.nom} a été confirmée par le vendeur.",
                lien=f'/marketplace/commandes/{commande.id}/'
            )
            messages.success(request, "✅ Commande confirmée avec succès !")
            
        elif action == 'annuler':
            commande.statut = 'annulee'
            commande.save()
            
            # Remettre le stock
            commande.offre.quantite += commande.quantite
            commande.offre.save()
            
            # Notification pour l'acheteur
            NotificationService.creer_notification(
                commande.acheteur,
                'commande_annulee',
                '❌ Commande annulée',
                f"Votre commande de {commande.quantite} kg de {commande.offre.produit.nom} a été annulée par le vendeur.",
                lien=f'/marketplace/commandes/{commande.id}/'
            )
            messages.warning(request, "⚠️ Commande annulée.")
    
    return redirect('mes_notifications')


@login_required
def marquer_toutes_lues(request):
    """Marquer toutes les notifications comme lues"""
    NotificationUtilisateur.objects.filter(utilisateur=request.user, lue=False).update(lue=True)
    messages.success(request, "✅ Toutes les notifications ont été marquées comme lues.")
    return redirect('mes_notifications')


@login_required
def supprimer_toutes_notifications(request):
    """Supprimer toutes les notifications"""
    if request.method == 'POST':
        count = NotificationUtilisateur.objects.filter(utilisateur=request.user).count()
        NotificationUtilisateur.objects.filter(utilisateur=request.user).delete()
        messages.success(request, f"✅ {count} notification(s) supprimée(s).")
    return redirect('mes_notifications')


@login_required
def mes_notifications(request):
    """
    Affiche toutes les notifications de l'utilisateur.
    Assure que seul l'utilisateur connecté peut voir ses propres notifications.
    """
    
    # 1. Récupération des notifications
    # Utilisation de select_related pour optimiser les requêtes (jointures)
    notifications = NotificationUtilisateur.objects.filter(
        utilisateur=request.user
    ).select_related(
        'commande', 
        'commande__offre', 
        'commande__offre__produit'
    ).order_by('-date_creation')
    
    # 2. Compter les notifications non lues
    nb_non_lues = notifications.filter(lue=False).count()
    
    # 3. Préparation du contexte
    context = {
        'notifications': notifications,
        'nb_non_lues': nb_non_lues
    }
    
    # 4. Rendu du template
    return render(request, 'marketplace/mes_notifications.html', context)
def creer_notification(destinataire, type_notif, titre, message, commande=None):
    # ... logique d'enregistrement
    pass


@login_required
def marquer_notification_lue(request, notif_id):
    """Marque une notification comme lue"""
    notification = get_object_or_404(NotificationUtilisateur, id=notif_id, utilisateur=request.user)
    
    if not notification.lue:
        notification.lue = True
        notification.save()
    
    # Rediriger vers la commande si elle existe
    if notification.commande:
        if notification.commande.acheteur == request.user:
            return redirect('detail_commande', commande_id=notification.commande.id)
        else:
            return redirect('gerer_commande', commande_id=notification.commande.id)
    
    return redirect('mes_notifications')


@login_required
def supprimer_notification(request, notif_id):
    """Supprime une notification"""
    if request.method == 'POST':
        notification = get_object_or_404(NotificationUtilisateur, id=notif_id, utilisateur=request.user)
        notification.delete()
        messages.success(request, "🗑️ Notification supprimée.")
    return redirect('mes_notifications')
def mes_commandes(request):
    """Affiche les commandes passées par l'acheteur"""
    commandes = Commande.objects.filter(
        acheteur=request.user
    ).select_related('offre__produit', 'offre__vendeur').order_by('-date_commande')
    
    return render(request, 'marketplace/mes_commandes.html', {'commandes': commandes})
