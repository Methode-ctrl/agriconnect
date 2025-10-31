# social/views.py - VERSION CORRIGÉE ET NETTOYÉE
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Max, Count # Max est conservé car il était présent dans une importation
from django.utils import timezone
from .models import Groupe, Publication, Commentaire, Reaction, Message, Appel 
from users.models import User
from .models import Conversation

# ==================== MESSAGERIE ====================

@login_required
def liste_conversations(request):
    """Affiche la liste des conversations de l'utilisateur connecté"""
    user = request.user
    
    try:
        # Récupérer toutes les conversations où l'utilisateur est participant
        conversations = Conversation.objects.filter(
            Q(participant1=user) | Q(participant2=user)
        ).annotate(
            # ✅ CORRECTION 1 : Remplacer 'messages__date_envoi' par 'messages__date'
            dernier_message_date=Max('messages__date')
        ).order_by('-dernier_message_date')
        
        # Pour chaque conversation, déterminer l'autre participant
        conversations_avec_info = []
        for conv in conversations:
            autre_participant = conv.participant2 if conv.participant1 == user else conv.participant1
            
            # ✅ CORRECTION 2 : Remplacer 'date_envoi' par 'date'
            dernier_message = conv.messages.order_by('-date').first()
            
            # NOTE IMPORTANTE : Ce .filter().count() est une requête N+1 et devrait 
            # être optimisé (voir la solution précédente avec Subquery/Prefetch pour l'optimisation).
            non_lus_count = conv.messages.filter(lu=False).exclude(expediteur=user).count()
            
            conversations_avec_info.append({
                'conversation': conv,
                'autre_participant': autre_participant,
                'dernier_message': dernier_message,
                # Le filtre .count() compte les messages NON LUS envoyés PAR L'AUTRE participant
                # (car vous n'avez pas de champ destinataire dans le modèle Message lié à Conversation)
                'non_lus': non_lus_count
            })
        
        context = {
            'conversations': conversations_avec_info
        }
        return render(request, 'social/liste_conversations.html', context)
        
    except Exception as e:
        print(f"❌ Erreur dans liste_conversations: {str(e)}")
        # Le traceback est très utile ici, laissez-le pour le débogage.
        # import traceback
        # traceback.print_exc() 
        messages.error(request, f"Erreur lors du chargement des conversations: {str(e)}")
        # Assurez-vous que le template existe pour la gestion de l'erreur
        return render(request, 'social/liste_conversations.html', {'conversations': []})

@login_required
def chat_prive(request, user_id):
    """Vue pour discuter avec un utilisateur spécifique"""
    try:
        autre_utilisateur = get_object_or_404(User, id=user_id)
        
        # Empêcher de discuter avec soi-même
        if autre_utilisateur == request.user:
            messages.error(request, "Vous ne pouvez pas discuter avec vous-même.")
            return redirect('liste_conversations')
        
        # Chercher une conversation existante entre ces deux utilisateurs
        conversation = Conversation.objects.filter(
            Q(participant1=request.user, participant2=autre_utilisateur) |
            Q(participant1=autre_utilisateur, participant2=request.user)
        ).first()
        
        # Si aucune conversation n'existe, en créer une nouvelle
        if not conversation:
            conversation = Conversation.objects.create(
                participant1=request.user,
                participant2=autre_utilisateur
            )
            print(f"✅ Nouvelle conversation créée entre {request.user.prenom} et {autre_utilisateur.prenom}")
        
        # Traiter l'envoi d'un nouveau message
        if request.method == 'POST':
            contenu = request.POST.get('message')
            if contenu and contenu.strip():
                Message.objects.create(
                    conversation=conversation,
                    expediteur=request.user,
                    destinataire=autre_utilisateur,
                    contenu=contenu.strip()
                )
                messages.success(request, "Message envoyé !")
                return redirect('chat_prive', user_id=user_id)
            else:
                messages.error(request, "Le message ne peut pas être vide.")
        
        # Récupérer tous les messages de la conversation
        messages_list = conversation.messages.order_by('date_envoi')
        
        # Marquer les messages reçus comme lus
        messages_list.filter(destinataire=request.user, lu=False).update(lu=True)
        
        context = {
            'conversation': conversation,
            'autre_utilisateur': autre_utilisateur,
            'messages_list': messages_list
        }
        return render(request, 'social/chat_prive.html', context)
        
    except Exception as e:
        print(f"❌ Erreur dans chat_prive: {str(e)}")
        import traceback
        traceback.print_exc()
        messages.error(request, f"Erreur lors du chargement de la conversation: {str(e)}")
        return redirect('liste_conversations')

