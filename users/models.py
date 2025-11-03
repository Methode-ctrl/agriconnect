from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager


# =========================
# 🧩 GESTIONNAIRE D'UTILISATEURS PERSONNALISÉ
# =========================
class CustomUserManager(BaseUserManager):
    def create_user(self, email, nom, prenom, telephone, password=None, **extra_fields):
        if not email:
            raise ValueError("L'email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, nom=nom, prenom=prenom, telephone=telephone, **extra_fields)
        user.set_password(password)  # 🔐 Hashage automatique
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nom, prenom, telephone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, nom, prenom, telephone, password, **extra_fields)


# =========================
# 👤 UTILISATEUR PRINCIPAL
# =========================
class User(AbstractBaseUser, PermissionsMixin):
    ROLES = [
        ("agriculteur", "Agriculteur"),
        ("acheteur", "Acheteur"),
        ("cooperative", "Coopérative"),
        ("expert","expert"),
    ]

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    localisation = models.CharField(max_length=255, blank=True, null=True)
    role = models.CharField(max_length=50, choices=ROLES)
    photo_profil = models.ImageField(upload_to="photos_profil/", blank=True, null=True)
    date_inscription = models.DateTimeField(auto_now_add=True)

    # Champs requis par Django
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"  # Login avec email
    REQUIRED_FIELDS = ["nom", "prenom", "telephone"]

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.role})"


# =========================
# 🌾 AGRICULTEUR
# =========================
class Agriculteur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="agriculteur_profile")
    # cultures = models.TextField(help_text="Liste des cultures pratiquées (ex: maïs, riz, manioc)")
    superficie = models.DecimalField(max_digits=10, decimal_places=2, help_text="Superficie totale en hectares")
    production_annuelle = models.DecimalField(max_digits=12, decimal_places=2, help_text="Production annuelle estimée (tonnes)")

    def __str__(self):
        return f"Agriculteur : {self.user.prenom} {self.user.nom}"


# =========================
# 🛒 ACHETEUR
# =========================
class Acheteur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="acheteur_profile")
    type_activite = models.CharField(max_length=100)
    produits_recherches = models.TextField()
    budget = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"Acheteur : {self.user.prenom} {self.user.nom}"


# =========================
# 🏢 COOPÉRATIVE
# =========================
class Cooperative(models.Model):
    nom = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True, null=True)
    membres = models.ManyToManyField(User, related_name="cooperatives", blank=True)

    def __str__(self):
        return f"Coopérative : {self.nom}"
    


class Culture(models.Model):
    agriculteur = models.ForeignKey(
        Agriculteur, on_delete=models.CASCADE, related_name="cultures_list"
    )
    nom = models.CharField(max_length=100)
    superficie = models.DecimalField(max_digits=10, decimal_places=2, help_text="Superficie en hectares")
    date_semis = models.DateField()
    date_recolte = models.DateField(blank=True, null=True)
    rendement = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text="Production estimée (tonnes)")
    photo_champ = models.ImageField(upload_to="cultures_photos/", blank=True, null=True)

    def __str__(self):
        return f"{self.nom} ({self.agriculteur.user.nom})"

    @property
    def etat(self):
        """Renvoie l’état de la culture selon la date de récolte."""
        from datetime import date
        if not self.date_recolte:
            return "🌱 En cours"
        elif self.date_recolte <= date.today():
            return "🌾 Récoltée"
        return "🕓 En croissance"

