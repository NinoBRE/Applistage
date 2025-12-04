from django.contrib.auth.models import User


def is_in_group(user: User, group_name: str) -> bool:
    return user.is_authenticated and user.groups.filter(name=group_name).exists()


def is_etudiant(user: User) -> bool:
    return is_in_group(user, "Etudiant")


def is_responsable(user: User) -> bool:
    return is_in_group(user, "Responsable")
