"""Icônes SVG (style trait, 24x24) pour les matières et les actions du site."""
import unicodedata

from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{size}" height="{size}" '
        'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>')

ICONES = {
    # Matières
    'maths': '<path d="M5 6h14"/><path d="M9 6v12"/><path d="M15 6v9a3 3 0 0 0 3 3"/><path d="M4 18h4"/>',
    'physique': '<circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6"/>'
                '<ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(60 12 12)"/>'
                '<ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(120 12 12)"/>',
    'chimie': '<path d="M9 3h6"/><path d="M10 3v6L4.5 18.5A1.6 1.6 0 0 0 5.9 21h12.2a1.6 1.6 0 0 0 1.4-2.5L14 9V3"/>'
              '<path d="M7 15h10"/>',
    'svt': '<path d="M11 20A7 7 0 0 1 4 13c0-5 4-9 16-9 0 12-4 16-9 16z"/><path d="M4 21c3-4 6-7 10-10"/>',
    'informatique': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8"/><path d="M12 16v4"/>'
                    '<path d="m9 8-2 2 2 2"/><path d="m15 8 2 2-2 2"/>',
    'economie': '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/><path d="M15 8h5v5"/>',
    'statistiques': '<path d="M3 21h18"/><rect x="5" y="11" width="3" height="7"/><rect x="10.5" y="6" width="3" height="12"/>'
                    '<rect x="16" y="13" width="3" height="5"/>',
    'francais': '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    'langues': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18"/>'
               '<path d="M12 3a14 14 0 0 0 0 18"/>',
    'histoire': '<path d="M3 21h18"/><path d="M4 10h16"/><path d="m12 3 8 4H4z"/>'
                '<path d="M6 10v8"/><path d="M10 10v8"/><path d="M14 10v8"/><path d="M18 10v8"/>',
    'philosophie': '<path d="M9 18h6"/><path d="M10 21h4"/>'
                   '<path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    'matiere': '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>',
    # Actions / divers
    'telecharger': '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    'correction': '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>'
                  '<path d="m9 15 2 2 4-4"/>',
    'sans-correction': '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>'
                       '<path d="M9 15h6"/>',
    'calendrier': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18"/><path d="M8 3v4"/><path d="M16 3v4"/>',
    'niveau': '<path d="m22 9-10-5L2 9l10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
    'classe': '<path d="m22 9-10-5L2 9l10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/><path d="M22 9v6"/>',
    'horloge': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'dossier': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    'filtre': '<path d="M3 5h18l-7 8v6l-4 2v-8z"/>',
    'reinitialiser': '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
    'dossier-vide': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 13h6"/>',
}

# Mots-clés (sans accents, en minuscules) -> icône
_MOTS_CLES = [
    (('math', 'algebre', 'geometr', 'analyse'), 'maths'),
    (('stat', 'proba', 'econometr', 'donnee', 'data'), 'statistiques'),
    (('phys', 'pc'), 'physique'),
    (('chim',), 'chimie'),
    (('svt', 'bio', 'vie', 'terre', 'nature'), 'svt'),
    (('info', 'algo', 'program', 'nsi', 'numerique'), 'informatique'),
    (('eco', 'gestion', 'finance', 'ses'), 'economie'),
    (('franc', 'litter', 'redaction', 'lettre'), 'francais'),
    (('anglais', 'english', 'langue', 'espagnol', 'allemand', 'arabe'), 'langues'),
    (('hist', 'geo', 'hg'), 'histoire'),
    (('philo', 'culture', 'logique'), 'philosophie'),
]


def _normaliser(texte):
    texte = unicodedata.normalize('NFKD', str(texte or ''))
    return ''.join(c for c in texte if not unicodedata.combining(c)).lower()


def cle_matiere(matiere):
    """Retourne la clé d'icône correspondant à une matière (objet Matiere ou texte)."""
    if matiere is None:
        return 'matiere'
    candidats = [_normaliser(getattr(matiere, 'code', '')), _normaliser(getattr(matiere, 'nom', matiere))]
    for texte in candidats:
        for mots, cle in _MOTS_CLES:
            if any(texte.startswith(m) or f' {m}' in texte for m in mots):
                return cle
    return 'matiere'


@register.simple_tag
def icone(nom, taille=20):
    """{% icone 'telecharger' 16 %} -> SVG inline."""
    body = ICONES.get(nom, ICONES['matiere'])
    return mark_safe(_SVG.format(size=int(taille), body=body))


@register.simple_tag
def icone_matiere(matiere, taille=24):
    """{% icone_matiere ep.matiere 24 %} -> SVG de la matière."""
    return icone(cle_matiere(matiere), taille)
