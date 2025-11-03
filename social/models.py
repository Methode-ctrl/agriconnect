from django.db import models
from django.conf import settings # Utilise settings.AUTH_USER_MODEL pour la référence à User
from django.utils import timezone

# L'utilisateur de base est référencé par settings.AUTH_USER_MODEL,
# que nous appellerons 'User' pour la clarté.

# ----------------------------------------------------------------------
# 1. Groupe (Correspond à la table 'groupe')
# ----------------------------------------------------------------------

class Groupe(models.Model):
    """Groupes de communication"""
    # Champs de base (dans la migration initiale 0001)
    nom = models.CharField(max_length=200, verbose_name="Nom du groupe")
    type = models.CharField(max_length=100, verbose_name="Type de groupe")
    
    # Ajouts de la migration 0002
    description = models.TextField(blank=True, verbose_name="Description")
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    photo_groupe = models.ImageField(upload_to="groupes/", blank=True, null=True)

    # Relations (clés étrangères)
    createur = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="groupes_crees",
        verbose_name="Créateur"
    )
    # Gère la table 'groupe_membres'
    membres = models.ManyToManyField(
        settings.AUTH_USER_MODEL, 
        related_name="groupes", 
        blank=True
    )
    
    class Meta:
        verbose_name = "Groupe"
        verbose_name_plural = "Groupes"
        ordering = ['-date_creation']
    
    def __str__(self):
        return self.nom

# ----------------------------------------------------------------------
# 2. Publication (Correspond à la table 'publication')
# ----------------------------------------------------------------------

class Publication(models.Model):
    """Publications dans le fil d'actualités"""
    TYPE_PUBLICATION = [
        ('conseil', '💡 Conseil'),
        ('question', '❓ Question'),
        ('alerte', '⚠️ Alerte Maladie'),
        ('partage', '📷 Partage'),
        ('reussite', '🎉 Réussite'),
    ]
    
    # Champs de base (dans la migration initiale 0001)
    contenu = models.TextField(verbose_name="Contenu")
    photo = models.ImageField(upload_to="publications/", blank=True, null=True, verbose_name="Photo")
    date = models.DateTimeField(auto_now_add=True)
    
    # Ajouts de la migration 0002
    titre = models.CharField(max_length=200, blank=True, verbose_name="Titre")
    type_publication = models.CharField(
        max_length=20,
        choices=TYPE_PUBLICATION,
        default='partage',
        verbose_name="Type"
    )
    modifiee = models.BooleanField(default=False)
    date_modification = models.DateTimeField(null=True, blank=True)
    
    # Relation (clé étrangère)
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name="publications",
        verbose_name="Auteur"
    )
    
    class Meta:
        verbose_name = "Publication"
        verbose_name_plural = "Publications"
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.auteur} - {self.titre if self.titre else self.date.strftime('%d/%m/%Y')}"

# ----------------------------------------------------------------------
# 3. Commentaire (Correspond à la table 'commentaire')
# ----------------------------------------------------------------------

class Commentaire(models.Model):
    """Commentaires sur les publications"""
    # Champs de base (dans la migration initiale 0001)
    texte = models.TextField(verbose_name="Commentaire")
    date = models.DateTimeField(auto_now_add=True)
    
    # Ajout de la migration 0002
    modifie = models.BooleanField(default=False)
    
    # Relations (clés étrangères)
    publication = models.ForeignKey(
        Publication,
        on_delete=models.CASCADE,
        related_name="commentaires",
        verbose_name="Publication"
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="commentaires",
        verbose_name="Auteur"
    )
    
    class Meta:
        verbose_name = "Commentaire"
        verbose_name_plural = "Commentaires"
        ordering = ['date']
    
    def __str__(self):
        return f"{self.auteur} sur {self.publication.id}"

# ----------------------------------------------------------------------
# 4. Reaction (Modèle ajouté dans la migration 0002)
# ----------------------------------------------------------------------

