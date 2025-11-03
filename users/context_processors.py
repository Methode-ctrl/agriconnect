# users/context_processors.py
def notifications_count(request):
    """Ajoute le nombre de notifications non lues au contexte global"""
    if request.user.is_authenticated:
        try:
            from django.apps import apps
            NotificationUtilisateur = apps.get_model('weather', 'NotificationUtilisateur')
            nb_notifications = NotificationUtilisateur.objects.filter(
                utilisateur=request.user,
                lue=False
            ).count()
        except:
            nb_notifications = 0
        
        return {
            'nb_notifications_non_lues': nb_notifications
        }
    return {
        'nb_notifications_non_lues': 0
    }