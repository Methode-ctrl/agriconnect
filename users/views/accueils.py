from django.shortcuts import render, redirect





def accueil(request):
    return render(request, "users/accueil.html")
