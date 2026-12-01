"""Collecte reconductible des sujets d'examen tchadiens publiés sur tchadeducation.com.

Usage (depuis la racine du projet) :
    python -I Sujets/_outils/collecte_tchadeducation.py fetch  <dossier_cache>
    python -I Sujets/_outils/collecte_tchadeducation.py build  <dossier_cache>

- fetch : lit les sitemaps du module de téléchargement (wpdmpro) et la médiathèque
          WordPress (PDF publics), puis télécharge chaque fichier gratuit dans le cache
          avec un manifeste JSON. Aucun fichier n'est écrit dans le projet.
- build : contrôle chaque PDF (en-tête, pdfinfo, texte), le classe (niveau, matière,
          année, série), élimine les doublons (SHA-256, y compris avec les fichiers déjà
          présents dans Sujets/), copie dans Sujets/<niveau>/<matiere>/<annee>/ et écrit
          source.txt, inventaire.csv et manquant.txt.

Outils externes requis : pdfinfo et pdftotext (poppler/xpdf).
Le script n'écrase jamais un fichier existant qu'il n'a pas créé lui-même.
"""
import csv
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

SITE = "https://tchadeducation.com"
UA = "Mozilla/5.0 (TchadExam collecte; usage local)"
DELAY = 0.5
WORKERS = 6
ROOT = Path(__file__).resolve().parents[1]  # .../Sujets
MARKER = ".genere_par_collecte"  # présent dans chaque dossier année créé par ce script


