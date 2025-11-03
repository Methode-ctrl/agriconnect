from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.exceptions import ValidationError


User = get_user_model()

class Produit(models.Model):
    """Produits créés par les agriculteurs"""
    proprietaire = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="produits_agriculteur",
        help_text="Agriculteur propriétaire du produit",
        null=True,
        blank=True
    )
    nom = models.CharField(max_length=100, verbose_name="Nom du produit")
    variete = models.CharField(max_length=100, blank=True, verbose_name="Variété")
    quantite = models.FloatField(verbose_name="Quantité totale (kg)", help_text="Quantité en kilogrammes")
    prix = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Prix de référence par kg (BIF)")
    date_dispo = models.DateField(verbose_name="Date de disponibilité")
    localisation = models.CharField(max_length=255, verbose_name="Localisation")
    photo_produit = models.ImageField(upload_to="produits/", blank=True, null=True, verbose_name="Photo")
    date_creation = models.DateTimeField(auto_now_add=True)
    publie = models.BooleanField(default=False, verbose_name="Publié sur le marché")

    def __str__(self):
        return f"{self.nom} - {self.proprietaire.prenom if self.proprietaire else 'N/A'}"
    
    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-date_creation']

class OffreProduit(models.Model):
    """Offres spécifiques publiées par les vendeurs"""
    STATUT_CHOICES = [
        ('disponible', 'Disponible'),
        ('limitee', 'Quantité limitée'),
        ('ecoulee', 'Écoulée'),
        ('retiree', 'Retirée'),
    ]
    
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name="offres")
    vendeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="offres_vendeur")
    quantite = models.FloatField(verbose_name="Quantité disponible (kg)", help_text="Quantité en kilogrammes")
    prix = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Prix par kg (BIF)")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="disponible")
    date_publication = models.DateTimeField(auto_now_add=True)
    vues = models.PositiveIntegerField(default=0, verbose_name="Nombre de vues")

    def __str__(self):
        return f"Offre: {self.produit.nom} à {self.prix} BIF/kg par {self.vendeur.prenom}"
    
    class Meta:
        verbose_name = "Offre de produit"
        verbose_name_plural = "Offres de produits"
        ordering = ['-date_publication']

class DemandeProduit(models.Model):
    """Demandes d'achat publiées par les acheteurs"""
    acheteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="demandes_acheteur")
    produit = models.CharField(max_length=100, verbose_name="Produit recherché")
    variete = models.CharField(max_length=100, blank=True, verbose_name="Variété préférée")
    quantite = models.FloatField(verbose_name="Quantité souhaitée (kg)")
    prix_souhaite = models.DecimalField(
        max_digits=12, decimal_places=2, 
        null=True, blank=True, 
        verbose_name="Prix maximum souhaité (BIF/kg)"
    )
    localisation = models.CharField(max_length=255, blank=True, verbose_name="Localisation préférée")
    date_demande = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True, verbose_name="Demande active")

    def __str__(self):
        return f"Demande: {self.produit} ({self.quantite}kg) par {self.acheteur.prenom}"
    
    class Meta:
        verbose_name = "Demande de produit"
        verbose_name_plural = "Demandes de produits"
        ordering = ['-date_demande']

# ✅ UNE SEULE classe Commande corrigée
class Commande(models.Model):
    """Commandes passées par les acheteurs"""
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('en_preparation', 'En préparation'),
        ('en_livraison', 'En livraison'),
        ('livree', 'Livrée'),
        ('annulee', 'Annulée'),
    ]
    
    acheteur = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='commandes_acheteur'  # ✅ Corrigé
    )
    offre = models.ForeignKey(
        OffreProduit, 
        on_delete=models.CASCADE, 
        related_name='commandes_offre'
    )
    quantite = models.FloatField(verbose_name="Quantité commandée (kg)")
    prix_total = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Montant total (BIF)")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_commande = models.DateTimeField(auto_now_add=True)
    date_livraison_prevue = models.DateField(null=True, blank=True)
    date_livraison_reelle = models.DateField(null=True, blank=True)
    adresse_livraison = models.TextField(verbose_name="Adresse de livraison")
    notes = models.TextField(blank=True, verbose_name="Notes supplémentaires")
    
    def save(self, *args, **kwargs):
        # Calcul automatique du prix total
        if not self.prix_total and self.offre and self.quantite:
            self.prix_total = self.offre.prix * self.quantite
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Commande #{self.id} - {self.statut} - {self.prix_total} BIF"
    
    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ['-date_commande']