# ==================== APPELS ====================

@login_required
def initier_appel_audio(request, user_id):
    """Initier un appel audio avec un utilisateur"""
    
    destinataire = get_object_or_404(User, id=user_id)
    
    # Créer l'appel
    appel = Appel.objects.create(
        appelant=request.user,
        destinataire=destinataire,
        type_appel='audio',
        statut='en_cours'
    )
    
    messages.success(request, f"📞 Appel audio avec {destinataire.prenom}...")
    return redirect('salle_appel', appel_id=appel.id)


@login_required
def initier_appel_video(request, user_id):
    """Initier un appel vidéo avec un utilisateur"""
    
    destinataire = get_object_or_404(User, id=user_id)
    
    # Créer l'appel
    appel = Appel.objects.create(
        appelant=request.user,
        destinataire=destinataire,
        type_appel='video',
        statut='en_cours'
    )
    
    messages.success(request, f"📹 Appel vidéo avec {destinataire.prenom}...")
    return redirect('salle_appel', appel_id=appel.id)


@login_required
def salle_appel(request, appel_id):
    """Salle d'appel audio/vidéo"""
    
    appel = get_object_or_404(Appel, id=appel_id)
    
    # Vérifier que l'utilisateur est impliqué dans l'appel
    if request.user not in [appel.appelant, appel.destinataire]:
        messages.error(request, "❌ Vous n'êtes pas autorisé à rejoindre cet appel.")
        return redirect('liste_conversations')
    
    return render(request, 'social/salle_appel.html', {
        'appel': appel
    })


@login_required
def terminer_appel(request, appel_id):
    """Terminer un appel"""
    
    appel = get_object_or_404(Appel, id=appel_id)
    
    # Vérifier que l'utilisateur peut terminer l'appel
    if request.user in [appel.appelant, appel.destinataire]:
        appel.statut = 'termine'
        appel.date_fin = timezone.now()
        appel.save()
        messages.success(request, "✅ Appel terminé.")
    
    if appel.destinataire:
        # Rediriger vers le chat privé de l'autre utilisateur
        other_user_id = appel.destinataire.id if request.user == appel.appelant else appel.appelant.id
        return redirect('chat_prive', user_id=other_user_id)
    
    return redirect('liste_conversations')

# ==================== GROUPES ====================

# social/views.py - DANS mes_groupes (CORRIGÉ)
@login_required
def mes_groupes(request):
    """Liste des groupes de l'utilisateur"""
    
    # Correction de la requête : remplacement de 'publications' par 'messages'
    groupes = Groupe.objects.filter(
        Q(membres=request.user) | Q(createur=request.user)
    ).distinct().annotate(
        nb_membres=Count('membres'),
        # ✅ CORRECTION : le related_name pour les messages de groupe est 'messages_de_groupe'
        nb_publications=Count('messages_de_groupe') 
    )
    
    return render(request, 'social/mes_groupes.html', {
        'groupes': groupes
    })

@login_required
def creer_groupe(request):
    """Créer un nouveau groupe"""
    
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description', '')
        type_groupe = request.POST.get('type', 'Discussion')
        photo = request.FILES.get('photo')
        
        if nom:
            groupe = Groupe.objects.create(
                nom=nom,
                description=description,
                type=type_groupe,
                createur=request.user,
                photo_groupe=photo
            )
            
            # Ajouter le créateur comme membre
            groupe.membres.add(request.user)
            
            messages.success(request, f"✅ Groupe '{nom}' créé avec succès !")
            return redirect('detail_groupe', groupe_id=groupe.id)
        else:
            messages.error(request, "❌ Le nom du groupe est obligatoire")
    
    return render(request, 'social/creer_groupe.html')


