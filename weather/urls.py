# weather/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Notifications
    path('notifications/', views.mes_notifications, name='mes_notifications'),
    path('notifications/<int:notification_id>/lire/', views.marquer_notification_lue, name='marquer_notification_lue'),
    path('notifications/marquer-toutes-lues/', views.marquer_toutes_lues, name='marquer_toutes_lues'),
    path('notifications/preferences/', views.preferences_notifications, name='preferences_notifications'),
    
    # Alertes et prévisions météo
    path('alertes/', views.alertes_meteo, name='alertes_meteo'),
    path('previsions/', views.previsions_meteo, name='previsions_meteo'),
    
    # Test (à supprimer en production)
    path('test/notifications/', views.tester_notifications, name='tester_notifications'),
]