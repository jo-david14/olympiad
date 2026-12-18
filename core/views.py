from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.conf import settings
from django.templatetags.static import static
from django.views.decorators.cache import cache_control

from .archive_epreuves import ARCHIVE, CLASSES, EDITIONS
from .models import Presentation, Parrain, Epreuve, Article, Message

# Pages publiques : gardées 5 min par le CDN de Vercel, puis rafraîchies en arrière-plan.
# Une modification faite dans l'admin apparaît donc en ligne en quelques minutes.
page_publique = cache_control(public=True, max_age=0, s_maxage=300, stale_while_revalidate=86400)

@page_publique
def accueil(request):
    sujets_par_annee = {}
    for an, cl, _ in ARCHIVE:
        sujets_par_annee.setdefault(an, []).append(CLASSES[cl])
    editions = [
        {'annee': an, 'edition': EDITIONS[an], 'classes': sorted(sujets_par_annee.get(an, []))}
        for an in sorted(EDITIONS)
    ]
    return render(request, 'core/accueil.html', {
        'parrain_actuel': Parrain.objects.filter(actuel=True).first(),
        'articles_recents': Article.objects.filter(statut='publie')[:3],
        'editions': editions,
        'extrait_pdf': static('core/epreuves/terminale/2025-sujet.pdf'),
    })


@page_publique
def presentation(request):
    return render(request, 'core/presentation.html', {
        'presentation': Presentation.objects.first(),
        'parrain_actuel': Parrain.objects.filter(actuel=True).first(),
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


@page_publique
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
    valeurs = {}
    if request.method == 'POST':
        valeurs = {k: request.POST.get(k, '').strip() for k in ('nom', 'email', 'sujet', 'message')}
        if all(valeurs.values()):
            Message.objects.create(**valeurs)
            messages.success(request, "Message envoyé. L'équipe d'organisation vous répondra par email.")
            return redirect('contact')
        messages.error(request, 'Remplissez tous les champs pour envoyer votre message.')
    return render(request, 'core/contact.html', {'valeurs': valeurs})


@page_publique
def blog_liste(request):
    return render(request, 'core/blog_liste.html', {
        'articles': Article.objects.filter(statut='publie')
    })


@page_publique
def blog_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, statut='publie')
    return render(request, 'core/blog_detail.html', {
        'article': article,
        'articles_recents': Article.objects.filter(statut='publie').exclude(pk=article.pk)[:4],
    })
