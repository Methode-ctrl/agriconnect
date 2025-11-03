from django.db import models
from users.models import User
from marketplace.models import OffreProduit

class Commande(models.Model):
    acheteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="commandes_transactions")
    vendeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ventes")
    offre = models.ForeignKey(OffreProduit, on_delete=models.CASCADE)
    quantite = models.FloatField()
    prix_total = models.DecimalField(max_digits=12, decimal_places=2)
    statut = models.CharField(max_length=50, default="en_attente")

class Paiement(models.Model):
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    mode = models.CharField(max_length=50, default="Mobile Money")
    statut = models.CharField(max_length=50, default="en_attente")
