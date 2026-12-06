"""Catalogue des sujets des concours du supérieur au Tchad (ENS, ENASTIC, ENSTP, médecine, INSPM).

Sujets publiés gratuitement par Tchad Éducation (tchadeducation.com, rubrique Concours).
Pas de corrigés publiés. Les sujets sans année dans le document sont marqués « session non datée ».
"""

PDF_ROOT = "papers/concours/tchad"
COVER_ROOT = "img/concours/tchad"

SUBJECTS = {"maths": "Mathématiques", "pc": "Physique-chimie", "svt": "SVT", "francais": "Français", "geographie": "Géographie"}
SUBJECT_KEYS = {"maths": "maths", "pc": "physique", "svt": "svt", "francais": "francais", "geographie": "geographie"}

# clé -> (libellé court pour la couverture, pied de couverture)
COMPETITIONS = {
    "ens-ndjamena": ("ENS de N'Djaména", "Concours d'entrée en 1re année"),
    "ens-abeche": ("ENS d'Abéché", "Concours d'entrée en 1re année"),
    "ens-bongor": ("ENS de Bongor", "Concours d'entrée en 1re année"),
    "enastic-ndjamena": ("ENASTIC N'Djaména", "Concours d'entrée en 1re année"),
    "enastic-sarh-amdjarass": ("ENASTIC Sarh · Amdjarass", "Concours d'entrée en 1re année"),
    "enstp": ("ENSTP · Travaux publics", "Concours d'entrée en 1re année"),
    "med-undj": ("FSSH · Université de N'Djaména", "Médecine et pharmacie"),
    "med-unaba": ("Santé · Université d'Abéché", "Médecine et pharmacie"),
    "inspm": ("INSP de Mao · Pétrole", "Concours d'entrée en 1re année"),
    "recueil": ("Concours du supérieur", "Recueil de mathématiques"),
}