@login_required
def detail_groupe(request, groupe_id):
    """Détail d'un groupe - Discussions du groupe"""
    
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    # Vérifier si l'utilisateur est membre
    est_membre = request.user in groupe.membres.all()
    est_createur = groupe.createur == request.user
    
    if not est_membre and not est_createur:
        messages.error(request, "❌ Vous devez être membre du groupe pour y accéder")
        return redirect('mes_groupes')
    
    # Messages du groupe (discussions)
    # Le related_name pour les messages liés à un groupe est 'messages_de_groupe'
    messages_groupe = groupe.messages_de_groupe.all().select_related('expediteur').order_by('date')
    
    # Envoyer un message dans le groupe
    if request.method == 'POST':
        texte = request.POST.get('texte', '').strip()
        fichier = request.FILES.get('fichier')
        
        if texte or fichier:
            Message.objects.create(
                expediteur=request.user,
                groupe=groupe,
                texte=texte,
                fichier=fichier
            )
            messages.success(request, "✅ Message envoyé !")
            return redirect('detail_groupe', groupe_id=groupe_id)
    
    # Membres du groupe
    membres = groupe.membres.all()
    
    # Utilisateurs à ajouter (agriculteurs non membres)
    utilisateurs_disponibles = User.objects.filter(
        role='agriculteur'
    ).exclude(id__in=membres.values_list('id', flat=True))
    
    return render(request, 'social/detail_groupe.html', {
        'groupe': groupe,
        'est_membre': est_membre,
        'est_createur': est_createur,
        'messages_groupe': messages_groupe,
        'membres': membres,
        'utilisateurs_disponibles': utilisateurs_disponibles
    })


@login_required
def rejoindre_groupe(request, groupe_id):
    """Rejoindre un groupe"""
    
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    if request.user not in groupe.membres.all():
        groupe.membres.add(request.user)
        messages.success(request, f"✅ Vous avez rejoint le groupe '{groupe.nom}'")
    else:
        messages.info(request, "ℹ️ Vous êtes déjà membre de ce groupe")
    
    return redirect('detail_groupe', groupe_id=groupe_id)


@login_required
def quitter_groupe(request, groupe_id):
    """Quitter un groupe"""
    
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    if groupe.createur == request.user:
        messages.error(request, "❌ Le créateur ne peut pas quitter son groupe")
        return redirect('detail_groupe', groupe_id=groupe_id)
    
    if request.user in groupe.membres.all():
        groupe.membres.remove(request.user)
        messages.success(request, f"✅ Vous avez quitté le groupe '{groupe.nom}'")
    
    return redirect('mes_groupes')


@login_required
def ajouter_membre(request, groupe_id):
    """Ajouter un membre au groupe"""
    
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    # Seul le créateur peut ajouter des membres
    if groupe.createur != request.user:
        messages.error(request, "❌ Seul le créateur peut ajouter des membres")
        return redirect('detail_groupe', groupe_id=groupe_id)
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        try:
            user = User.objects.get(id=user_id)
            if user not in groupe.membres.all():
                groupe.membres.add(user)
                messages.success(request, f"✅ {user.prenom} a été ajouté au groupe")
            else:
                messages.info(request, "ℹ️ Cet utilisateur est déjà membre")
        except User.DoesNotExist:
            messages.error(request, "❌ Utilisateur introuvable")
    
    return redirect('detail_groupe', groupe_id=groupe_id)

# ==================== PUBLICATIONS ====================
# social/views.py - DANS actualites_agriculteur (CORRIGÉ)
@login_required
def actualites_agriculteur(request):
    """Fil d'actualités - Toutes les publications (publiques uniquement)"""
    
    # ✅ CORRECTION : Récupère TOUTES les publications publiques, sans filtre sur 'groupe'
    publications = Publication.objects.all().select_related('auteur').prefetch_related(
        'commentaires__auteur', 'reactions'
    ).order_by('-date')
    
    # Mes groupes pour le formulaire de publication (cette partie est correcte)
    mes_groupes = Groupe.objects.filter(
        Q(membres=request.user) | Q(createur=request.user)
    ).distinct()
    
    return render(request, 'social/actualites.html', {
        'publications': publications,
        'mes_groupes': mes_groupes
    })

