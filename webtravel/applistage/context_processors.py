from applistage.roles import is_responsable, is_etudiant


def roles(request):
    user = request.user
    return {
        "is_responsable": is_responsable(user),
        "is_etudiant": is_etudiant(user),
    }
