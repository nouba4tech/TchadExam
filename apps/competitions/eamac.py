"""Catalogue des épreuves du concours d'entrée à l'EAMAC (ASECNA, Niamey).

Épreuves des sessions 2011 à 2016 et 2023, publiées par yop.l-frii.com
(« ASECNA/CONCOURS EAMAC : voici quelques épreuves des éditions précédentes »).
Les fichiers Word de 2015 ont été convertis en PDF. Pas de corrigés publiés.
"""

PDF_ROOT = "papers/concours/eamac"
COVER_ROOT = "img/concours/eamac"

CYCLES = {
    "ing": ("Cycle ingénieur", "EAMAC · Cycle ingénieur"),
    "ing-cca": ("Cycle ingénieur", "EAMAC · Ingénieur et CCA"),
    "cca": ("Contrôleur de la circulation aérienne (CCA)", "EAMAC · Contrôleur aérien"),
    "tts": ("Technicien et technicien supérieur (T&TS)", "EAMAC · Technicien et TS"),
    "eac": ("Autres cycles (EAC)", "EAMAC · EAC"),
}
SECTION_ORDER = ["Cycle ingénieur", "Contrôleur de la circulation aérienne (CCA)",
                 "Technicien et technicien supérieur (T&TS)", "Autres cycles (EAC)"]
SUBJECTS = {"maths": "Mathématiques", "physique": "Physique", "francais": "Français", "anglais": "Anglais"}
VARIANTS = {"franceville": "centre de Franceville", "cameroun": "centre du Cameroun"}

# (année, cycle, matière, variante, fichier)
ROWS = [
    (2023, 'eac', 'maths', '', '2023-eac-maths.pdf'),
    (2023, 'eac', 'physique', '', '2023-eac-physique.pdf'),
    (2023, 'ing', 'maths', '', '2023-ing-maths.pdf'),
    (2023, 'tts', 'maths', '', '2023-tts-maths.pdf'),
    (2016, 'ing', 'maths', '', '2016-ing-maths.pdf'),
    (2016, 'ing', 'physique', '', '2016-ing-physique.pdf'),
    (2016, 'tts', 'maths', '', '2016-tts-maths.pdf'),
    (2016, 'tts', 'physique', '', '2016-tts-physique.pdf'),
    (2015, 'ing', 'anglais', '', '2015-ing-anglais.pdf'),
    (2015, 'ing', 'francais', '', '2015-ing-francais.pdf'),
    (2015, 'ing', 'maths', '', '2015-ing-maths.pdf'),
    (2015, 'ing', 'physique', '', '2015-ing-physique.pdf'),
    (2015, 'tts', 'anglais', '', '2015-tts-anglais.pdf'),
    (2015, 'tts', 'francais', '', '2015-tts-francais.pdf'),
    (2015, 'tts', 'maths', '', '2015-tts-maths.pdf'),
    (2015, 'tts', 'physique', '', '2015-tts-physique.pdf'),
    (2014, 'cca', 'maths', '', '2014-cca-maths.pdf'),
    (2014, 'cca', 'physique', '', '2014-cca-physique.pdf'),
    (2014, 'ing', 'maths', '', '2014-ing-maths.pdf'),
    (2014, 'ing', 'physique', '', '2014-ing-physique.pdf'),
    (2014, 'tts', 'maths', '', '2014-tts-maths.pdf'),
    (2014, 'tts', 'physique', '', '2014-tts-physique.pdf'),
    (2013, 'cca', 'maths', '', '2013-cca-maths.pdf'),
    (2013, 'cca', 'maths', 'cameroun', '2013-cca-maths-cameroun.pdf'),
    (2013, 'cca', 'physique', '', '2013-cca-physique.pdf'),
    (2013, 'cca', 'physique', 'cameroun', '2013-cca-physique-cameroun.pdf'),
    (2013, 'ing', 'maths', '', '2013-ing-maths.pdf'),
    (2013, 'ing', 'maths', 'cameroun', '2013-ing-maths-cameroun.pdf'),
    (2013, 'ing', 'physique', '', '2013-ing-physique.pdf'),
    (2013, 'ing', 'physique', 'cameroun', '2013-ing-physique-cameroun.pdf'),
    (2013, 'tts', 'maths', '', '2013-tts-maths.pdf'),
    (2013, 'tts', 'maths', 'cameroun', '2013-tts-maths-cameroun.pdf'),
    (2013, 'tts', 'physique', '', '2013-tts-physique.pdf'),
    (2013, 'tts', 'physique', 'cameroun', '2013-tts-physique-cameroun.pdf'),
    (2012, 'cca', 'maths', '', '2012-cca-maths.pdf'),
    (2012, 'cca', 'physique', '', '2012-cca-physique.pdf'),
    (2012, 'cca', 'physique', 'franceville', '2012-cca-physique-franceville.pdf'),
    (2012, 'ing', 'maths', '', '2012-ing-maths.pdf'),
    (2012, 'ing', 'physique', '', '2012-ing-physique.pdf'),
    (2012, 'ing', 'physique', 'franceville', '2012-ing-physique-franceville.pdf'),
    (2012, 'tts', 'maths', '', '2012-tts-maths.pdf'),
    (2012, 'tts', 'physique', '', '2012-tts-physique.pdf'),
    (2012, 'tts', 'physique', 'franceville', '2012-tts-physique-franceville.pdf'),
    (2011, 'ing-cca', 'maths', '', '2011-ing-cca-maths.pdf'),
    (2011, 'ing-cca', 'physique', '', '2011-ing-cca-physique.pdf'),
    (2011, 'tts', 'maths', '', '2011-tts-maths.pdf'),
    (2011, 'tts', 'physique', '', '2011-tts-physique.pdf'),
]


def documents():
    docs = []
    for year, cycle, subject, variant, filename in ROWS:
        section, short = CYCLES[cycle]
        title = f"{SUBJECTS[subject]} — session {year}"
        if cycle == "ing-cca":
            title += " (ingénieur et CCA)"
        if variant:
            title += f" ({VARIANTS[variant]})"
        docs.append({
            "section": section, "key": subject,
            "order": SECTION_ORDER.index(section) * 1000 + (2100 - year) * 10 + list(SUBJECTS).index(subject),
            "title": title,
            "file": f"{PDF_ROOT}/{filename}", "correction": "",
            "cover": f"{COVER_ROOT}/{filename.removesuffix('.pdf')}.png",
            "label": SUBJECTS[subject], "main": f"Session {year}", "short": short, "icon": "file-text",
        })
    return docs
