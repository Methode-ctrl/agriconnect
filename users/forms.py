from django import forms
from .models import User, Agriculteur, Acheteur, Cooperative
from users.models import Culture
from .models import User


# ✅ Formulaire d'inscription utilisateur
class RegisterForm(forms.ModelForm):
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Confirmer le mot de passe"
        }),
        label="Confirmer le mot de passe"
    )

    class Meta:
        model = User
        fields = ["nom", "prenom", "telephone", "email", "localisation", "role", "photo_profil", "password"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nom"}),
            "prenom": forms.TextInput(attrs={"class": "form-control", "placeholder": "Prénom"}),
            "telephone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Téléphone"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Adresse email"}),
            "localisation": forms.TextInput(attrs={"class": "form-control", "placeholder": "Localisation"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "photo_profil": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "password": forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Mot de passe"}),
        }


# ✅ Formulaire de connexion
class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Adresse email"
        }),
        label="Email"
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Mot de passe"
        }),
        label="Mot de passe"
    )


# ✅ Formulaire Agriculteur
class AgriculteurForm(forms.ModelForm):
    class Meta:
        model = Agriculteur
        fields = ["superficie", "production_annuelle"]
        widgets = {
            "superficie": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Superficie (ha)"}),
            "production_annuelle": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Production annuelle (tonnes)"}),
        }


# ✅ Formulaire Acheteur
class AcheteurForm(forms.ModelForm):
    class Meta:
        model = Acheteur
        fields = ["type_activite", "produits_recherches", "budget"]
        widgets = {
            "type_activite": forms.TextInput(attrs={"class": "form-control", "placeholder": "Type d'activité"}),
            "produits_recherches": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Produits recherchés"}),
            "budget": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Budget estimé"}),
        }


# ✅ Formulaire Culture
class CultureForm(forms.ModelForm):
    class Meta:
        model = Culture
        fields = ["nom", "superficie", "date_semis", "date_recolte", "rendement", "photo_champ"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nom de la culture"}),
            "superficie": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Superficie (ha)"}),
            "date_semis": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "date_recolte": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "rendement": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Rendement (tonnes/ha)"}),
            "photo_champ": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }





class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["prenom", "nom", "email", "telephone", "localisation", "photo_profil"]
        widgets = {
            "prenom": forms.TextInput(attrs={"class": "form-control"}),
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telephone": forms.TextInput(attrs={"class": "form-control"}),
            "localisation": forms.TextInput(attrs={"class": "form-control"}),
        }
