# weather/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

class PrevisionMeteo(models.Model):
    commune = models.CharField(max_length=100, verbose_name="Commune")
    date = models.DateField(verbose_name="Date de prévision")
    temperature = models.FloatField(verbose_name="Température (°C)")
    temperature_min = models.FloatField(null=True, blank=True, verbose_name="Température min (°C)")
    temperature_max = models.FloatField(null=True, blank=True, verbose_name="Température max (°C)")
    pluie = models.FloatField(verbose_name="Précipitations (mm)")
    humidite = models.FloatField(verbose_name="Humidité (%)")
    vent = models.FloatField(null=True, blank=True, verbose_name="Vitesse du vent (km/h)")
    conditions = models.CharField(max_length=100, blank=True, verbose_name="Conditions générales")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Prévision météo"
        verbose_name_plural = "Prévisions météo"
        ordering = ['date', 'commune']
        unique_together = ['commune', 'date']
    
    def __str__(self):
        return f"{self.commune} - {self.date}"
    
    @property
    def est_favorable_semis(self):
        """Vérifie si les conditions sont favorables pour les semis"""
        return (
            self.pluie >= 5 and self.pluie <= 50 and
            self.temperature >= 15 and self.temperature <= 30 and
            self.humidite >= 60 and self.humidite <= 85
        )
    
    @property
    def risque_secheresse(self):
        """Détecte un risque de sécheresse"""
        return self.pluie < 2 and self.humidite < 40
    
    @property
    def risque_inondation(self):
        """Détecte un risque d'inondation"""
        return self.pluie > 80


class AlerteMeteo(models.Model):
    TYPE_ALERTE = [
        ('secheresse', '☀️ Sécheresse'),
        ('forte_pluie', '🌧️ Forte pluie'),
        ('inondation', '🌊 Inondation'),
        ('gel', '❄️ Gel'),
        ('canicule', '🔥 Canicule'),
        ('vent_fort', '💨 Vent fort'),
        ('orage', '⛈️ Orage'),
        ('favorable', '✅ Conditions favorables'),
    ]
    
    SEVERITE = [
        ('info', 'Information'),
        ('attention', 'Attention'),
        ('danger', 'Danger'),
    ]
    
    type_alerte = models.CharField(max_length=50, choices=TYPE_ALERTE, verbose_name="Type d'alerte")
    severite = models.CharField(max_length=20, choices=SEVERITE, default='info', verbose_name="Sévérité")
    commune = models.CharField(max_length=100, verbose_name="Commune concernée")
    message = models.TextField(verbose_name="Message de l'alerte")
    recommandations = models.TextField(blank=True, verbose_name="Recommandations")
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin")
    active = models.BooleanField(default=True, verbose_name="Alerte active")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Alerte météo"
        verbose_name_plural = "Alertes météo"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.get_type_alerte_display()} - {self.commune}"
    
    def est_active(self):
        """Vérifie si l'alerte est encore active"""
        aujourd_hui = timezone.now().date()
        return self.active and self.date_debut <= aujourd_hui <= self.date_fin


class NotificationUtilisateur(models.Model):
    TYPE_NOTIFICATION = [
        ('meteo', '🌦️ Météo'),
        ('culture', '🌱 Culture'),
        ('marche', '🛒 Marché'),
        ('commande', '📦 Commande'),
        ('negociation', '💬 Négociation'),
        ('alerte', '⚠️ Alerte'),
    ]
    
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    type_notification = models.CharField(max_length=50, choices=TYPE_NOTIFICATION)
    titre = models.CharField(max_length=200, verbose_name="Titre")
    message = models.TextField(verbose_name="Message")
    lien = models.CharField(max_length=255, blank=True, verbose_name="Lien vers la page concernée")
    lue = models.BooleanField(default=False, verbose_name="Notification lue")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_lecture = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.utilisateur.prenom} - {self.titre}"
    
    def marquer_comme_lue(self):
        """Marque la notification comme lue"""
        if not self.lue:
            self.lue = True
            self.date_lecture = timezone.now()
            self.save()


class PreferenceNotification(models.Model):
    """Préférences de notification de l'utilisateur"""
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='preferences_notification'
    )
    
    # Préférences météo
    alertes_meteo = models.BooleanField(default=True, verbose_name="Recevoir les alertes météo")
    previsions_quotidiennes = models.BooleanField(default=True, verbose_name="Prévisions quotidiennes")
    conseils_semis = models.BooleanField(default=True, verbose_name="Conseils de semis")
    
    # Préférences cultures
    rappels_recolte = models.BooleanField(default=True, verbose_name="Rappels de récolte")
    alertes_maladies = models.BooleanField(default=True, verbose_name="Alertes maladies")
    
    # Préférences marché
    nouvelles_offres = models.BooleanField(default=True, verbose_name="Nouvelles offres")
    alertes_prix = models.BooleanField(default=True, verbose_name="Alertes de prix")
    
    # Canaux de notification
    email = models.BooleanField(default=True, verbose_name="Notifications par email")
    sms = models.BooleanField(default=False, verbose_name="Notifications par SMS")
    push = models.BooleanField(default=True, verbose_name="Notifications push")
    
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Préférence de notification"
        verbose_name_plural = "Préférences de notifications"
    
    def __str__(self):
        return f"Préférences de {self.utilisateur.prenom}"