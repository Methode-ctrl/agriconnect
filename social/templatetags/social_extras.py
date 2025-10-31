# social/templatetags/social_extras.py (CORRIGÉ)

import os
from django import template
# Importez le type de champ pour vérifier (optionnel mais plus robuste)
from django.db.models.fields.files import FieldFile

register = template.Library()

@register.filter
def basename(value):
    """
    Retourne le nom de base d'un chemin de fichier.
    Gère le cas où le champ est vide (stocké comme une chaîne vide).
    """
    # 1. Vérifie si la valeur est non-nulle et non vide.
    if value:
        # 2. Vérifie si c'est un FieldFile (un fichier réellement stocké)
        # OU si ce n'est pas une chaîne (pour couvrir le cas général)
        if isinstance(value, FieldFile) and value.name:
            path = value.name
            return os.path.basename(path)
        
        # 3. Si ce n'est PAS un FieldFile mais une simple chaîne (ex: un path complet déjà en str)
        # Nous pouvons l'utiliser directement.
        if isinstance(value, str):
            return os.path.basename(value)
            
    # Retourne une chaîne vide si le champ était vide, Null, ou non valide.
    return ''