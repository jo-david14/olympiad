from django.db import models
from django.utils import timezone
from ckeditor_uploader.fields import RichTextUploadingField

class Presentation(models.Model):
    titre = models.CharField(max_length=200, default="Les Olympiades")
    texte = models.TextField()
    image = models.ImageField(upload_to='presentation/', blank=True, null=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Présentation"

    def __str__(self):
        return self.titre


class Parrain(models.Model):
    nom = models.CharField(max_length=200)
    prenom = models.CharField(max_length=200)
    annee = models.IntegerField()
    titre = models.CharField(max_length=300, blank=True)
    biographie = models.TextField()
    photo = models.ImageField(upload_to='parrains/', blank=True, null=True)
    actuel = models.BooleanField(default=False, help_text="Cocher pour l'édition en cours")

    class Meta:
        verbose_name = "Parrain"
        ordering = ['-annee']

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.annee})"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Coordinateur(models.Model):
    nom = models.CharField(max_length=200)
    prenom = models.CharField(max_length=200)
    annee_debut = models.IntegerField()
    annee_fin = models.IntegerField(blank=True, null=True, help_text="Laisser vide si toujours en poste")
    photo = models.ImageField(upload_to='coordinateurs/', blank=True, null=True)
    biographie = models.TextField(blank=True)
    etablissement = models.CharField(max_length=300, blank=True)

    class Meta:
        verbose_name = "Coordinateur"
        ordering = ['-annee_debut']

    def __str__(self):
        fin = self.annee_fin if self.annee_fin else "présent"
        return f"{self.prenom} {self.nom} ({self.annee_debut}–{fin})"

    @property
    def periode(self):
        fin = self.annee_fin if self.annee_fin else "présent"
        return f"{self.annee_debut} – {fin}"


class Matiere(models.Model):
    nom = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = "Matière"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Epreuve(models.Model):
    NIVEAU_CHOICES = [
        ('lycee', 'Lycée'),
        ('college', 'Collège'),
        ('superieur', 'Supérieur'),
    ]
    titre = models.CharField(max_length=300)
    annee = models.IntegerField()
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='epreuves')
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES, default='lycee')
    fichier_epreuve = models.FileField(upload_to='epreuves/')
    fichier_correction = models.FileField(upload_to='corrections/', blank=True, null=True)
    description = models.TextField(blank=True)
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Épreuve"
        ordering = ['-annee', 'matiere']

    def __str__(self):
        return f"{self.matiere} {self.annee} — {self.get_niveau_display()}"


class Message(models.Model):
    STATUT_CHOICES = [
        ('non_lu', 'Non lu'),
        ('lu', 'Lu'),
        ('repondu', 'Répondu'),
    ]
    nom = models.CharField(max_length=200)
    email = models.EmailField()
    sujet = models.CharField(max_length=300)
    message = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='non_lu')
    note_admin = models.TextField(blank=True)

    class Meta:
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"
        ordering = ['-date_envoi']

    def __str__(self):
        return f"[{self.get_statut_display()}] {self.nom} — {self.sujet}"




class Article(models.Model):
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
    ]
    titre = models.CharField(max_length=300)
    slug = models.SlugField(max_length=350, unique=True)
    auteur = models.CharField(max_length=200)
    resume = models.TextField(max_length=500, blank=True)
    contenu = RichTextUploadingField()          # ← remplace TextField
    image_une = models.ImageField(upload_to='blog/', blank=True, null=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    date_publication = models.DateTimeField(default=timezone.now)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Article"
        ordering = ['-date_publication']

    def __str__(self):
        return f"[{self.get_statut_display()}] {self.titre}"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('blog_detail', kwargs={'slug': self.slug})

class Laureat(models.Model):
    CLASSE_CHOICES = [
        ('premiere', 'Première'),
        ('terminale', 'Terminale'),
    ]
    nom = models.CharField(max_length=200)
    prenom = models.CharField(max_length=200)
    annee = models.IntegerField()
    classe = models.CharField(max_length=20, choices=CLASSE_CHOICES)
    rang = models.IntegerField(help_text="1 = 1er prix, 2 = 2ème prix, etc.")
    matiere = models.ForeignKey(Matiere, on_delete=models.SET_NULL, null=True, blank=True, related_name='laureats')
    etablissement = models.CharField(max_length=300, blank=True)
    photo = models.ImageField(upload_to='laureats/', blank=True, null=True)
    mention = models.CharField(max_length=200, blank=True, help_text="Ex: 1er Prix, Mention spéciale...")

    class Meta:
        verbose_name = "Lauréat"
        verbose_name_plural = "Lauréats"
        ordering = ['annee', 'classe', 'rang']

    def __str__(self):
        return f"{self.prenom} {self.nom} — {self.get_classe_display()} {self.annee}"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"