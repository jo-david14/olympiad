"""Archive officielle des épreuves des Olympiades ENSAE.

Les PDF sont servis comme fichiers statiques (core/static/core/epreuves/),
ce qui les garde disponibles sur Vercel, où le dossier media/ n'est pas persistant.
Pour ajouter une année : déposer les PDF sous le nom <annee>-sujet.pdf / <annee>-corrige.pdf
dans premiere/ ou terminale/, puis ajouter une ligne ci-dessous.
"""

EDITIONS = {2022: '1re édition', 2023: '2e édition', 2024: '3e édition', 2025: '4e édition', 2026: '5e édition'}

CLASSES = {'premiere': 'Première', 'terminale': 'Terminale'}

# (annee, classe, corrigé disponible)
ARCHIVE = [
    (2026, 'premiere', True),
    (2026, 'terminale', True),
    (2025, 'premiere', True),
    (2025, 'terminale', True),
    (2024, 'terminale', False),
    (2023, 'premiere', False),
    (2023, 'terminale', False),
    (2022, 'terminale', False),
]
