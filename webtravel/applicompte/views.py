from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.db import IntegrityError


def connexion(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == "POST":
        usr = request.POST.get('username', '').strip()
        pwd = request.POST.get('password', '')

        user = authenticate(request, username=usr, password=pwd)

        if user is not None:
            login(request, user)
            return redirect('home')

        return render(
            request,
            'applicompte/login.html',
            {
                "erreur": "Identifiant ou mot de passe invalide.",
                "username": usr,
            }
        )

    return render(request, 'applicompte/login.html')


def deconnexion(request):
    logout(request)
    return render(request, 'applicompte/logout.html')


def formulaireInscription(request):
    return render(request, 'applicompte/formulaireInscription.html')


def traitementFormulaireInscription(request):
    """
    Traite le formulaire d'inscription, cree l'utilisateur, l'ajoute
    au groupe 'Etudiants' ou 'Entreprises' selon le choix, et connecte
    l'utilisateur avant de le rediriger vers /home/.
    """
    if request.method != "POST":
        return redirect('formulaireInscription')

    prenom = request.POST.get('first_name', '').strip()
    nom = request.POST.get('last_name', '').strip()
    usr = request.POST.get('username', '').strip()
    email = request.POST.get('email', '').strip()
    password = request.POST.get('password', '')
    role = request.POST.get('role', '').strip()

    if User.objects.filter(username=usr).exists():
        return render(
            request,
            'applicompte/formulaireInscription.html',
            {
                "erreur": "Identifiant deja utilise. Merci d'en choisir un autre.",
                "username": usr,
                "first_name": prenom,
                "last_name": nom,
                "email": email,
                "role": role,
            }
        )

    user = User()
    user.first_name = prenom
    user.last_name = nom
    user.username = usr
    user.email = email
    user.set_password(password)

    try:
        user.save()
    except IntegrityError:
        return render(
            request,
            'applicompte/formulaireInscription.html',
            {
                "erreur": "Creation impossible. Merci de verifier vos informations.",
                "username": usr,
                "first_name": prenom,
                "last_name": nom,
                "email": email,
                "role": role,
            }
        )

    if role == 'etudiant':
        group_name = 'Etudiant'
    elif role == 'entreprise':
        group_name = 'Entreprise'
    else:
        group_name = None

    if group_name is not None:
        group, _ = Group.objects.get_or_create(name=group_name)
        user.groups.add(group)

    login(request, user)
    return redirect('home')
