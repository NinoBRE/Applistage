from datetime import datetime

from django.contrib import messages
from django.contrib.auth.models import Group, User
from django.db.models import Q, Count
from django.db.models.functions import TruncMonth
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from applistage.forms import OffreForm
from applistage.models import Application, Offre
from applistage.roles import is_etudiant, is_responsable, is_in_group


# applistage

def home(request):
    return render(request, "applistage/home.html", {
        "is_etudiant": is_etudiant(request.user),
        "is_responsable": is_responsable(request.user),
    })


def creerOffre(request):
    if request.user.is_authenticated :
        return render(
            request,
            "applistage/home.html",
        )
    else :
        if request.method == "POST":
            form = OffreForm(request.POST)
            if form.is_valid():
                organisme = form.cleaned_data["Organisme"]
                form.save()
                return render(
                    request,
                    "applistage/traitementFormulaireCreationOffre.html",
                    {"organisme": organisme},
                )
        else:
            form = OffreForm()

    return render(
        request, 
        "applistage/formulaireCreationOffre.html", 
        {"form": form}
    )


def offres(request):
    """
    Liste des offres.
    - Etudiant : seulement les offres validées
    - Responsable : offres en attente (liste) mais recherche sur toutes les offres
    - Admin    : toutes les offres
    """

    if not request.user.is_authenticated:
        return render(
            request,
            "applicompte/login.html",
        )

    query = (request.GET.get("q") or "").strip()

    if request.user.is_staff:
        lesOffres = Offre.objects.all()
    elif is_responsable(request.user):
        lesOffres = Offre.objects.filter(Etat=Offre.State.ATTENTE)
    else:
        lesOffres = Offre.objects.filter(Etat=Offre.State.VALIDEE)

    if query:
        base_qs = Offre.objects.all() if is_responsable(request.user) or request.user.is_staff else lesOffres
        lesOffres = base_qs.filter(
            Q(Titre__icontains=query)
            | Q(Description__icontains=query)
            | Q(Organisme__icontains=query)
        )

    return render(
        request,
        "applistage/offres.html",
        {"offres": lesOffres, "query": query, "is_responsable": is_responsable(request.user)},
    )


def offre(request, IDOffre):
    """
    Detail d'une offre + infos de candidature.
    """
    lOffre = get_object_or_404(Offre, IDOffre=IDOffre)

    nb_candidatures = lOffre.applications_count

    if request.user.is_authenticated:
        deja_candidater = lOffre.applications.filter(Etudiant=request.user).exists()
    else:
        deja_candidater = False

    return render(
        request,
        "applistage/offre.html",
        {
            "offre": lOffre,
            "nb_candidatures": nb_candidatures,
            "deja_candidater": deja_candidater,
            "etats_disponibles": Offre.State.choices,
            "is_responsable": is_responsable(request.user),
        },
    )


def candidater(request, IDOffre):
    """
    Candidature d'un etudiant a une offre.

    Regles :
      - user authentifie et NON staff
      - offre non CLOTUREE
      - une seule candidature par etudiant et par offre
      - des qu'on atteint 5 candidatures : Etat = CLOTUREE
    """

    offre = get_object_or_404(Offre, IDOffre=IDOffre)

    if not is_etudiant(request.user):
        return render(
            request,
            "applistage/affichageNonStaff.html",
        )

    if offre.Etat == Offre.State.CLOTUREE:
        return redirect("offre_detail", IDOffre=IDOffre)

    if Application.objects.filter(Offre=offre, Etudiant=request.user).exists():
        return redirect("offre_detail", IDOffre=IDOffre)

    Application.objects.create(
        Offre=offre,
        Etudiant=request.user,
    )

    if offre.applications_count >= 5:
        offre.Etat = Offre.State.CLOTUREE
        offre.save()

    return redirect("offre_detail", IDOffre=IDOffre)


def changer_etat_offre(request, IDOffre):
    autorise = request.user.is_staff or is_responsable(request.user)
    if not autorise:
        return HttpResponseForbidden()

    offre = get_object_or_404(Offre, IDOffre=IDOffre)

    if request.method == "POST":
        nouvel_etat = request.POST.get("etat")
        if request.user.is_staff:
            etats_valides = {choice[0] for choice in Offre.State.choices}
        else:
            etats_valides = {Offre.State.VALIDEE, Offre.State.REFUSEE, Offre.State.ATTENTE}

        if nouvel_etat in etats_valides:
            offre.Etat = nouvel_etat
            offre.save()
            messages.success(request, "Etat de l'offre mis a jour.")
        else:
            messages.error(request, "Valeur d'etat invalide.")

    return redirect("offre_detail", IDOffre=IDOffre)


def changer_etat_offre_responsable(request, IDOffre):
    """
    Changement d'état réservé aux responsables : seulement VALIDEE ou REFUSEE.
    """
    if not is_responsable(request.user):
        return HttpResponseForbidden()

    offre = get_object_or_404(Offre, IDOffre=IDOffre)

    if request.method == "POST":
        nouvel_etat = request.POST.get("etat")
        etats_valides = {Offre.State.VALIDEE, Offre.State.REFUSEE}
        if nouvel_etat in etats_valides:
            offre.Etat = nouvel_etat
            if nouvel_etat == Offre.State.REFUSEE:
                offre.delete()
                messages.success(request, "Offre refusée et supprimée.")
                return redirect("offres")
            else:
                offre.save(update_fields=["Etat"])
                messages.success(request, "Etat de l'offre mis a jour.")
        else:
            messages.error(request, "Valeur d'etat invalide.")

    return redirect("offre_detail", IDOffre=IDOffre)


def tableau_de_bord_admin(request):
    if not request.user.is_staff:
        return HttpResponseForbidden()

    total_offres = Offre.objects.count()
    offres_en_cours = Offre.objects.exclude(Etat=Offre.State.CLOTUREE).count()
    total_candidatures = Application.objects.count()

    candidatures_par_etudiant = (
        Application.objects
        .values("Etudiant__username")
        .annotate(total=Count("id"))
        .order_by("-total")
    )

    maintenant = timezone.now()
    annee, mois = maintenant.year, maintenant.month
    calendrier = []
    for _ in range(12):
        calendrier.append((annee, mois))
        mois -= 1
        if mois == 0:
            mois = 12
            annee -= 1
    calendrier.reverse()

    premiere_date = timezone.make_aware(datetime(calendrier[0][0], calendrier[0][1], 1))
    candidatures_par_mois_qs = (
        Application.objects
        .filter(DateHeure__gte=premiere_date)
        .annotate(mois=TruncMonth("DateHeure"))
        .values("mois")
        .annotate(total=Count("id"))
    )
    cumul_par_mois = {entry["mois"].date(): entry["total"] for entry in candidatures_par_mois_qs}

    candidatures_par_mois = []
    for annee, mois in calendrier:
        date_cle = datetime(annee, mois, 1).date()
        label = datetime(annee, mois, 1).strftime("%b %Y")
        candidatures_par_mois.append({
            "label": label,
            "total": cumul_par_mois.get(date_cle, 0),
        })

    return render(
        request,
        "applistage/dashboard_admin.html",
        {
            "total_offres": total_offres,
            "offres_en_cours": offres_en_cours,
            "total_candidatures": total_candidatures,
            "candidatures_par_etudiant": candidatures_par_etudiant,
            "candidatures_par_mois": candidatures_par_mois,
        },
    )


def deleteOffre(request, IDOffre):
    # Supprimé : la suppression se fait via refus par le responsable ou la gestion admin.
    return HttpResponseForbidden()