# --------------------------------------------------------------------------- réseau
def get(url, binary=False, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        info = {"final_url": r.geturl(), "status": r.status,
                "content_type": r.headers.get("Content-Type", ""),
                "content_disposition": r.headers.get("Content-Disposition", "")}
    return (data if binary else data.decode("utf-8", "replace")), info


def fetch(cache: Path):
    cache.mkdir(parents=True, exist_ok=True)
    files = cache / "fichiers"
    files.mkdir(exist_ok=True)
    manifest_path = cache / "manifeste.json"
    manifest = json.loads(manifest_path.read_text("utf-8")) if manifest_path.exists() else {}

    # 1. pages de téléchargement
    pages = set()
    for sm in ("wpdmpro-sitemap1.xml", "wpdmpro-sitemap2.xml"):
        xml, _ = get(f"{SITE}/{sm}")
        pages.update(u for u in re.findall(r"<loc>([^<]+)</loc>", xml) if "/download/" in u)
        time.sleep(DELAY)
    # 2. PDF publics de la médiathèque
    media = []
    page = 1
    while True:
        try:
            txt, _ = get(f"{SITE}/wp-json/wp/v2/media?mime_type=application/pdf&per_page=100"
                         f"&page={page}&_fields=id,date,title,source_url")
        except Exception:
            break
        items = json.loads(txt)
        if not isinstance(items, list) or not items:
            break
        media += items
        page += 1
        time.sleep(DELAY)

    jobs = [("page", u, None) for u in sorted(pages)]
    jobs += [("media", m["source_url"], m) for m in media]
    print(f"{len(pages)} pages de téléchargement, {len(media)} PDF de médiathèque", flush=True)

    todo = [j for j in jobs if manifest.get(j[1], {}).get("etat") not in ("ok", "pas_de_lien_gratuit")]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for i, (url, rec) in enumerate(ex.map(lambda j: process(j, files), todo), 1):
            manifest[url] = rec
            if i % 25 == 0:
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
                print(f"{i}/{len(todo)}", flush=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
    etats = {}
    for r in manifest.values():
        etats[r["etat"]] = etats.get(r["etat"], 0) + 1
    print("terminé", etats)


def process(job, files):
    kind, url, meta = job
    if True:
        rec = {"type": kind, "page_url": url, "acces": dt.date.today().isoformat()}
        try:
            if kind == "page":
                page_html, _ = get(url)
                time.sleep(DELAY)
                m = re.search(r'<meta property="og:title" content="([^"]+)"', page_html)
                h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page_html, re.S)
                rec["titre"] = html.unescape(m.group(1) if m else re.sub("<[^>]+>", "", h1.group(1)) if h1 else "").strip()
                rec["titre"] = re.sub(r"\s*[-–|]\s*Tchad Éducation\s*$", "", rec["titre"])
                links = sorted(set(html.unescape(l) for l in
                                   re.findall(r'(?:href|data-downloadurl)=["\']([^"\']*\?wpdmdl=\d+[^"\']*)["\']', page_html)
                                   if l.split("?")[0].rstrip("/") == url.rstrip("/")))
                nb = re.search(r"Nombre de fichiers\s*</[^>]+>\s*<[^>]+>\s*(\d+)", page_html)
                rec["nb_fichiers_annonce"] = int(nb.group(1)) if nb else None
                cr = re.search(r"Date de création\s*</[^>]+>\s*<[^>]+>\s*([^<]+)", page_html)
                rec["date_creation_site"] = cr.group(1).strip() if cr else None
                if not links:
                    rec["etat"] = "pas_de_lien_gratuit"
                    return url, rec
                dl_url = links[0]
                rec["wpdm_id"] = re.search(r"wpdmdl=(\d+)", dl_url).group(1)
                dl_url = re.sub(r"&refresh=[^&]*", "", dl_url)
            else:
                rec["titre"] = html.unescape(meta["title"]["rendered"]).strip()
                rec["wp_media_id"] = str(meta["id"])
                dl_url = url
            data, info = get(dl_url, binary=True, timeout=120)
            time.sleep(DELAY)
            sha = hashlib.sha256(data).hexdigest()
            out = files / sha
            out.write_bytes(data)
            rec.update({"fichier_url": dl_url, "final_url": info["final_url"],
                        "content_type": info["content_type"],
                        "content_disposition": info["content_disposition"],
                        "sha256": sha, "taille": len(data), "etat": "ok"})
        except Exception as e:  # noqa: BLE001
            rec["etat"] = "erreur"
            rec["erreur"] = repr(e)
    return url, rec


# --------------------------------------------------------------------------- classement
MATIERES = {
    "maths": "mathematiques", "francais": "francais", "anglais": "anglais",
    "philosophie": "philosophie", "histoire-geographie": "histoire-geographie",
    "physique-chimie": "physique-chimie", "svt": "svt", "biologie": "svt",
    "histoire": "histoire", "geographie": "geographie",
}
SERIES = {"a4-et-ab": "a4-ab", "c-d-et-e": "c-d-e", "c-et-e": "c-e", "c-et-d": "c-d",
          "g2-et-g3": "g2-g3", "a4": "a4", "c": "c", "d": "d"}
SUFFIXES = {"2nd-tour": "2e-tour", "2e-tour": "2e-tour", "second-tour": "2e-tour",
            "octobre": "session-octobre", "session-speciale-doctobre": "session-octobre"}


def classify_slug(slug):
    """Renvoie un dict de classement ou {'exclu': raison}."""
    m = re.fullmatch(r"(maths|histoire|geographie)-(?:au-)?bef-tchad-(\d{4})", slug)
    if m:
        return {"niveau": "bef", "matiere": MATIERES[m.group(1)], "annee": m.group(2),
                "doc": "sujet", "serie": None, "suffixe": None}
    m = re.fullmatch(r"(maths|francais|anglais|philosophie|histoire-geographie|physique-chimie|svt|biologie)"
                     r"-(sujet|corrige)-bac-tchad-serie-(.+?)-(\d{4,5})(?:-(.+))?", slug)
    if m:
        mat, kind, ser, year, suf = m.groups()
        if ser not in SERIES:
            return {"exclu": f"série non reconnue « {ser} »"}
        if suf and suf not in SUFFIXES:
            return {"exclu": f"suffixe non reconnu « {suf} »"}
        return {"niveau": "baccalaureat", "matiere": MATIERES[mat], "annee": year,
                "doc": "correction" if kind == "corrige" else "sujet",
                "serie": SERIES[ser], "suffixe": SUFFIXES.get(suf) if suf else None}
    if slug.startswith("bac-blanc"):
        return {"exclu": "bac blanc (examen d'établissement, pas un sujet d'examen national)"}
    if slug.startswith("tchad-programmes"):
        return {"exclu": "programme scolaire, pas un sujet d'examen"}
    if slug.startswith("sujets-du-bac-tchad"):
        return {"exclu": "compilation multi-années / multi-matières (année et matière non attribuables à un seul fichier)"}
    return {"exclu": "concours d'entrée (ENS, médecine, ENASTIC, ENSTP, INSTA, ONECS…), hors périmètre des examens nationaux"}


def classify_media_title(title):
    t = strip_accents(title).lower()
    m = re.fullmatch(r"(corrige )?sujet d.?\s?(maths|francais|biologie|histoire-geographie) bac "
                     r"(a4 et ab|c|d) (\d{4})(?: \((2e tour|2nd tour)\))?", t)
    if not m:
        return {"exclu": "document de médiathèque qui n'est pas un sujet d'examen identifiable"}
    corr, mat, ser, year, tour = m.groups()
    return {"niveau": "baccalaureat", "matiere": MATIERES[mat], "annee": year,
            "doc": "correction" if corr else "sujet",
            "serie": SERIES[ser.replace(" ", "-")], "suffixe": "2e-tour" if tour else None}


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def pdf_check(path):
    """Renvoie (ok, pages, texte_normalisé, message)."""
    with open(path, "rb") as f:
        if f.read(5) != b"%PDF-":
            return False, 0, "", "en-tête %PDF absent"
    try:
        info = subprocess.run(["pdfinfo", str(path)], capture_output=True, timeout=60)
    except Exception as e:  # noqa: BLE001
        return False, 0, "", f"pdfinfo impossible : {e!r}"
    out = info.stdout.decode("utf-8", "replace")
    pages = re.search(r"Pages:\s+(\d+)", out)
    if info.returncode != 0 or not pages or int(pages.group(1)) == 0:
        return False, 0, "", "pdfinfo : PDF illisible"
    if re.search(r"Encrypted:\s+yes", out) and "print:yes" not in out.replace(" ", ""):
        return False, int(pages.group(1)), "", "PDF chiffré"
    txt = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True, timeout=120)
    text = strip_accents(txt.stdout.decode("utf-8", "replace")).upper()
    return True, int(pages.group(1)), text, "ouvert sans erreur"