# (concours, session, matière, filière, fichier sans extension)
ROWS = [
    ('enastic-ndjamena', '2021-2022', 'maths', 'ITM', 'enastic-ndjamena-itm-maths-2021-2022'),
    ('enastic-ndjamena', '2021-2022', 'pc', 'ITM', 'enastic-itm-pc-2021-2022'),
    ('enastic-ndjamena', '2020-2021', 'pc', 'ITM', 'enastic-itm-pc-2020-2021'),
    ('enastic-ndjamena', '2019-2020', 'francais', 'ITM et MTIC', 'enastic-itm-mtic-francais-2019-2020'),
    ('enastic-ndjamena', '2019-2020', 'pc', 'ITM', 'enastic-itm-pc-2019-2020'),
    ('enastic-ndjamena', '2018-2019', 'francais', 'ITM et MTIC', 'enastic-itm-mtic-francais-2018-2019'),
    ('enastic-ndjamena', '2018-2019', 'maths', 'ITM', 'enastic-itm-maths-2018-2019'),
    ('enastic-ndjamena', '', 'maths', 'ITM', 'enastic-ndjamena-itm-maths-a1'),
    ('enastic-sarh-amdjarass', '', 'maths', 'ITM', 'enastic-itm-maths-amdjarass-sarh-a1'),
    ('enastic-sarh-amdjarass', '', 'pc', 'ITM', 'enastic-itm-pc-amdjarass-sarh-a1'),
    ('ens-abeche', '2016-2017', 'maths', 'SVT', 'epreuve-de-maths-ens-dabeche-svt-2016-2017'),
    ('ens-abeche', '2015-2016', 'francais', 'Histoire-Géographie', 'epreuve-de-francais-ens-dabeche-histoire-et-geographie-2015-2016'),
    ('ens-abeche', '2015-2016', 'geographie', '', 'epreuve-de-geographie-ens-dabeche-2015-2016'),
    ('ens-abeche', '2012-2013', 'maths', 'SVT et PC', 'epreuve-de-maths-ens-dabeche-svt-et-pc-2012-2013'),
    ('ens-bongor', '2017-2018', 'geographie', 'Géographie', 'geographie-ens-de-bongor-filiere-geographie-2017-2018'),
    ('ens-bongor', '2017-2018', 'maths', 'Maths-Info-PC', 'sujet-de-maths-ens-de-bongor-2017-2018-mi-pc'),
    ('ens-bongor', '2016-2017', 'maths', 'SVT', 'epreuve-de-maths-ens-de-bongor-2016-2017-filiere-svt'),
    ('ens-bongor', '2015-2016', 'maths', 'Maths-Info-PC', 'sujet-de-maths-ens-de-bongor-2015-2016-mi-pc'),
    ('ens-bongor', '2009', 'maths', 'Maths-Info-PC', 'epreuve-de-maths-ens-de-bongor-maths-info-pc-2009'),
    ('ens-bongor', '2009', 'pc', 'PC', 'epreuve-de-pc-ens-de-bongor-filiere-pc-2009'),
    ('ens-bongor', '', 'maths', 'Maths-Info-PC', 'epreuve-de-maths-ens-de-bongor-maths-info-pc'),
    ('ens-bongor', '', 'maths', 'SVT', 'epreuve-de-maths-ens-de-bongor-filiere-svt'),
    ('ens-bongor', '', 'pc', 'Maths-Info-PC', 'epreuve-de-pc-ens-de-bongor-maths-info-pc'),
    ('ens-bongor', '', 'svt', 'SVT', 'epreuve-de-biologie-ens-de-bongor-filiere-svt'),
    ('ens-ndjamena', '2021-2022', 'maths', 'Maths-PC', 'sujet-de-maths-ens-de-ndjamena-2021-2022-maths-pc'),
    ('ens-ndjamena', '2021-2022', 'maths', 'SVT', 'epreuve-de-maths-ens-de-ndjamena-svt-2021-2022'),
    ('ens-ndjamena', '2021-2022', 'pc', 'Maths-PC', 'epreuve-de-physique-chimie-ens-de-ndjamena-2021-2022-maths-pc'),
    ('ens-ndjamena', '2015-2016', 'pc', 'Maths-PC', 'epreuve-de-physique-chimie-ens-de-ndjamena-2015-2016-maths-pc'),
    ('ens-ndjamena', '2014-2015', 'maths', 'SVT', 'epreuve-de-maths-ens-de-ndjamena-svt-2014-2015'),
    ('ens-ndjamena', '2013-2014', 'maths', 'SVT', 'epreuve-de-maths-ens-svt-2013-2014'),
    ('ens-ndjamena', '2011-2012', 'svt', 'SVT', 'biologie-ens-de-ndjamena-filiere-svt-2011-2012'),
    ('ens-ndjamena', '', 'maths', 'Maths-PC', 'sujet-de-maths-ens-de-ndjamena-maths-pc'),
    ('enstp', '2022-2023', 'maths', '', 'epreuve-de-maths-enstp-2022-2023'),
    ('enstp', '2021-2022', 'maths', '', 'epreuve-de-maths-enstp-2021-2022'),
    ('enstp', '2021-2022', 'pc', '', 'epreuve-de-pc-enstp-tchad-2021-2022'),
    ('enstp', '2020-2021', 'pc', '', 'epreuve-de-pc-enstp-tchad-2020-2021'),
    ('enstp', '2019-2020', 'maths', '', 'epreuve-de-maths-enstp-tchad-2019-2020'),
    ('enstp', '2019-2020', 'pc', '', 'epreuve-de-pc-enstp-tchad-2019-2020'),
    ('enstp', '2018-2019', 'maths', '', 'epreuve-de-maths-enstp-tchad-2018-2019'),
    ('enstp', '2018-2019', 'pc', '', 'epreuve-de-pc-enstp-tchad-2018-2019'),
    ('enstp', '2017-2018', 'maths', '', 'epreuve-de-maths-enstp-2017-2018'),
    ('enstp', '2017-2018', 'pc', '', 'epreuve-de-pc-enstp-tchad-2017-2018'),
    ('inspm', '2016-2017', 'maths', '', 'maths-sujet-institut-national-superieur-de-petrole-de-mao-2016-2017'),
    ('inspm', '2012-2013', 'maths', '', 'maths-sujet-institut-national-superieur-de-petrole-de-mao-2012-2013'),
    ('inspm', '2009', 'maths', '', 'maths-sujet-institut-national-superieur-de-petrole-de-mao-2009'),
    ('inspm', '', 'maths', '', 'maths-sujet-institut-national-superieur-de-petrole-de-mao'),
    ('med-unaba', '2023-2024', 'maths', 'Médecine, pharmacie, nutrition', 'epreuve-de-maths-concours-medecine-biomedicale-pharmacie-et-nutrition-abeche-2023-2024'),
    ('med-unaba', '2023-2024', 'svt', 'SVT', 'epreuve-de-svt-concours-medecine-biomedicale-pharmacie-et-nutrition-abeche-2023-2024'),
    ('med-unaba', '2015-2016', 'maths', '', 'epreuve-de-maths-concours-medecine-universite-adam-barka-dabeche-2015-2016'),
    ('med-unaba', '2015', 'maths', '', 'epreuve-de-maths-concours-medecine-universite-adam-barka-dabeche-a1'),
    ('med-unaba', '', 'maths', '', 'epreuve-de-maths-concours-medecine-universite-adam-barka-dabeche-a2'),
    ('med-unaba', '', 'maths', '', 'epreuve-de-maths-concours-medecine-universite-adam-barka-dabeche-a3'),
    ('med-undj', '2023-2024', 'maths', 'Sciences biomédicales', 'epreuve-de-maths-fssh-de-luniversite-de-ndjamena-sciences-biomedicales-ophtalmologie-nutrition-et-soins-obstetricaux-2023-2024'),
    ('med-undj', '2023-2024', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2023-2024-epreuve-de-svt'),
    ('med-undj', '2023-2024', 'svt', 'SVT', 'epreuve-de-svt-fssh-de-luniversite-de-ndjamena-sciences-biomedicales-ophtalmologie-nutrition-et-soins-obstetricaux-2023-2024'),
    ('med-undj', '2022-2023', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2022-2023-epreuve-de-maths'),
    ('med-undj', '2022-2023', 'maths', 'Sciences biomédicales', 'epreuve-de-maths-fssh-de-luniversite-de-ndjamena-sciences-biomedicales-ophtalmologie-nutrition-et-soins-obstetricaux-2022-2023'),
    ('med-undj', '2022-2023', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2022-2023-epreuve-de-svt'),
    ('med-undj', '2021-2022', 'maths', 'Sciences biomédicales', 'epreuve-de-maths-fssh-de-luniversite-de-ndjamena-sciences-biomedicales-ophtalmologie-nutrition-et-soins-obstetricaux-2021-2022'),
    ('med-undj', '2021-2022', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2021-2022-epreuve-de-svt'),
    ('med-undj', '2020-2021', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2020-2021-epreuve-de-maths'),
    ('med-undj', '2020-2021', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2020-2021-epreuve-de-svt'),
    ('med-undj', '2019', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-novembre-2019-epreuve-de-maths'),
    ('med-undj', '2019', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-novembre-2019-epreuve-de-svt'),
    ('med-undj', '2018', 'maths', '', 'epreuve-de-maths-concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2018'),
    ('med-undj', '2018', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-novembre-2018-epreuve-de-svt'),
    ('med-undj', '2017', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-epreuve-de-maths'),
    ('med-undj', '2015-2016', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2015-2016-epreuve-de-maths'),
    ('med-undj', '2015-2016', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2015-2016-epreuve-de-svt'),
    ('med-undj', '2014', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-novembre-2014-epreuve-de-maths'),
    ('med-undj', '2014', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-novembre-2014-epreuve-de-svt'),
    ('med-undj', '2012-2013', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-2012-2013-epreuve-de-svt'),
    ('med-undj', '2011', 'svt', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-fevrier-2011-epreuve-de-svt'),
    ('med-undj', '', 'maths', '', 'concours-medecine-et-pharmacie-de-luniversite-de-ndjamena-epreuve-de-maths-2'),
    ('recueil', '2026', 'maths', '', 'concours-de-lonecs-tchad-2026-anciens-sujets'),
]


def documents(competition=None):
    docs = []
    for index, (comp, year, subject, track, slug) in enumerate(ROWS):
        if competition and comp != competition:
            continue
        session = f"session {year}" if year else "session non datée"
        if comp == "recueil":
            title = "Recueil des épreuves de mathématiques des concours du supérieur"
        else:
            title = f"{SUBJECTS[subject]}{f' — filière {track}' if track else ''} — {session}"
        docs.append({
            "competition": comp, "section": "", "key": SUBJECT_KEYS[subject], "order": index,
            "title": title,
            "file": f"{PDF_ROOT}/{comp}/{slug}.pdf", "correction": "",
            "cover": f"{COVER_ROOT}/{slug}.png",
            "label": SUBJECTS[subject] + (f" · {track}" if track else ""),
            "main": (year if year else "Non datée"), "short": COMPETITIONS[comp][0],
            "foot": COMPETITIONS[comp][1], "icon": "file-text",
        })
    return docs
