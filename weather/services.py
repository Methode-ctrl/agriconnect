# weather/services.py
from django.utils import timezone
from datetime import timedelta
from .models import PrevisionMeteo, AlerteMeteo, NotificationUtilisateur, PreferenceNotification

class NotificationService:
    """Service pour gérer les notifications intelligentes"""
    
    @staticmethod
    def creer_notification(utilisateur, type_notif, titre, message, lien=''):
        """Crée une notification pour un utilisateur"""
        try:
            # Vérifier les préférences de l'utilisateur
            prefs = PreferenceNotification.objects.get_or_create(utilisateur=utilisateur)[0]
            
            # Créer la notification
            notification = NotificationUtilisateur.objects.create(
                utilisateur=utilisateur,
                type_notification=type_notif,
                titre=titre,
                message=message,
                lien=lien
            )
            
            return notification
        except Exception as e:
            print(f"Erreur création notification: {e}")
            return None
    
    @staticmethod
    def generer_alertes_meteo():
        """Génère automatiquement les alertes météo basées sur les prévisions"""
        aujourd_hui = timezone.now().date()
        prochains_jours = aujourd_hui + timedelta(days=7)
        
        # Récupérer les prévisions des 7 prochains jours
        previsions = PrevisionMeteo.objects.filter(
            date__gte=aujourd_hui,
            date__lte=prochains_jours
        )
        
        alertes_creees = []
        
        for prevision in previsions:
            # Alerte sécheresse
            if prevision.risque_secheresse:
                alerte = AlerteMeteo.objects.create(
                    type_alerte='secheresse',
                    severite='attention',
                    commune=prevision.commune,
                    message=f"Risque de sécheresse détecté à {prevision.commune}",
                    recommandations="Prévoir l'irrigation. Éviter les semis.",
                    date_debut=prevision.date,
                    date_fin=prevision.date + timedelta(days=3)
                )
                alertes_creees.append(alerte)
            
            # Alerte inondation
            if prevision.risque_inondation:
                alerte = AlerteMeteo.objects.create(
                    type_alerte='forte_pluie',
                    severite='danger',
                    commune=prevision.commune,
                    message=f"Forte pluie prévue à {prevision.commune} ({prevision.pluie}mm)",
                    recommandations="Préparer le drainage. Protéger les cultures sensibles.",
                    date_debut=prevision.date,
                    date_fin=prevision.date + timedelta(days=1)
                )
                alertes_creees.append(alerte)
            
            # Conditions favorables
            if prevision.est_favorable_semis:
                alerte = AlerteMeteo.objects.create(
                    type_alerte='favorable',
                    severite='info',
                    commune=prevision.commune,
                    message=f"Conditions idéales pour les semis à {prevision.commune}",
                    recommandations="Profitez de cette période pour semer vos cultures.",
                    date_debut=prevision.date,
                    date_fin=prevision.date + timedelta(days=2)
                )
                alertes_creees.append(alerte)
            
            # Canicule
            if prevision.temperature_max and prevision.temperature_max > 35:
                alerte = AlerteMeteo.objects.create(
                    type_alerte='canicule',
                    severite='attention',
                    commune=prevision.commune,
                    message=f"Températures élevées à {prevision.commune} ({prevision.temperature_max}°C)",
                    recommandations="Augmenter l'irrigation. Protéger les cultures sensibles à la chaleur.",
                    date_debut=prevision.date,
                    date_fin=prevision.date + timedelta(days=1)
                )
                alertes_creees.append(alerte)
        
        return alertes_creees
    
    @staticmethod
    def notifier_agriculteurs_meteo():
        """Notifie tous les agriculteurs des alertes météo pour leur région"""
        from users.models import User
        
        agriculteurs = User.objects.filter(role='agriculteur')
        alertes_actives = AlerteMeteo.objects.filter(active=True)
        
        for agriculteur in agriculteurs:
            # Filtrer les alertes pour la localisation de l'agriculteur
            if agriculteur.localisation:
                alertes_locales = alertes_actives.filter(
                    commune__icontains=agriculteur.localisation
                )
                
                for alerte in alertes_locales:
                    # Vérifier si l'utilisateur n'a pas déjà cette notification
                    existe = NotificationUtilisateur.objects.filter(
                        utilisateur=agriculteur,
                        titre__contains=alerte.commune,
                        date_creation__gte=timezone.now() - timedelta(hours=24)
                    ).exists()
                    
                    if not existe:
                        NotificationService.creer_notification(
                            utilisateur=agriculteur,
                            type_notif='alerte',
                            titre=f"⚠️ {alerte.get_type_alerte_display()} - {alerte.commune}",
                            message=f"{alerte.message}\n\n{alerte.recommandations}",
                            lien='/weather/alertes/'
                        )
    
    @staticmethod
    def verifier_cycles_culturaux():
        """Vérifie les cycles culturaux et envoie des rappels"""
        from users.models import Culture, User
        from django.apps import apps
        
        try:
            Culture = apps.get_model('users', 'Culture')
        except:
            return []
        
        aujourd_hui = timezone.now().date()
        notifications = []
        
        # Récupérer toutes les cultures
        cultures = Culture.objects.all().select_related('agriculteur__user')
        
        for culture in cultures:
            # Rappel de récolte (7 jours avant)
            if culture.date_recolte:
                jours_avant_recolte = (culture.date_recolte - aujourd_hui).days
                
                if jours_avant_recolte == 7:
                    notif = NotificationService.creer_notification(
                        utilisateur=culture.agriculteur.user,
                        type_notif='culture',
                        titre=f"🌾 Récolte prochaine : {culture.nom}",
                        message=f"La récolte de votre culture {culture.nom} est prévue dans 7 jours ({culture.date_recolte}). Préparez le matériel nécessaire.",
                        lien='/users/gestion-cultures/'
                    )
                    notifications.append(notif)
                
                elif jours_avant_recolte == 1:
                    notif = NotificationService.creer_notification(
                        utilisateur=culture.agriculteur.user,
                        type_notif='culture',
                        titre=f"🌾 Récolte demain : {culture.nom}",
                        message=f"Rappel : La récolte de {culture.nom} est prévue demain. Vérifiez la météo.",
                        lien='/users/gestion-cultures/'
                    )
                    notifications.append(notif)
            
            # Vérifier les conditions météo pour la culture
            if culture.agriculteur.user.localisation:
                previsions = PrevisionMeteo.objects.filter(
                    commune__icontains=culture.agriculteur.user.localisation,
                    date=aujourd_hui
                ).first()
                
                if previsions:
                    # Alerte si mauvaises conditions
                    if previsions.risque_secheresse:
                        notif = NotificationService.creer_notification(
                            utilisateur=culture.agriculteur.user,
                            type_notif='culture',
                            titre=f"☀️ Risque de sécheresse pour {culture.nom}",
                            message="Conditions sèches détectées. Pensez à irriguer vos cultures.",
                            lien='/users/gestion-cultures/'
                        )
                        notifications.append(notif)
                    
                    # Conseil si bonnes conditions
                    if previsions.est_favorable_semis:
                        notif = NotificationService.creer_notification(
                            utilisateur=culture.agriculteur.user,
                            type_notif='culture',
                            titre="✅ Conditions idéales pour les semis",
                            message="La météo est favorable aujourd'hui. C'est le moment idéal pour de nouveaux semis.",
                            lien='/users/gestion-cultures/'
                        )
                        notifications.append(notif)
        
        return notifications
    
    @staticmethod
    def executer_verification_quotidienne():
        """Fonction à exécuter quotidiennement (via cron ou task scheduler)"""
        # Générer les alertes météo
        NotificationService.generer_alertes_meteo()
        
        # Notifier les agriculteurs
        NotificationService.notifier_agriculteurs_meteo()
        
        # Vérifier les cycles culturaux
        NotificationService.verifier_cycles_culturaux()
        
        print(f"✅ Vérifications quotidiennes exécutées le {timezone.now()}")