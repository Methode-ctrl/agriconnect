# social/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Groupes
    path('groupes/', views.mes_groupes, name='mes_groupes'),
    path('groupes/creer/', views.creer_groupe, name='creer_groupe'),
    path('groupes/<int:groupe_id>/', views.detail_groupe, name='detail_groupe'),
    path('groupes/<int:groupe_id>/rejoindre/', views.rejoindre_groupe, name='rejoindre_groupe'),
    path('groupes/<int:groupe_id>/quitter/', views.quitter_groupe, name='quitter_groupe'),
    path('groupes/<int:groupe_id>/ajouter-membre/', views.ajouter_membre, name='ajouter_membre'),
    
    # Publications et actualités
    path('actualites/', views.actualites_agriculteur, name='actualites_agriculteur'),
    path('publier/', views.publier, name='publier_publication'),
    path('publications/<int:publication_id>/', views.detail_publication, name='detail_publication'),
    path('publications/<int:publication_id>/commenter/', views.commenter, name='commenter'),
    path('publications/<int:publication_id>/reagir/', views.reagir, name='reagir'),
    path('publications/<int:publication_id>/supprimer-reaction/', views.supprimer_reaction, name='supprimer_reaction'),
    path('publications/<int:publication_id>/supprimer/', views.supprimer_publication, name='supprimer_publication'),
    
    # Messagerie
    path('messagerie/', views.liste_conversations, name='liste_conversations'),
    path('chat/<int:user_id>/', views.chat_prive, name='chat_prive'),
    
    # Conversations privées
    path('messagerie/', views.liste_conversations, name='liste_conversations'),
    path('chat/<int:user_id>/', views.chat_prive, name='chat_prive'),
    
    # Appels privés
    path('appel/audio/<int:user_id>/', views.appel_audio, name='appel_audio'),
    path('appel/video/<int:user_id>/', views.appel_video, name='appel_video'),
    path('appel/<int:appel_id>/terminer/', views.terminer_appel, name='terminer_appel'),
    
    # Groupes
    path('groupes/', views.liste_groupes, name='liste_groupes'),
    path('groupes/creer/', views.creer_groupe, name='creer_groupe'),
    path('groupes/<int:groupe_id>/', views.chat_groupe, name='chat_groupe'),
    path('groupes/<int:groupe_id>/appel/', views.appel_groupe, name='appel_groupe'),
    path('groupes/<int:groupe_id>/quitter/', views.quitter_groupe, name='quitter_groupe'),

]