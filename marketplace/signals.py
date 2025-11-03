# marketplace/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import OffreProduit, AlerteProduit
from django.apps import apps

@receiver(post_save, sender=OffreProduit)
def notifier_alertes_correspondantes(sender, instance, created, **kwargs):
    """
    Quand une nouvelle offre est créée, notifie tous les acheteurs 
    qui ont une alerte correspondante
    """
    if not created:
        return  # Ne notifier que pour les nouvelles offres
    
    # Importer le modèle de notification
    try:
        NotificationUtilisateur = apps.get_model('weather', 'NotificationUtilisateur')
    except:
        return
    
    # Récupérer toutes les alertes actives
    alertes = AlerteProduit.objects.filter(active=True)
    
    for alerte in alertes:
        doit_notifier = False
        
        # Vérifier si le produit correspond au nom recherché
        if alerte.nom_produit.lower() in instance.produit.nom.lower():
            doit_notifier = True
        
        # Vérifier le prix maximum
        if alerte.prix_max and instance.prix > alerte.prix_max:
            doit_notifier = False
        
        # Vérifier la quantité minimum
        if alerte.quantite_min and instance.quantite < alerte.quantite_min:
            doit_notifier = False
        
        # Vérifier la localisation
        if alerte.localisation and alerte.localisation.strip():
            if alerte.localisation.lower() not in instance.produit.localisation.lower():
                doit_notifier = False
        
        # Créer la notification si tous les critères sont remplis
        if doit_notifier:
            NotificationUtilisateur.objects.create(
                utilisateur=alerte.acheteur,
                type_notification='marche',
                titre=f"🛒 Nouvelle offre : {instance.produit.nom}",
                message=f"""
Une nouvelle offre correspond à votre alerte !

📦 Produit : {instance.produit.nom}
💰 Prix : {instance.prix} BIF/kg
📊 Quantité disponible : {instance.quantite} kg
📍 Localisation : {instance.produit.localisation}
👨‍🌾 Vendeur : {instance.vendeur.prenom} {instance.vendeur.nom}

Cette offre correspond à vos critères de recherche.
                """.strip(),
                lien=f'/marketplace/marche/'
            )
            
            print(f"✅ Notification envoyée à {alerte.acheteur.prenom} pour {instance.produit.nom}")