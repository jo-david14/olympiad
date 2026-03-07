from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Presentation, Parrain, Coordinateur, Epreuve, Matiere, Message, Article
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
    annee = request.GET.get('annee')
    matiere_id = request.GET.get('matiere')
    niveau = request.GET.get('niveau')
    qs = Epreuve.objects.select_related('matiere').all()
    if annee:
        qs = qs.filter(annee=annee)
    if matiere_id:
        qs = qs.filter(matiere_id=matiere_id)
    if niveau:
        qs = qs.filter(niveau=niveau)
    return render(request, 'core/epreuves.html', {
        'epreuves': qs,
        'annees': Epreuve.objects.values_list('annee', flat=True).distinct().order_by('-annee'),
        'matieres': Matiere.objects.all(),
        'filtre_annee': annee,
        'filtre_matiere': matiere_id,
        'filtre_niveau': niveau,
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