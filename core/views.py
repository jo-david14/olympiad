from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.conf import settings
from django.templatetags.static import static

from .archive_epreuves import ARCHIVE, CLASSES, EDITIONS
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


def _taille_pdf(chemin):
    """Taille lisible d'un fichier statique (ex. « 1,3 Mo »), ou '' si introuvable."""
    try:
        octets = (settings.STATIC_ROOT / chemin).stat().st_size
    except OSError:
        return ''
    if octets < 1024 * 1024:
        return f"{round(octets / 1024)} ko"
    return f"{octets / (1024 * 1024):.1f} Mo".replace('.', ',')


def _fichier(chemin):
    return {'url': static(chemin), 'taille': _taille_pdf(chemin)}


def epreuves(request):
    classe = request.GET.get('classe') or ''
    if classe not in CLASSES:
        classe = ''
    colonnes = [classe] if classe else list(CLASSES)

    archive = {(an, cl): corrige for an, cl, corrige in ARCHIVE}
    editions = []
    for an in sorted(EDITIONS, reverse=True):
        cellules = []
        for cl in colonnes:
            cellule = {'classe': cl, 'classe_nom': CLASSES[cl], 'sujet': None, 'corrige': None}
            if (an, cl) in archive:
                base = f'core/epreuves/{cl}/{an}'
                cellule['sujet'] = _fichier(f'{base}-sujet.pdf')
                if archive[(an, cl)]:
                    cellule['corrige'] = _fichier(f'{base}-corrige.pdf')
            cellules.append(cellule)
        if any(c['sujet'] for c in cellules):
            editions.append({'annee': an, 'edition': EDITIONS[an], 'cellules': cellules})

    return render(request, 'core/epreuves.html', {
        'editions': editions,
        'colonnes': [(cl, CLASSES[cl]) for cl in colonnes],
        'classes': CLASSES,
        'filtre_classe': classe,
        'nb_sujets': sum(1 for e in editions for c in e['cellules'] if c['sujet']),
        'autres_epreuves': Epreuve.objects.select_related('matiere').all(),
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