# social/views.py - DANS publier (CORRIGÉ)
@login_required
def publier(request):
    """Créer une nouvelle publication (publique) OU un nouveau message (de groupe)"""
    
    if request.method == 'POST':
        contenu = request.POST.get('contenu')
        photo = request.FILES.get('photo')
        
        # Récupère l'ID du groupe potentiel
        groupe_input = request.POST.get('groupe')
        groupe_pk = None
        if groupe_input and groupe_input.isdigit():
            groupe_pk = int(groupe_input)
            
        if not contenu:
             messages.error(request, "❌ Le contenu de la publication est obligatoire.")
             return redirect('actualites_agriculteur')
        
        # --- LOGIQUE DE CRÉATION CORRIGÉE ---
        if groupe_pk:
            # CAS 1 : C'est une publication de groupe -> Créer un Message
            try:
                groupe_cible = Groupe.objects.get(id=groupe_pk)
                
                # Vérification de l'appartenance au groupe avant de publier (bonne pratique)
                if request.user in groupe_cible.membres.all() or request.user == groupe_cible.createur:
                    Message.objects.create(
                        expediteur=request.user,
                        groupe=groupe_cible,
                        texte=contenu,
                        fichier=photo # Le champ 'fichier' de Message peut gérer les photos
                    )
                    messages.success(request, f"✅ Message envoyé dans le groupe '{groupe_cible.nom}' !")
                    return redirect('detail_groupe', groupe_id=groupe_pk)
                else:
                    messages.error(request, "❌ Vous n'êtes pas autorisé à publier dans ce groupe.")
            except Groupe.DoesNotExist:
                 messages.error(request, "❌ Groupe introuvable.")
        else:
            # CAS 2 : C'est une publication publique -> Créer une Publication
            Publication.objects.create(
                auteur=request.user,
                type_publication=request.POST.get('type_publication', 'partage'),
                titre=request.POST.get('titre', ''),
                contenu=contenu,
                photo=photo,
            )
            messages.success(request, "✅ Publication publique créée avec succès !")
            
        return redirect('actualites_agriculteur')
    
    return redirect('actualites_agriculteur')


@login_required
def detail_publication(request, publication_id):
    """Détail d'une publication"""
    
    publication = get_object_or_404(
        Publication.objects.select_related('auteur', 'groupe').prefetch_related(
            'commentaires__auteur', 'reactions'
        ),
        id=publication_id
    )
    
    return render(request, 'social/detail_publication.html', {
        'publication': publication
    })


@login_required
def commenter(request, publication_id):
    """Ajouter un commentaire"""
    
    publication = get_object_or_404(Publication, id=publication_id)
    
    if request.method == 'POST':
        texte = request.POST.get('texte', '').strip()
        
        if texte:
            Commentaire.objects.create(
                publication=publication,
                auteur=request.user,
                texte=texte
            )
            messages.success(request, "✅ Commentaire ajouté !")
        else:
            messages.error(request, "❌ Le commentaire ne peut pas être vide")
    
    return redirect('actualites_agriculteur')


@login_required
def reagir(request, publication_id):
    """Ajouter/modifier une réaction"""
    
    publication = get_object_or_404(Publication, id=publication_id)
    
    if request.method == 'POST':
        type_reaction = request.POST.get('type_reaction', 'like')
        
        # Vérifier si l'utilisateur a déjà réagi
        reaction, created = Reaction.objects.get_or_create(
            publication=publication,
            auteur=request.user,
            defaults={'type_reaction': type_reaction}
        )
        
        if not created:
            # Modifier la réaction existante
            reaction.type_reaction = type_reaction
            reaction.save()
    
    return redirect('actualites_agriculteur')


@login_required
def supprimer_reaction(request, publication_id):
    """Supprimer sa réaction"""
    
    try:
        reaction = Reaction.objects.get(
            publication_id=publication_id,
            auteur=request.user
        )
        reaction.delete()
    except Reaction.DoesNotExist:
        pass
    
    return redirect('actualites_agriculteur')


@login_required
def supprimer_publication(request, publication_id):
    """Supprimer une publication (auteur uniquement)"""
    
    publication = get_object_or_404(Publication, id=publication_id, auteur=request.user)
    
    if request.method == 'POST':
        publication.delete()
        messages.success(request, "✅ Publication supprimée")
        return redirect('actualites_agriculteur')
    
    return render(request, 'social/confirmer_suppression_publication.html', {
        'publication': publication
    })







    #

    from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Max, Count
from django.utils import timezone
from users.models import User
from .models import Conversation, Message, Groupe, Appel

# ==================== CONVERSATIONS PRIVÉES ====================

