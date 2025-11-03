# marketplace/forms.py
from django import forms
from .models import Produit, OffreProduit

# ❌ NE PAS METTRE CETTE LIGNE : from .forms import ProduitForm, OffreProduitForm
# ✅ Les classes sont déjà définies dans ce fichier !

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        exclude = ('proprietaire', 'date_creation')
        labels = {
            'nom': 'Nom du produit',
            'variete': 'Variété',
            'quantite': 'Quantité (en kilogrammes)',
            'prix': 'Prix par kg (en BIF)',
            'date_dispo': 'Date de disponibilité',
            'localisation': 'Localisation',
            'photo_produit': 'Photo du produit'
        }
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Maïs, Riz, Haricot...'
            }),
            'variete': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Variété locale, hybride...'
            }),
            'quantite': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 10.5',
                'step': '0.1',
                'min': '0'
            }),
            'prix': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 150000',
                'min': '0'
            }),
            'date_dispo': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'localisation': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Bujumbura, Gitega...'
            }),
            'photo_produit': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            })
        }


class OffreProduitForm(forms.ModelForm):
    class Meta:
        model = OffreProduit
        exclude = ('vendeur', 'date_publication', 'statut')
        labels = {
            'quantite': 'Quantité à vendre (en tonnes)',
            'prix': 'Prix unitaire (en BIF)',
        }
        widgets = {
            'quantite': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 5.0',
                'step': '0.1',
                'min': '0'
            }),
            'prix': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 150000',
                'min': '0'
            })
        }

    produit = forms.ModelChoiceField(
        queryset=Produit.objects.none(),
        label="Sélectionner un produit à vendre",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['produit'].queryset = Produit.objects.filter(proprietaire=user)