class Evaluation(models.Model):
    """Évaluations des commandes"""
    commande = models.OneToOneField(
        Commande, 
        on_delete=models.CASCADE, 
        related_name='evaluation'  # ✅ Corrigé
    )
    auteur = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='evaluations_auteur'  # ✅ Unique
    )
    note_qualite = models.IntegerField(choices=[(i, f"{i}/5") for i in range(1, 6)], verbose_name="Qualité produit")
    note_communication = models.IntegerField(choices=[(i, f"{i}/5") for i in range(1, 6)], verbose_name="Communication")
    note_livraison = models.IntegerField(choices=[(i, f"{i}/5") for i in range(1, 6)], verbose_name="Livraison")
    commentaire = models.TextField(blank=True, verbose_name="Commentaire")
    date_evaluation = models.DateTimeField(auto_now_add=True)
    
    @property
    def note_moyenne(self):
        return round((self.note_qualite + self.note_communication + self.note_livraison) / 3, 1)
    
    def __str__(self):
        return f"Évaluation {self.note_moyenne}/5 - Commande #{self.commande.id}"
    
    class Meta:
        verbose_name = "Évaluation"
        verbose_name_plural = "Évaluations"
        ordering = ['-date_evaluation']

class AlerteProduit(models.Model):
    """Alertes pour les acheteurs"""
    acheteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alertes_acheteur')
    nom_produit = models.CharField(max_length=100, verbose_name="Nom du produit")
    prix_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Prix maximum (BIF/kg)")
    quantite_min = models.FloatField(null=True, blank=True, verbose_name="Quantité minimum (kg)")
    localisation = models.CharField(max_length=255, blank=True, verbose_name="Localisation")
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Alerte: {self.nom_produit} pour {self.acheteur.prenom}"
    
    class Meta:
        verbose_name = "Alerte produit"
        verbose_name_plural = "Alertes produits"
        ordering = ['-date_creation']

class Negociation(models.Model):
    """Négociations entre acheteurs et vendeurs"""
    STATUT_CHOICES = [
        ('en_cours', 'En cours'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
        ('expiree', 'Expirée'),
    ]
    
    offre = models.ForeignKey(OffreProduit, on_delete=models.CASCADE, related_name='negociations_offre')
    acheteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='negociations_acheteur')
    vendeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='negociations_vendeur')
    prix_propose = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Prix proposé (BIF/kg)")
    quantite_souhaitee = models.FloatField(verbose_name="Quantité souhaitée (kg)")
    message = models.TextField(blank=True, verbose_name="Message de l'acheteur")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_cours')
    date_proposition = models.DateTimeField(auto_now_add=True)
    date_reponse = models.DateTimeField(null=True, blank=True)
    reponse_vendeur = models.TextField(blank=True, verbose_name="Réponse du vendeur")
    
    def __str__(self):
        return f"Négociation #{self.id} - {self.prix_propose} BIF/kg"
    
    class Meta:
        verbose_name = "Négociation"
        verbose_name_plural = "Négociations"
        ordering = ['-date_proposition']

class Favori(models.Model):
    """Produits favoris des acheteurs"""
    acheteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favoris_acheteur')
    offre = models.ForeignKey(OffreProduit, on_delete=models.CASCADE, related_name='favoris_offre')
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['acheteur', 'offre'], name='unique_favori_acheteur_offre')
        ]
        verbose_name = "Favori"
        verbose_name_plural = "Favoris"
        ordering = ['-date_ajout']
    
    def __str__(self):
        return f"Favori: {self.offre.produit.nom} - {self.acheteur.prenom}"

# Signal pour mise à jour automatique des stocks
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Commande)
def update_offre_stock(sender, instance, created, **kwargs):
    """Met à jour le stock de l'offre après création d'une commande"""
    if created and instance.statut == 'confirmee':
        instance.offre.quantite -= instance.quantite
        if instance.offre.quantite <= 0:
            instance.offre.statut = 'ecoulee'
        instance.offre.save()
class Notification(models.Model):
    """Notifications pour les utilisateurs"""
    TYPE_CHOICES = [
        ('nouvelle_commande', 'Nouvelle commande'),
        ('commande_confirmee', 'Commande confirmée'),
        ('commande_en_preparation', 'Commande en préparation'),
        ('commande_en_livraison', 'Commande en livraison'),
        ('commande_livree', 'Commande livrée'),
        ('commande_annulee', 'Commande annulée'),
        ('negociation', 'Négociation'),
        ('evaluation', 'Évaluation'),
        ('alerte', 'Alerte'),
    ]
    
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications_recues')
    type_notification = models.CharField(max_length=50, choices=TYPE_CHOICES)
    titre = models.CharField(max_length=255)
    message = models.TextField()
    commande = models.ForeignKey('Commande', on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    lue = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_lecture = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-date_creation']
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
    
    def __str__(self):
        return f"{self.type_notification} - {self.destinataire.prenom} - {'Lu' if self.lue else 'Non lu'}"        