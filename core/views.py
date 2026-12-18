from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.templatetags.static import static

from .archive_epreuves import ARCHIVE, CLASSES, EDITIONS
from .templatetags.icones import cle_matiere
from .models import Presentation, Parrain, Coordinateur, Epreuve, Matiere, Message, Article, Laureat

def accueil(request):
    parrain_actuel = Parrain.objects.filter(actuel=True).first()
    articles_recents = Article.objects.filter(statut='publie')[:3]
    return render(request, 'core/accueil.html', {
        'parrain_actuel': parrain_actuel,
        'articles_recents': articles_recents,
    })


def presentation(request):
    return render(request, 'core/presentation.html', {
        'presentation': Presentation.objects.first(),
        'parrain_actuel': Parrain.objects.filter(actuel=True).first(),
    })


def coordinateurs(request):
    return render(request, 'core/coordinateurs.html', {
        'coordinateurs': Coordinateur.objects.all()
    })


def epreuves(request):
    annee = request.GET.get('annee') or ''
    matiere_id = request.GET.get('matiere') or ''
    niveau = request.GET.get('niveau') or ''
    classe = request.GET.get('classe') or ''

    matiere_choisie = Matiere.objects.filter(pk=matiere_id).first() if matiere_id.isdigit() else None
    items = []

    # Archive officielle (PDF statiques) : Mathématiques, lycée
    archive_visible = (
        (not niveau or niveau == 'lycee')
        and (not matiere_id or (matiere_choisie and cle_matiere(matiere_choisie) == 'maths'))
    )
    if archive_visible:
        for an, cl, a_corrige in ARCHIVE:
            if (annee and str(an) != annee) or (classe and cl != classe):
                continue
            dossier = f'core/epreuves/{cl}/{an}'
            items.append({
                'titre': f'Olympiades ENSAE {an} — {CLASSES[cl]}',
                'annee': an,
                'matiere': 'Mathématiques',
                'niveau': CLASSES[cl],
                'duree': '4 heures',
                'url_sujet': static(f'{dossier}-sujet.pdf'),
                'url_corrige': static(f'{dossier}-corrige.pdf') if a_corrige else None,
                'tri': (0 if cl == 'terminale' else 1),
            })

    # Épreuves ajoutées depuis l'admin
    if not classe:
        qs = Epreuve.objects.select_related('matiere').all()
        if annee.isdigit():
            qs = qs.filter(annee=annee)
        if matiere_id:
            qs = qs.filter(matiere_id=matiere_id)
        if niveau:
            qs = qs.filter(niveau=niveau)
        for ep in qs:
            items.append({
                'titre': ep.titre,
                'annee': ep.annee,
                'matiere': ep.matiere.nom,
                'niveau': ep.get_niveau_display(),
                'duree': '',
                'url_sujet': ep.fichier_epreuve.url if ep.fichier_epreuve else None,
                'url_corrige': ep.fichier_correction.url if ep.fichier_correction else None,
                'tri': 2,
            })

    items.sort(key=lambda i: (-i['annee'], i['tri']))
    par_annee = []
    for i in items:
        if not par_annee or par_annee[-1]['annee'] != i['annee']:
            par_annee.append({'annee': i['annee'], 'edition': EDITIONS.get(i['annee'], ''), 'epreuves': []})
        par_annee[-1]['epreuves'].append(i)

    annees = sorted(
        set(Epreuve.objects.values_list('annee', flat=True)) | {a for a, _, _ in ARCHIVE},
        reverse=True,
    )
    return render(request, 'core/epreuves.html', {
        'par_annee': par_annee,
        'nb_epreuves': len(items),
        'annees': annees,
        'matieres': Matiere.objects.all(),
        'filtre_annee': annee,
        'filtre_matiere': matiere_id,
        'filtre_niveau': niveau,
        'filtre_classe': classe,
        'nb_editions': len(EDITIONS),
    })


def contact(request):
    if request.method == 'POST':
        nom = request.POST.get('nom', '').strip()
        email = request.POST.get('email', '').strip()
        sujet = request.POST.get('sujet', '').strip()
        msg = request.POST.get('message', '').strip()
        if nom and email and sujet and msg:
            Message.objects.create(nom=nom, email=email, sujet=sujet, message=msg)
            messages.success(request, 'Message envoyé avec succès !')
            return redirect('contact')
        else:
            messages.error(request, 'Veuillez remplir tous les champs.')
    return render(request, 'core/contact.html')


def blog_liste(request):
    return render(request, 'core/blog_liste.html', {
        'articles': Article.objects.filter(statut='publie')
    })


def blog_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, statut='publie')
    return render(request, 'core/blog_detail.html', {
        'article': article,
        'articles_recents': Article.objects.filter(statut='publie').exclude(pk=article.pk)[:4],
    })

def laureats(request):
    annee = request.GET.get('annee')
    classe = request.GET.get('classe')

    qs = Laureat.objects.select_related('matiere').all()
    if annee:
        qs = qs.filter(annee=annee)
    if classe:
        qs = qs.filter(classe=classe)

    annees = Laureat.objects.values_list('annee', flat=True).distinct().order_by('-annee')

    # Grouper par année puis par classe
    from itertools import groupby
    laureats_grouped = {}
    for laureat in qs.order_by('-annee', 'classe', 'rang'):
        an = laureat.annee
        cl = laureat.get_classe_display()
        if an not in laureats_grouped:
            laureats_grouped[an] = {'Première': [], 'Terminale': []}
        laureats_grouped[an][cl].append(laureat)

    return render(request, 'core/laureats.html', {
        'laureats_grouped': laureats_grouped,
        'annees': annees,
        'filtre_annee': annee,
        'filtre_classe': classe,
    })