@login_required
def liste_conversations(request):
    """Affiche la liste des conversations de l'utilisateur"""
    try:
        # Récupérer toutes les conversations où l'utilisateur participe
        conversations = Conversation.objects.filter(
            Q(participant1=request.user) | Q(participant2=request.user)
        ).order_by('-date_creation')
        
        conversations_avec_info = []
        total_non_lus = 0
        
        for conv in conversations:
            # Déterminer l'autre participant
            autre_participant = conv.participant2 if conv.participant1 == request.user else conv.participant1
            
            # Dernier message
            dernier_message = conv.messages.order_by('-date').first()
            
            # Messages non lus
            non_lus = conv.messages.filter(
                conversation=conv,
                lu=False
            ).exclude(expediteur=request.user).count()
            
            total_non_lus += non_lus
            
            conversations_avec_info.append({
                'conversation': conv,
                'autre_participant': autre_participant,
                'dernier_message': dernier_message,
                'non_lus': non_lus
            })
        
        context = {
            'conversations': conversations_avec_info,
            'total_non_lus': total_non_lus
        }
        return render(request, 'social/liste_conversations.html', context)
        
    except Exception as e:
        print(f"❌ Erreur dans liste_conversations: {str(e)}")
        import traceback
        traceback.print_exc()
        messages.error(request, f"Erreur lors du chargement des conversations")
        return render(request, 'social/liste_conversations.html', {'conversations': [], 'total_non_lus': 0})


@login_required
def chat_prive(request, user_id):
    """Chat privé entre deux utilisateurs"""
    try:
        autre_user = get_object_or_404(User, id=user_id)
        
        # Empêcher de discuter avec soi-même
        if autre_user == request.user:
            messages.error(request, "Vous ne pouvez pas discuter avec vous-même.")
            return redirect('liste_conversations')
        
        # Chercher une conversation existante (dans les deux sens)
        conversation = Conversation.objects.filter(
            Q(participant1=request.user, participant2=autre_user) |
            Q(participant1=autre_user, participant2=request.user)
        ).first()
        
        # Créer une nouvelle conversation si elle n'existe pas
        if not conversation:
            conversation = Conversation.objects.create(
                participant1=request.user,
                participant2=autre_user
            )
            print(f"✅ Nouvelle conversation créée: {conversation.id}")
        
        # Traiter l'envoi d'un nouveau message
        if request.method == 'POST':
            texte = request.POST.get('texte')
            if texte and texte.strip():
                Message.objects.create(
                    conversation=conversation,
                    expediteur=request.user,
                    texte=texte.strip(),
                    lu=False
                )
                messages.success(request, "Message envoyé !")
                return redirect('chat_prive', user_id=user_id)
            else:
                messages.error(request, "Le message ne peut pas être vide.")
        
        # Récupérer tous les messages
        messages_prives = conversation.messages.order_by('date')
        
        # Marquer les messages reçus comme lus
        messages_prives.filter(lu=False).exclude(expediteur=request.user).update(lu=True)
        
        context = {
            'conversation': conversation,
            'autre_user': autre_user,
            'messages_prives': messages_prives
        }
        return render(request, 'social/chat_prive.html', context)
        
    except Exception as e:
        print(f"❌ Erreur dans chat_prive: {str(e)}")
        import traceback
        traceback.print_exc()
        messages.error(request, f"Erreur lors du chargement de la conversation")
        return redirect('liste_conversations')


# ==================== APPELS AUDIO/VIDÉO ====================

@login_required
def appel_audio(request, user_id):
    """Initier un appel audio"""
    destinataire = get_object_or_404(User, id=user_id)
    
    if destinataire == request.user:
        messages.error(request, "Vous ne pouvez pas vous appeler vous-même.")
        return redirect('liste_conversations')
    
    # Créer l'appel
    appel = Appel.objects.create(
        type_appel='audio',
        appelant=request.user,
        destinataire=destinataire,
        statut='en_cours'
    )
    
    context = {
        'appel': appel,
        'destinataire': destinataire,
        'type_appel': 'audio'
    }
    return render(request, 'social/appel.html', context)


@login_required
def appel_video(request, user_id):
    """Initier un appel vidéo"""
    destinataire = get_object_or_404(User, id=user_id)
    
    if destinataire == request.user:
        messages.error(request, "Vous ne pouvez pas vous appeler vous-même.")
        return redirect('liste_conversations')
    
    # Créer l'appel
    appel = Appel.objects.create(
        type_appel='video',
        appelant=request.user,
        destinataire=destinataire,
        statut='en_cours'
    )
    
    context = {
        'appel': appel,
        'destinataire': destinataire,
        'type_appel': 'video'
    }
    return render(request, 'social/appel.html', context)


