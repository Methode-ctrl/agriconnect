from django.db import models
from users.models import User

class AnnonceEntraide(models.Model):
    TYPE_CHOICES = [
        ('equipement', 'Prêt/Location d’équipement'),
        ('main_oeuvre', 'Échange de main-d’œuvre'),
        ('transport', 'Partage de transport'),
        ('semence', 'Échange de semences'),
    ]
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    description = models.TextField()
    localisation = models.CharField(max_length=255)
    statut = models.CharField(max_length=50, default="actif")
    createur = models.ForeignKey(User, on_delete=models.CASCADE)

class Evenement(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    lieu = models.CharField(max_length=255)
    organisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    participants = models.ManyToManyField(User, related_name="evenements")