def verify_content(c, text):
    """Contrôle que le texte confirme niveau et année. Renvoie (statut, détail)."""
    if not text.strip():
        return "non vérifié", "aucun texte extractible (image) : contenu non contrôlé"
    year_ok = c["annee"] in text
    if c["niveau"] == "bef":
        lvl_ok = "BEF" in text or "BREVET" in text
    else:
        lvl_ok = "BAC" in text
    if year_ok and lvl_ok:
        return ("corrigé" if c["doc"] == "correction" else "sujet"), \
               f"texte contrôlé : mentionne « {c['annee']} » et le niveau"
    manque = [x for x, ok in ((f"l'année {c['annee']}", year_ok), ("le niveau", lvl_ok)) if not ok]
    return "non vérifié", "le texte ne mentionne pas " + " ni ".join(manque)


def target_name(c):
    parts = [c["doc"]]
    if c["serie"]:
        parts.append(f"serie-{c['serie']}")
    if c["suffixe"]:
        parts.append(c["suffixe"])
    return "_".join(parts) + ".pdf"


def build(cache: Path):
    manifest = json.loads((cache / "manifeste.json").read_text("utf-8"))
    today = dt.date.today().isoformat()

    # empreintes des fichiers déjà présents (hors dossiers générés)
    existing = {}
    for p in ROOT.rglob("*"):
        if p.is_file() and not (p.parent / MARKER).exists() and "_outils" not in p.parts:
            existing.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(ROOT.parent).as_posix())

    placed = {}      # sha -> chemin relatif
    rows, excl, absents, folders = [], [], [], {}
    # pages d'abord (titre plus précis), puis médiathèque
    for rec in sorted(manifest.values(), key=lambda r: (r["type"] != "page", r["page_url"])):
        src = rec["page_url"]
        if rec["type"] == "page":
            c = classify_slug(src.rstrip("/").rsplit("/", 1)[1])
        else:
            c = classify_media_title(rec.get("titre", ""))
        if "exclu" in c:
            excl.append((src, rec.get("titre", ""), c["exclu"]))
            continue
        if rec["etat"] != "ok":
            absents.append((c, src, "aucun lien de téléchargement gratuit (connexion ou achat requis)"
                            if rec["etat"] == "pas_de_lien_gratuit" else f"erreur : {rec.get('erreur')}"))
            continue
        f = cache / "fichiers" / rec["sha256"]
        ok, pages, text, msg = pdf_check(f)
        if not ok:
            absents.append((c, src, f"fichier rejeté : {msg} (type {rec.get('content_type')})"))
            continue
        if len(c["annee"]) != 4:  # année mal saisie dans l'URL (ex. 20019)
            yrs = sorted(set(re.findall(r"\b(19[89]\d|20[0-2]\d)\b", text)))
            if len(yrs) == 1:
                c["note_annee"] = f"année « {c['annee']} » de l'URL corrigée en {yrs[0]} d'après le texte du PDF"
                c["annee"] = yrs[0]
            else:
                absents.append((c, src, f"année illisible dans l'URL ({c['annee']}) et non déterminable dans le PDF"))
                continue
        statut, detail = verify_content(c, text)
        sha = rec["sha256"]
        if sha in placed or sha in existing:
            dup = placed.get(sha) or existing[sha]
            excl.append((src, rec.get("titre", ""), f"doublon (contenu identique à {dup})"))
            continue
        d = ROOT / c["niveau"] / c["matiere"] / c["annee"]
        name = target_name(c)
        dest = d / name
        if dest.exists() and not (d / MARKER).exists():
            excl.append((src, rec.get("titre", ""), f"cible {dest} déjà présente et non générée : non écrasée"))
            continue
        if dest.relative_to(ROOT.parent).as_posix() in placed.values():
            excl.append((src, rec.get("titre", ""), f"conflit de nom avec un autre document ({name})"))
            continue
        d.mkdir(parents=True, exist_ok=True)
        (d / MARKER).write_text("Dossier créé par _outils/collecte_tchadeducation.py\n", "utf-8")
        shutil.copyfile(f, dest)
        rel = dest.relative_to(ROOT.parent).as_posix()
        placed[sha] = rel
        rows.append({"année": c["annee"], "niveau": c["niveau"], "matiere": c["matiere"],
                     "document": rel, "source": src, "statut": statut, "taille": rec["taille"]})
        folders.setdefault(d, []).append((name, rec, c, statut, detail, pages))

    # source.txt
    for d, docs in folders.items():
        lines = []
        for name, rec, c, statut, detail, pages in sorted(docs):
            lines += [
                f"=== {name}",
                f"URL source      : {rec['page_url']}",
                f"URL du fichier  : {rec.get('fichier_url')}",
                f"Date d'accès    : {rec['acces']}",
                f"Titre exact     : {rec.get('titre', '')}",
                f"Identifiant     : " + (f"wpdmdl={rec['wpdm_id']}" if rec.get("wpdm_id") else f"wp-media-id={rec.get('wp_media_id')}"),
                f"Série / session : {c['serie'] or '-'} / {c['suffixe'] or 'session normale'}",
                f"Statut          : {statut}",
                f"Contrôle        : PDF ouvert ({pages} page(s)) ; {detail}",
                *( [f"Remarque        : {c['note_annee']}"] if c.get("note_annee") else [] ),
                f"SHA-256         : {rec['sha256']}",
                f"Taille          : {rec['taille']} octets",
                "Provenance      : site privé tchadeducation.com (non officiel). Document retranscrit par le",
                "                  site, pas un fac-similé de l'original ONECS / ministère. Authenticité",
                "                  à confirmer avec l'énoncé officiel.",
                "",
            ]
        (d / "source.txt").write_text("\n".join(lines), "utf-8")

    rows.sort(key=lambda r: (r["niveau"], r["matiere"], r["année"], r["document"]))
    with open(ROOT / "inventaire.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["année", "niveau", "matiere", "document", "source", "statut", "taille"])
        w.writeheader()
        w.writerows(rows)

    write_manquant(rows, absents, excl, today)
    print(f"{len(rows)} documents placés, {len(absents)} indisponibles, {len(excl)} exclus/doublons")


def ranges(years):
    years = sorted(years)
    out, start = [], None
    for i, y in enumerate(years):
        if start is None:
            start = y
        if i == len(years) - 1 or years[i + 1] != y + 1:
            out.append(f"{start}" if start == y else f"{start}-{y}")
            start = None
    return out


def write_manquant(rows, absents, excl, today):
    official = (ROOT / "_outils" / "sources_officielles.txt").read_text("utf-8")
    L = ["MANQUANT - Banque des sujets d'examen du Tchad",
         f"Généré le {today} par Sujets/_outils/collecte_tchadeducation.py",
         "Portée demandée : 1900-2026 ; CEP/CEPE, BEF, Baccalauréat ; toutes matières.",
         "Format de chaque entrée : période / niveau / matière / raison / URL testée.", "",
         official, "",
         "=" * 70,
         "B. LACUNES PAR NIVEAU ET MATIÈRE (après collecte sur tchadeducation.com)",
         "=" * 70,
         "Années de 1900 à 2026 pour lesquelles aucun sujet (session normale, toutes séries",
         "confondues) n'a été trouvé. Les sujets du Bac tchadien antérieurs à 1989 et ceux de",
         "2025-2026 ne sont publiés par aucune source consultée.", ""]
    found = {}
    for r in rows:
        found.setdefault((r["niveau"], r["matiere"]), set()).add(int(r["année"]))
    all_mats = {"baccalaureat": ["mathematiques", "francais", "anglais", "philosophie",
                                 "histoire-geographie", "physique-chimie", "svt", "arabe"],
                "bef": ["mathematiques", "francais", "anglais", "histoire", "geographie",
                        "physique-chimie", "svt", "arabe"],
                "cep": ["toutes"]}
    for niv, mats in all_mats.items():
        for mat in mats:
            have = found.get((niv, mat), set())
            miss = [y for y in range(1900, 2027) if y not in have]
            L += [f"période   : {', '.join(ranges(miss))}",
                  f"niveau    : {niv}",
                  f"matière   : {mat}",
                  "raison    : " + ("aucun document publié par les sources officielles ni par les sources "
                                    "autorisées pour ces années" if have else
                                    "aucun document trouvé pour cette matière, toutes années confondues"),
                  "URL testée: https://onecs.td/ ; https://www.education.gouv.td/ ; "
                  "https://tchadeducation.com/wpdmpro-sitemap1.xml ; https://tchadeducation.com/wpdmpro-sitemap2.xml"
                  " ; https://chadresearchportal.com/bac", ""]
    L += ["=" * 70, "C. DOCUMENTS RÉPERTORIÉS MAIS NON RÉCUPÉRÉS", "=" * 70, ""]
    for c, src, why in absents:
        L += [f"période   : {c.get('annee')}", f"niveau    : {c.get('niveau')}",
              f"matière   : {c.get('matiere')} (série {c.get('serie') or '-'}, {c.get('doc')})",
              f"raison    : {why}", f"URL testée: {src}", ""]
    if not absents:
        L += ["(aucun)", ""]
    L += ["=" * 70, "D. DOCUMENTS ÉCARTÉS (hors périmètre ou doublons)", "=" * 70, ""]
    for src, titre, why in excl:
        L += [f"- {titre or '(sans titre)'}", f"  raison : {why}", f"  URL    : {src}"]
    (ROOT / "manquant.txt").write_text("\n".join(L) + "\n", "utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("fetch", "build"):
        sys.exit(__doc__)
    {"fetch": fetch, "build": build}[sys.argv[1]](Path(sys.argv[2]))
