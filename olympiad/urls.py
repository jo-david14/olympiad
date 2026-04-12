from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from core.sitemaps import StaticSitemap, ArticleSitemap, EpreuveSitemap

sitemaps = {
    'static': StaticSitemap,
    'articles': ArticleSitemap,
    'epreuves': EpreuveSitemap,
}

admin.site.site_header = "Olympiades — Administration"
admin.site.site_title = "Olympiades Admin"
admin.site.index_title = "Tableau de bord"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('', include('core.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)