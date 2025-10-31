from django.urls import path
from users import views
from users.views import agriculteur_views, acheteur_views, cooperative_views,accueils ,autho_view,profil




urlpatterns = [
    # Authentification
    path("", accueils.accueil, name="accueil"),
    path("register/", autho_view.register_view, name="register"),
    path("login/", autho_view.login_view, name="login"),
    path("logout/",autho_view.logout_view, name="logout"),

    path("profil/<int:user_id>/", profil.profil_vendeur, name="profil_vendeur"),

    # Inscription selon rôle
    path("register/agriculteur/", autho_view.register_agriculteur_view, name="register_agriculteur"),
    path("register/acheteur/", autho_view.register_acheteur_view, name="register_acheteur"),
    path("register/cooperative/",autho_view.register_cooperative_view, name="register_cooperative"),

    # Dashboards
    path("dashboard/agriculteur/", agriculteur_views.dashboard_agriculteur, name="dashboard_agriculteur"),
    path("dashboard/agriculteur/gestion_cultures/", agriculteur_views.gestion_cultures_view, name="gestion_cultures"),
    path("dashboard/acheteur/", acheteur_views.dashboard_acheteur, name="dashboard_acheteur"),
    path("dashboard/cooperative/", cooperative_views.dashboard_cooperative, name="dashboard_cooperative"),

    #cultures 
    path("agriculteur/cultures/", agriculteur_views.gestion_cultures, name="gestion_cultures"),
    path("agriculteur/cultures/edit/<int:id>/", agriculteur_views.edit_culture, name="edit_culture"),
    path("agriculteur/cultures/delete/<int:id>/", agriculteur_views.delete_culture, name="delete_culture"),

    path("dashboard/agriculteur/actualites/", agriculteur_views.actualites_agriculteur, name="actualites_agriculteur"),
    

    

]
