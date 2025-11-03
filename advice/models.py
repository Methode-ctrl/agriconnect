from django.db import models
from users.models import User

class ArticleTechnique(models.Model):
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    type = models.CharField(max_length=50, blank=True)
    culture = models.CharField(max_length=100, blank=True)

class Question(models.Model):
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    texte = models.TextField()
    photo = models.ImageField(upload_to="questions/", blank=True, null=True)

class Reponse(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="reponses")
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    texte = models.TextField()
    
