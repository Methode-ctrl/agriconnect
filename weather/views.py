# weather/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
# Assurez-vous que toutes vos importations sont là
from .models import PrevisionMeteo, AlerteMeteo, NotificationUtilisateur, PreferenceNotification
from .services import NotificationService

@login_required
def mes_notifications(request):
    """Liste des notifications de l'utilisateur"""
    
    # ÉTAPE 1 : Définir le QuerySet de base SANS SLICE
    base_queryset = NotificationUtilisateur.objects.filter(
        utilisateur=request.user
    )
    
    # ÉTAPE 2 : Calculer les non lues (FAIT SUR LE QUERYSET DE BASE COMPLET)
    nb_non_lues = base_queryset.filter(lue=False).count()
    
    # ÉTAPE 3 : Appliquer le tri et la limite (SLICING) SEULEMENT à la liste affichée
    notifications_affiches = base_queryset.order_by('-date_creation')[:50]  # Limiter à 50 dernières
    
    # Assurez-vous que la variable 'nb_notifications_non_lues' est aussi disponible
    # pour le template de base (dashboard_base.html) si nécessaire.
    
    return render(request, 'weather/mes_notifications.html', {
        'notifications': notifications_affiches,  # Utiliser la liste limitée
        'nb_non_lues': nb_non_lues,               # Utiliser le compte exact
        # Ceci est souvent utilisé pour le badge dans la barre latérale du base.html
        'nb_notifications_non_lues': nb_non_lues, 
    })


# --- Les autres vues sont correctes, je les laisse intactes pour référence ---

@login_required
def marquer_notification_lue(request, notification_id):
    """Marque une notification comme lue"""
    
    notification = get_object_or_404(
        NotificationUtilisateur,
        id=notification_id,
        utilisateur=request.user
    )
    
    # Assurez-vous que cette méthode existe sur votre modèle
    notification.marquer_comme_lue() 
    
    # Rediriger vers le lien si présent
    if notification.lien:
        return redirect(notification.lien)
    
    return redirect('mes_notifications')


@login_required
def marquer_toutes_lues(request):
    """Marque toutes les notifications comme lues"""
    
    NotificationUtilisateur.objects.filter(
        utilisateur=request.user,
        lue=False
    ).update(lue=True, date_lecture=timezone.now())
    
    messages.success(request, "✅ Toutes les notifications ont été marquées comme lues")
    return redirect('mes_notifications')


@login_required
def preferences_notifications(request):
    """Gérer les préférences de notifications"""
    
    prefs, created = PreferenceNotification.objects.get_or_create(
        utilisateur=request.user
    )
    
    if request.method == 'POST':
        # Météo
        prefs.alertes_meteo = request.POST.get('alertes_meteo') == 'on'
        prefs.previsions_quotidiennes = request.POST.get('previsions_quotidiennes') == 'on'
        prefs.conseils_semis = request.POST.get('conseils_semis') == 'on'
        
        # Cultures
        prefs.rappels_recolte = request.POST.get('rappels_recolte') == 'on'
        prefs.alertes_maladies = request.POST.get('alertes_maladies') == 'on'
        
        # Marché
        prefs.nouvelles_offres = request.POST.get('nouvelles_offres') == 'on'
        prefs.alertes_prix = request.POST.get('alertes_prix') == 'on'
        
        # Canaux
        prefs.email = request.POST.get('email') == 'on'
        prefs.sms = request.POST.get('sms') == 'on'
        prefs.push = request.POST.get('push') == 'on'
        
        prefs.save()
        
        messages.success(request, "✅ Préférences enregistrées avec succès")
        return redirect('preferences_notifications')
    
    return render(request, 'weather/preferences_notifications.html', {
        'prefs': prefs
    })


@login_required
def alertes_meteo(request):
    """Affiche les alertes météo actives"""
    
    aujourd_hui = timezone.now().date()
    
    # Filtrer par localisation de l'utilisateur si disponible
    alertes = AlerteMeteo.objects.filter(
        active=True,
        date_debut__lte=aujourd_hui,
        date_fin__gte=aujourd_hui
    )
    
    if request.user.localisation:
        alertes = alertes.filter(commune__icontains=request.user.localisation)
    
    return render(request, 'weather/alertes_meteo.html', {
        'alertes': alertes
    })


@login_required
def previsions_meteo(request):
    """Affiche les prévisions météo"""
    
    aujourd_hui = timezone.now().date()
    dans_7_jours = aujourd_hui + timedelta(days=7)
    
    # Filtrer par localisation
    previsions = PrevisionMeteo.objects.filter(
        date__gte=aujourd_hui,
        date__lte=dans_7_jours
    )
    
    if request.user.localisation:
        previsions = previsions.filter(commune__icontains=request.user.localisation)
    
    previsions = previsions.order_by('date')
    
    return render(request, 'weather/previsions_meteo.html', {
        'previsions': previsions
    })


# Vue pour tester le système de notifications (à supprimer en production)
@login_required
def tester_notifications(request):
    """Vue de test pour générer des notifications"""
    
    if request.method == 'POST':
        # Exécuter les vérifications
        NotificationService.executer_verification_quotidienne()
        
        messages.success(request, "✅ Notifications générées avec succès")
        return redirect('mes_notifications')
    
    return render(request, 'weather/tester_notifications.html')