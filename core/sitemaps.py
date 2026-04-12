from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Article, Epreuve

class StaticSitemap(Sitemap):
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        return ['accueil', 'presentation', 'coordinateurs', 'laureats', 'epreuves', 'blog_liste', 'contact']

    def location(self, item):
        return reverse(item)


class ArticleSitemap(Sitemap):
    priority = 0.9
    changefreq = 'weekly'

    def items(self):
        return Article.objects.filter(statut='publie')

    def lastmod(self, obj):
        return obj.date_modification


class EpreuveSitemap(Sitemap):
    priority = 0.7
    changefreq = 'yearly'

    def items(self):
        return Epreuve.objects.all()