class Reaction(models.Model):
    """Réactions sur les publications (like, love, etc.)"""
    TYPE_REACTION = [
        ('like', "👍 J'aime"), 
        ('love', "❤️ J'adore"), 
        ('utile', '💡 Utile'), 
        ('bravo', '👏 Bravo'), 
        ('solidaire', '🤝 Solidaire'),
    ]
    
    type_reaction = models.CharField(
        max_length=20, 
        choices=TYPE_REACTION, 
        default='like'
    )
    date = models.DateTimeField(auto_now_add=True)
    
    # Relations (clés étrangères)
    publication = models.ForeignKey(
        Publication,
        on_delete=models.CASCADE,
        related_name="reactions"
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reactions"
    )
    
    class Meta:
        verbose_name = "Réaction"
        verbose_name_plural = "Réactions"
        # Contrainte pour empêcher un double vote
        unique_together = [('publication', 'auteur')] 
    
    def __str__(self):
        return f"{self.auteur} - {self.get_type_reaction_display()}"

# ----------------------------------------------------------------------
# 5. Conversation (Correspond à la table 'conversation')
# ----------------------------------------------------------------------

class Conversation(models.Model):
    """Conversation entre deux utilisateurs (introduite dans la migration 0003)"""
    date_creation = models.DateTimeField(auto_now_add=True)
    
    # Relations (clés étrangères)
    participant1 = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='conversations_initiees'
    )
    participant2 = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='conversations_recues'
    )
    
    class Meta:
        ordering = ['-date_creation']
        # Assure qu'il n'y a qu'une seule conversation pour la paire (p1, p2)
        unique_together = [('participant1', 'participant2')] 
    
    def __str__(self):
        return f"Conv: {self.participant1} - {self.participant2}"

# ----------------------------------------------------------------------
# 6. Message (Correspond à la table 'message')
# ----------------------------------------------------------------------

class Message(models.Model):
    """Messages privés ou de groupe"""
    # Champs de base (dans la migration initiale 0001)
    texte = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False) 
    
    # Suppression de 'destinataire' et 'fichier' dans la migration 0003
    # Champ 'fichier' a été supprimé
    # Le champ 'destinataire' a été remplacé par 'conversation' pour les MP
    
    # Relations (clés étrangères)
    expediteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="messages_envoyes"
    )
    # Pour les messages privés (Ajouté dans la migration 0003)
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True
    )
    # Pour les messages de groupe (Modifié dans la migration 0003)
    groupe = models.ForeignKey(
        Groupe,
        on_delete=models.CASCADE,
        related_name="messages_de_groupe", # Related name mis à jour
        null=True,
        blank=True
    )
    
    class Meta:
        # L'option 'ordering' a été retirée dans la migration 0003. On pourrait la restaurer:
        # ordering = ['date']
        pass
    
    def __str__(self):
        if self.groupe:
            return f"{self.expediteur} dans {self.groupe.nom}"
        if self.conversation:
            return f"Conv #{self.conversation.id}: {self.expediteur}"
        return f"Message orphelin par {self.expediteur}" 

# ----------------------------------------------------------------------
# 7. Appel (Correspond à la table 'appel')
# ----------------------------------------------------------------------

class Appel(models.Model):
    """Appels audio/vidéo"""
    TYPE_CHOICES = [('audio', 'Audio'), ('video', 'Vidéo')]
    STATUT_CHOICES = [
        ('en_cours', 'En cours'), 
        ('termine', 'Terminé'), 
        ('rate', 'Raté'), 
        ('refuse', 'Refusé') # Ajouté dans la migration 0002
    ]
    
    # Champs de base (dans la migration initiale 0001)
    type_appel = models.CharField(max_length=10, choices=TYPE_CHOICES)
    date_debut = models.DateTimeField(auto_now_add=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default="en_cours")
    
    # Ajout de la migration 0002
    duree = models.IntegerField(null=True, blank=True, verbose_name="Durée (secondes)")
    
    # Relations (clés étrangères)
    appelant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appels_emis"
    )
    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appels_recus",
        null=True,
        blank=True
    )
    groupe = models.ForeignKey(
        Groupe,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    
    class Meta:
        verbose_name = "Appel"
        verbose_name_plural = "Appels"
        ordering = ['-date_debut']
    
    def __str__(self):
        if self.groupe:
            return f"Appel {self.type_appel} - {self.groupe.nom}"
        return f"Appel {self.type_appel} - {self.appelant} → {self.destinataire}"