@login_required
def terminer_appel(request, appel_id):
    """Terminer un appel"""
    appel = get_object_or_404(Appel, id=appel_id)
    
    # Vérifier que l'utilisateur est impliqué dans l'appel
    if appel.appelant != request.user and appel.destinataire != request.user:
        messages.error(request, "Vous n'êtes pas autorisé à terminer cet appel.")
        return redirect('liste_conversations')
    
    if request.method == 'POST':
        appel.statut = 'termine'
        appel.date_fin = timezone.now()
        
        # Calculer la durée
        if appel.date_debut and appel.date_fin:
            duree_delta = appel.date_fin - appel.date_debut
            appel.duree = int(duree_delta.total_seconds())
        
        appel.save()
        messages.success(request, "Appel terminé.")
        
        if appel.destinataire:
            return redirect('chat_prive', user_id=appel.destinataire.id)
        
        return redirect('liste_conversations')
    
    return render(request, 'social/confirmer_fin_appel.html', {'appel': appel})


# ==================== GROUPES ====================

@login_required
def liste_groupes(request):
    """Liste des groupes de l'utilisateur"""
    mes_groupes = Groupe.objects.filter(membres=request.user).order_by('-date_creation')
    
    context = {
        'groupes': mes_groupes
    }
    return render(request, 'social/liste_groupes.html', context)


@login_required
def creer_groupe(request):
    """Créer un nouveau groupe"""
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description', '')
        membres_ids = request.POST.getlist('membres')
        
        if not nom:
            messages.error(request, "Le nom du groupe est obligatoire.")
            return render(request, 'social/creer_groupe.html')
        
        # Créer le groupe
        groupe = Groupe.objects.create(
            nom=nom,
            description=description,
            createur=request.user
        )
        
        # Ajouter le créateur comme membre
        groupe.membres.add(request.user)
        
        # Ajouter les autres membres
        if membres_ids:
            for membre_id in membres_ids:
                try:
                    user = User.objects.get(id=membre_id)
                    groupe.membres.add(user)
                except User.DoesNotExist:
                    pass
        
        messages.success(request, f"Groupe '{nom}' créé avec succès!")
        return redirect('chat_groupe', groupe_id=groupe.id)
    
    # GET: Afficher le formulaire
    # Récupérer tous les utilisateurs sauf l'utilisateur actuel
    utilisateurs = User.objects.exclude(id=request.user.id)
    
    context = {
        'utilisateurs': utilisateurs
    }
    return render(request, 'social/creer_groupe.html', context)


@login_required
def chat_groupe(request, groupe_id):
    """Chat dans un groupe"""
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    # Vérifier que l'utilisateur est membre du groupe
    if not groupe.membres.filter(id=request.user.id).exists():
        messages.error(request, "Vous n'êtes pas membre de ce groupe.")
        return redirect('liste_groupes')
    
    # Traiter l'envoi d'un message
    if request.method == 'POST':
        texte = request.POST.get('texte')
        if texte and texte.strip():
            Message.objects.create(
                groupe=groupe,
                expediteur=request.user,
                texte=texte.strip()
            )
            messages.success(request, "Message envoyé !")
            return redirect('chat_groupe', groupe_id=groupe_id)
    
    # Récupérer les messages du groupe
    messages_groupe = groupe.messages_de_groupe.order_by('date')
    
    context = {
        'groupe': groupe,
        'messages_groupe': messages_groupe
    }
    return render(request, 'social/chat_groupe.html', context)


@login_required
def appel_groupe(request, groupe_id):
    """Initier un appel de groupe"""
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    # Vérifier que l'utilisateur est membre
    if not groupe.membres.filter(id=request.user.id).exists():
        messages.error(request, "Vous n'êtes pas membre de ce groupe.")
        return redirect('liste_groupes')
    
    type_appel = request.GET.get('type', 'audio')
    
    # Créer l'appel de groupe
    appel = Appel.objects.create(
        type_appel=type_appel,
        appelant=request.user,
        groupe=groupe,
        statut='en_cours'
    )
    
    context = {
        'appel': appel,
        'groupe': groupe,
        'type_appel': type_appel
    }
    return render(request, 'social/appel_groupe.html', context)


@login_required
def quitter_groupe(request, groupe_id):
    """Quitter un groupe"""
    groupe = get_object_or_404(Groupe, id=groupe_id)
    
    if request.method == 'POST':
        groupe.membres.remove(request.user)
        messages.success(request, f"Vous avez quitté le groupe '{groupe.nom}'.")
        return redirect('liste_groupes')
    
    context = {
        'groupe': groupe
    }
    return render(request, 'social/confirmer_quitter_groupe.html', context)