# marketplace/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Produits
    path("produits/mes/", views.mes_produits, name="mes_produits"),
    path("produits/<int:produit_id>/modifier/", views.modifier_produit, name="modifier_produit"),
    path("produits/<int:produit_id>/supprimer/", views.supprimer_produit, name="supprimer_produit"),
    
    # Publication d'offre
    path("offres/publier/", views.publier_offre, name="publier_offre"),
    path("produits/<int:produit_id>/publier/", views.publier_produit, name="publier_produit"),

    # Gestion des offres
    path("offres/<int:offre_id>/modifier/", views.modifier_offre, name="modifier_offre"),
    path("offres/<int:offre_id>/supprimer/", views.supprimer_offre, name="supprimer_offre"),

    # Marché public
    path("marche/", views.liste_produits, name="marche_public"),

     path("recherche/", views.recherche_avancee, name="recherche_avancee"),
    
    # Alertes
    path("alertes/", views.mes_alertes, name="mes_alertes"),
    path("alertes/creer/", views.creer_alerte, name="creer_alerte"),
    path("alertes/<int:alerte_id>/supprimer/", views.supprimer_alerte, name="supprimer_alerte"),
    
    # Commandes
    
    path("commandes/<int:commande_id>/", views.detail_commande, name="detail_commande"),
    path("commandes/passer/<int:offre_id>/", views.passer_commande, name="passer_commande"),
    
    path("commandes/mes-commandes/", views.mes_commandes, name="mes_commandes"),
    path("commandes/recues/", views.commandes_recues, name="commandes_recues"),
    path("commandes/gerer/<int:commande_id>/", views.gerer_commande, name="gerer_commande"),
    path("commandes/annuler/<int:commande_id>/", views.annuler_commande, name="annuler_commande"),
    
    # Évaluations
    path("evaluations/", views.mes_evaluations, name="mes_evaluations"),
    path("evaluations/creer/<int:commande_id>/", views.creer_evaluation, name="creer_evaluation"),
    
    # Négociations
    path("negociations/", views.mes_negociations, name="mes_negociations"),
    path("negociations/proposer/<int:offre_id>/", views.proposer_negociation, name="proposer_negociation"),
    path("negociations/<int:nego_id>/repondre/", views.repondre_negociation, name="repondre_negociation"),
    
    # Favoris
    path("favoris/", views.mes_favoris, name="mes_favoris"),
    path("favoris/ajouter/<int:offre_id>/", views.ajouter_favori, name="ajouter_favori"),
    path("favoris/retirer/<int:offre_id>/", views.retirer_favori, name="retirer_favori"),
    
    # Statistiques
    path("statistiques/", views.statistiques_achats, name="statistiques_achats"),
     path("notifications/", views.mes_notifications, name="mes_notifications"),
    path("notifications/<int:notif_id>/lue/", views.marquer_notification_lue, name="marquer_notification_lue"),
    path("notifications/<int:notif_id>/supprimer/", views.supprimer_notification, name="supprimer_notification"),
    path("notifications/toutes-lues/", views.marquer_toutes_lues, name="marquer_toutes_lues"),
    path("notifications/supprimer-toutes/", views.supprimer_toutes_notifications, name="supprimer_toutes_notifications"),
    path("notifications/action-rapide/<int:commande_id>/", views.action_rapide_commande, name="action_rapide_commande"),
]

