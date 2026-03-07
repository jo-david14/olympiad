from django.contrib import admin
from django.utils.html import format_html
from django import forms
from ckeditor_uploader.widgets import CKEditorUploadingWidget
from .models import Presentation, Parrain, Coordinateur, Matiere, Epreuve, Message, Article
from .models import Presentation, Parrain, Coordinateur, Matiere, Epreuve, Message, Article, Laureat

# ── ARTICLE FORM ──
class ArticleAdminForm(forms.ModelForm):
    contenu = forms.CharField(widget=CKEditorUploadingWidget())
    class Meta:
        model = Article
        fields = '__all__'


# ── PRESENTATION ──
@admin.register(Presentation)
class PresentationAdmin(admin.ModelAdmin):
    list_display = ['titre', 'date_modification']


# ── PARRAIN ──
@admin.register(Parrain)
class ParrainAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'annee', 'titre', 'actuel', 'apercu_photo']
    list_filter = ['annee', 'actuel']
    list_editable = ['actuel']

    def apercu_photo(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:50px;border-radius:4px;">', obj.photo.url)
        return "—"
    apercu_photo.short_description = "Photo"

    def nom_complet(self, obj):
        return obj.nom_complet
    nom_complet.short_description = "Nom"


# ── COORDINATEUR ──
@admin.register(Coordinateur)
class CoordinateurAdmin(admin.ModelAdmin):
    list_display = ['nom_prenom', 'periode', 'etablissement', 'apercu_photo']

    def apercu_photo(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:50px;border-radius:4px;">', obj.photo.url)
        return "—"
    apercu_photo.short_description = "Photo"

    def nom_prenom(self, obj):
        return f"{obj.prenom} {obj.nom}"
    nom_prenom.short_description = "Nom"

    def periode(self, obj):
        return obj.periode
    periode.short_description = "Période"


# ── MATIERE ──
@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code']


# ── EPREUVE ──
@admin.register(Epreuve)
class EpreuveAdmin(admin.ModelAdmin):
    list_display = ['titre', 'annee', 'matiere', 'niveau', 'a_correction']
    list_filter = ['annee', 'matiere', 'niveau']

    def a_correction(self, obj):
        if obj.fichier_correction:
            return format_html('<span style="color:green;">✓ Oui</span>')
        return format_html('<span style="color:#aaa;">Non</span>')
    a_correction.short_description = "Correction"


# ── MESSAGE ──
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['nom', 'email', 'sujet', 'date_envoi', 'statut_badge']
    list_filter = ['statut']
    readonly_fields = ['nom', 'email', 'sujet', 'message', 'date_envoi']
    fieldsets = (
        ('Message reçu', {'fields': ('nom', 'email', 'sujet', 'message', 'date_envoi')}),
        ('Traitement', {'fields': ('statut', 'note_admin')}),
    )

    def statut_badge(self, obj):
        colors = {'non_lu': '#e74c3c', 'lu': '#f39c12', 'repondu': '#27ae60'}
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;border-radius:12px;font-size:11px;">{}</span>',
            colors.get(obj.statut, '#aaa'), obj.get_statut_display()
        )
    statut_badge.short_description = "Statut"

    def has_add_permission(self, request):
        return False


# ── ARTICLE ──
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    form = ArticleAdminForm
    list_display = ['titre', 'auteur', 'statut_badge', 'date_publication', 'apercu_image']
    list_filter = ['statut']
    prepopulated_fields = {'slug': ('titre',)}
    fieldsets = (
        ('Contenu', {'fields': ('titre', 'slug', 'auteur', 'resume', 'contenu', 'image_une')}),
        ('Publication', {'fields': ('statut', 'date_publication')}),
    )

    def statut_badge(self, obj):
        colors = {'brouillon': '#f39c12', 'publie': '#27ae60'}
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;border-radius:12px;font-size:11px;">{}</span>',
            colors.get(obj.statut, '#aaa'), obj.get_statut_display()
        )
    statut_badge.short_description = "Statut"

    def apercu_image(self, obj):
        if obj.image_une:
            return format_html('<img src="{}" style="height:50px;border-radius:4px;">', obj.image_une.url)
        return "—"
    apercu_image.short_description = "Image"


# ── LAUREAT ──
@admin.register(Laureat)
class LaureatAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'annee', 'classe', 'rang', 'matiere', 'etablissement', 'apercu_photo']
    list_filter = ['annee', 'classe', 'matiere']
    search_fields = ['nom', 'prenom', 'etablissement']
    ordering = ['-annee', 'classe', 'rang']

    def apercu_photo(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="height:50px;border-radius:50%;">', obj.photo.url)
        return "—"
    apercu_photo.short_description = "Photo"

    def nom_complet(self, obj):
        return obj.nom_complet
    nom_complet.short_description = "Nom complet"