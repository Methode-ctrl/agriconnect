from django.db import models
from users.models import User

class Evaluation(models.Model):
    evaluateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="evaluations_donnees")
    evalue = models.ForeignKey(User, on_delete=models.CASCADE, related_name="evaluations_recues")
    note = models.IntegerField()
    commentaire = models.TextField(blank=True)

class Badge(models.Model):
    titre = models.CharField(max_length=100)
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="badges")
