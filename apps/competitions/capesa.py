"""Catalogue des documents officiels du CAPESA (https://capesa.ensai.fr/annales/).

Source unique utilisée par la commande seed_concours_capesa et par le générateur
de couvertures (scripts/couvertures_concours.py).
"""

PDF_ROOT = "papers/concours/capesa"
COVER_ROOT = "img/concours/capesa"

# clé de dossier -> (rubrique affichée, libellé court pour la couverture)
SECTIONS = {
    "eco": ("ISE option Économie", "ISE · option Économie"),
    "maths": ("ISE option Mathématiques", "ISE · option Mathématiques"),
    "cl-as": ("ISE cycle long et Analyste Statisticien (AS)", "ISE cycle long · AS"),
}
SECTION_ORDER = ["eco", "maths", "cl-as"]

YEARS = [2026, 2025, 2024, 2023, 2022]
# Sessions 2008-2021 de l'option Mathématiques : archive publique labelprestige.github.io
# (sujets officiels à en-tête ENSEA / ISSEA / ENSAE, avec corrigés).
YEARS_BY_KEY = {"maths": list(range(2026, 2007, -1))}
JURY_YEARS = [2026, 2025, 2024]


def documents():
    """Liste ordonnée des documents : dict(section, key, title, file, correction, cover, label, main, icon)."""
    docs = []
    for s_index, key in enumerate(SECTION_ORDER):
        section, short = SECTIONS[key]
        base = s_index * 100
        for i, year in enumerate(YEARS_BY_KEY.get(key, YEARS)):
            docs.append({
                "section": section, "key": key, "order": base + i,
                "title": f"Session {year} — sujets et corrigés",
                "file": f"{PDF_ROOT}/{key}/{year}-sujets.pdf",
                "correction": f"{PDF_ROOT}/{key}/{year}-corriges.pdf",
                "cover": f"{COVER_ROOT}/{key}-{year}.png",
                "label": "Sujets et corrigés", "main": f"Session {year}", "short": short, "icon": "file-text",
            })
        for i, year in enumerate(JURY_YEARS):
            docs.append({
                "section": section, "key": key, "order": base + 50 + i,
                "title": f"Rapport du jury — session {year}",
                "file": f"{PDF_ROOT}/{key}/{year}-jury.pdf", "correction": "",
                "cover": f"{COVER_ROOT}/{key}-jury-{year}.png",
                "label": "Rapport du jury", "main": f"Session {year}", "short": short, "icon": "clipboard-list",
            })
        docs.append({
            "section": section, "key": key, "order": base + 80,
            "title": "Brochure officielle — concours 2027",
            "file": f"{PDF_ROOT}/{key}/2027-brochure.pdf", "correction": "",
            "cover": f"{COVER_ROOT}/{key}-brochure-2027.png",
            "label": "Brochure officielle", "main": "Concours 2027", "short": short, "icon": "book-open",
        })
    docs.append({
        "section": SECTIONS["cl-as"][0], "key": "cl-as", "order": 290,
        "title": "Recueil de sujets de présélection",
        "file": f"{PDF_ROOT}/cl-as/preselection-compilation.pdf", "correction": "",
        "cover": f"{COVER_ROOT}/cl-as-preselection.png",
        "label": "Recueil", "main": "Présélection", "short": SECTIONS["cl-as"][1], "icon": "layers",
    })
    return docs
