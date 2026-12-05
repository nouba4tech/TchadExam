"""Génère les produits des formations à partir des sources Markdown.

Usage (depuis la racine du projet) :
    python -I produits/formations/_outils/build.py

Pour chaque fichier produits/formations/contenu/<slug>.md :
  - dist/<slug>.pdf                 : le guide vendu sur Maketou (HTML imprimé par Edge)
  - dist/couvertures/<slug>.png     : couverture carrée 1200x1200 pour Maketou et les réseaux
  - catalogue.json                  : métadonnées + programme (modules/leçons) lus par
                                      `python manage.py seed_formations`

Format d'un fichier source :
    ---
    titre: ...
    slug: ...
    categorie: ...
    prix: 5000
    resume: ... (280 caractères max)
    description: ...
    couleur: #1f6feb
    accroche: texte court pour la couverture
    ---
    # Titre affiché
    ## Module 1 : ...
    ### Leçon ...
    texte Markdown (paragraphes, listes -, 1., **gras**, *italique*, `code`, > citation, ``` blocs)
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "contenu"
DIST = BASE / "dist"
EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]
AUTEUR = "NOUBASRA SAMUEL"
BOUTIQUE = "https://noubasra-samuel.mymaketou.shop/fr"


# ----------------------------------------------------------------- Markdown minimal
def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    return t


def md_to_html(md):
    out, para, lst, in_code, code = [], [], None, False, []

    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            tag, items = lst
            out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{tag}>")
            lst = None

    for raw in md.splitlines():
        line = raw.rstrip()
        if line.startswith("```"):
            if in_code:
                out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
                code, in_code = [], False
            else:
                flush()
                in_code = True
            continue
        if in_code:
            code.append(raw)
            continue
        if not line.strip():
            flush()
            continue
        m = re.match(r"(#{1,4}) (.*)", line)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            continue
        if line.startswith("> "):
            flush()
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>")
            continue
        m = re.match(r"\s*(?:[-*]|(\d+)\.) (.*)", line)
        if m:
            if para:
                flush()
            tag = "ol" if m.group(1) else "ul"
            if not lst or lst[0] != tag:
                flush()
                lst = (tag, [])
            lst[1].append(m.group(2))
            continue
        if lst and raw.startswith("  "):
            lst[1][-1] += " " + line.strip()
            continue
        para.append(line.strip())
    flush()
    return "\n".join(out)


def parse(path):
    text = path.read_text("utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        sys.exit(f"{path.name} : en-tête --- manquant")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["prix"] = int(meta["prix"])
    if len(meta["resume"]) > 280:
        sys.exit(f"{path.name} : résumé > 280 caractères")
    return meta, m.group(2)


def programme(body):
    """Extrait modules (##) et leçons (###) avec durée de lecture estimée."""
    modules, cur_mod, cur_les = [], None, None
    for line in body.splitlines():
        if line.startswith("## "):
            cur_mod = {"titre": re.sub(r"^Module \d+\s*[:—-]\s*", "", line[3:]).strip(), "lecons": []}
            modules.append(cur_mod)
            cur_les = None
        elif line.startswith("### ") and cur_mod is not None:
            cur_les = {"titre": line[4:].strip(), "texte": []}
            cur_mod["lecons"].append(cur_les)
        elif cur_les is not None:
            cur_les["texte"].append(line)
    first = True
    for mod in modules:
        for les in mod["lecons"]:
            txt = "\n".join(les.pop("texte")).strip()
            mots = len(txt.split())
            les["duree_minutes"] = max(5, round(mots / 180) + 5)  # lecture + exercice
            # Seule la première leçon (extrait gratuit) est exportée : le reste est payant.
            les["apercu"] = txt if first else ""
            first = False
    return modules


# ----------------------------------------------------------------- rendu
CSS = """
@page { size: A4; margin: 18mm 17mm 20mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; color:#1d2433; font-size: 11pt; line-height:1.55; }
.cover { height: 255mm; display:flex; flex-direction:column; justify-content:center; padding: 0 8mm;
         background: linear-gradient(160deg, var(--c) 0%, #0b1220 100%); color:#fff; margin:-18mm -17mm 0;
         page-break-after: always; }
.cover .cat { text-transform:uppercase; letter-spacing:.2em; font-size:10pt; opacity:.85 }
.cover h1 { font-size: 30pt; line-height:1.15; margin:.4em 0 .3em; color:#fff; border:0 }
.cover .acc { font-size: 14pt; opacity:.92; max-width: 140mm }
.cover .aut { margin-top: 30mm; font-size: 11pt; opacity:.85 }
h1 { font-size: 22pt; color: var(--c); }
h2 { font-size: 17pt; color: var(--c); border-bottom: 2px solid var(--c); padding-bottom: 3pt;
     margin-top: 26pt; page-break-before: always; }
h3 { font-size: 13pt; margin-top: 18pt; color:#0b1220 }
h4 { font-size: 11.5pt; margin-top: 12pt; }
p, li { text-align: justify; }
blockquote { border-left: 4px solid var(--c); background:#f3f6fb; margin: 10pt 0; padding: 8pt 12pt; }
pre { background:#0b1220; color:#e6edf3; padding:10pt; border-radius:6px; white-space:pre-wrap; font-size:9.5pt }
code { font-family: Consolas, monospace; font-size: 9.5pt; background:#eef2f7; padding:0 3px; border-radius:3px }
pre code { background: none; padding:0 }
.toc { margin-top: 18pt; background:#f6f8fb; border-radius:8px; padding: 6pt 16pt 10pt; }
.toc h3 { color: var(--c); }
.toc > ol > li { margin-bottom: 6pt; }
.toc ul { font-size: 10pt; color:#3b4456; margin-top: 2pt; }
.legal { font-size: 8.5pt; color:#5b6475; margin-top: 30pt; border-top:1px solid #d0d7e2; padding-top: 6pt }
"""


def sommaire(body):
    items = []
    for mod in programme(body):
        lecons = "".join(f"<li>{inline(l['titre'])}</li>" for l in mod["lecons"])
        items.append(f"<li><strong>{inline(mod['titre'])}</strong><ul>{lecons}</ul></li>")
    return f'<div class="toc"><h3>Sommaire</h3><ol>{"".join(items)}</ol></div>'


def guide_html(meta, body):
    corps = md_to_html(body).replace("<h2>", sommaire(body) + "<h2>", 1)
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>{html.escape(meta['titre'])}</title><style>:root{{--c:{meta['couleur']}}}{CSS}</style></head><body>
<section class="cover"><div class="cat">{html.escape(meta['categorie'])} · Formation</div>
<h1>{html.escape(meta['titre'])}</h1><div class="acc">{html.escape(meta['accroche'])}</div>
<div class="aut">{AUTEUR} · {BOUTIQUE}</div></section>
{corps}
<p class="legal">© {AUTEUR}. Usage personnel réservé à l'acheteur ; reproduction et revente interdites.
Les marques citées (Canva, CapCut, Claude, etc.) appartiennent à leurs propriétaires respectifs ; cette
formation est indépendante et n'est ni affiliée ni approuvée par eux. Les outils évoluent vite : vérifiez
les fonctionnalités et les tarifs sur leurs sites officiels.</p>
</body></html>"""


# Icônes Lucide (https://lucide.dev, licence ISC) affichées sur les couvertures.
COVER_ICONS = {
    'ia-au-quotidien': '<path d="M12 13h4" /> <path d="M12 18h6a2 2 0 0 1 2 2v1" /> <path d="M12 8h8" /> <path d="M12 9a4.17 4.17 0 0 1-3 4" /> <path d="M16 8V5a2 2 0 0 1 2-2" /> <path d="M6 18a4 4 0 0 1-2-7.465" /> <path d="M6.004 5.125a4 4 0 0 0-2.526 5.77" /> <path d="M6.294 6.294A3 3 0 1 1 12 5v13a4 4 0 1 1-7.967-.518" /> <circle cx="16" cy="13" r=".5" fill="currentColor" /> <circle cx="18" cy="3" r=".5" fill="currentColor" /> <circle cx="20" cy="21" r=".5" fill="currentColor" /> <circle cx="20" cy="8" r=".5" fill="currentColor" />',
    'prompt-engineering': '<path d="M22 17a2 2 0 0 1-2 2H6.828a2 2 0 0 0-1.414.586l-2.202 2.202A.71.71 0 0 1 2 21.286V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2z" /> <path d="M7 11h10" /> <path d="M7 15h6" /> <path d="M7 7h8" />',
    'maitriser-claude': '<path d="M12 8V4H8" /> <rect width="16" height="12" x="4" y="8" rx="2" /> <path d="M2 14h2" /> <path d="M20 14h2" /> <path d="M15 13v2" /> <path d="M9 13v2" />',
    'art-oratoire': '<path d="M12 19v3" /> <path d="M19 10v2a7 7 0 0 1-14 0v-2" /> <rect x="9" y="2" width="6" height="13" rx="3" />',
    'ecommerce-afrique': '<path d="m2.05 2.05 1.099-.028a1 1 0 0 1 1.008.815l2.69 14.347A1 1 0 0 0 7.83 18H18" /> <path d="M4.563 5h16.435a1 1 0 0 1 .981 1.204l-1.026 6.226A2 2 0 0 1 18.962 14H6.25" /> <circle cx="18" cy="20" r="2" /> <circle cx="8" cy="20" r="2" />',
    'dropshipping-afrique': '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z" /> <path d="M12 22V12" /> <polyline points="3.29 7 12 12 20.71 7" /> <path d="m7.5 4.27 9 5.15" />',
    'growth-hacking': '<path d="M16 7h6v6" /> <path d="m22 7-8.5 8.5-5-5L2 17" />',
    'cybersecurite-essentielle': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z" /> <path d="m9 12 2 2 4-4" />',
    'canva-zero-a-pro': '<path d="M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8z" /> <circle cx="13.5" cy="6.5" r=".5" fill="currentColor" /> <circle cx="17.5" cy="10.5" r=".5" fill="currentColor" /> <circle cx="6.5" cy="12.5" r=".5" fill="currentColor" /> <circle cx="8.5" cy="7.5" r=".5" fill="currentColor" />',
    'capcut-montage-video': '<path d="m12.296 3.464 3.02 3.956" /> <path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3z" /> <path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" /> <path d="m6.18 5.276 3.1 3.899" />',
}


def cover_html(meta):
    """Couverture sobre aux couleurs de TchadExam : fond uni, icône, typographie nette."""
    icon = COVER_ICONS.get(meta["slug"], "")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1200px;height:1200px;overflow:hidden}}
body{{font-family:'Segoe UI',Arial,sans-serif;background:#0b1730;color:#fff;box-sizing:border-box;
padding:96px;display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:flex;align-items:center;gap:22px;font-size:30px;font-weight:600;color:#9fb6d9}}
.tile{{display:grid;place-items:center;width:150px;height:150px;border-radius:28px;background:#1762d1}}
.tile svg{{width:84px;height:84px}}
h1{{font-size:96px;line-height:1.04;margin:56px 0 28px;font-weight:800;letter-spacing:-1px}}
.acc{{font-size:38px;line-height:1.35;color:#c7d2e3;max-width:960px}}
.foot{{display:flex;justify-content:space-between;align-items:center;padding-top:36px;border-top:2px solid rgba(255,255,255,.14);
font-size:30px;color:#c7d2e3}}
.foot strong{{color:#fff}}
.badge{{border:2px solid #fff;color:#fff;border-radius:12px;padding:14px 30px;font-weight:700;font-size:32px}}
</style></head><body>
<div><div class="tile"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.75" stroke-linecap="round"
stroke-linejoin="round">{icon}</svg></div>
<h1>{html.escape(meta.get('titre_court', meta['titre']))}</h1><div class="acc">{html.escape(meta['accroche'])}</div></div>
<div class="foot"><span><strong>TchadExam</strong> · {html.escape(meta['categorie'])} · {AUTEUR}</span><span class="badge">Guide PDF</span></div>
</body></html>"""


def banner_html(meta):
    """Bandeau des cartes du site (format 1200x480) : icône, titre court, catégorie."""
    icon = COVER_ICONS.get(meta["slug"], "")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1200px;height:480px;overflow:hidden}}
body{{font-family:'Segoe UI',Arial,sans-serif;background:#eaf3ff;color:#09245d;box-sizing:border-box;
padding:0 80px;display:flex;align-items:center;gap:56px}}
.tile{{flex-shrink:0;display:grid;place-items:center;width:180px;height:180px;border-radius:32px;background:#1762d1}}
.tile svg{{width:100px;height:100px}}
.cat{{font-size:30px;font-weight:700;color:#1762d1;margin-bottom:14px}}
h1{{font-size:76px;line-height:1.05;margin:0;font-weight:800;letter-spacing:-1px}}
</style></head><body>
<div class="tile"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.75" stroke-linecap="round"
stroke-linejoin="round">{icon}</svg></div>
<div><div class="cat">{html.escape(meta['categorie'])}</div><h1>{html.escape(meta.get('titre_court', meta['titre']))}</h1></div>
</body></html>"""


def edge():
    for p in EDGE_CANDIDATES:
        if p.exists():
            return str(p)
    sys.exit("Microsoft Edge introuvable : requis pour l'export PDF/PNG")


def run_edge(args):
    prof = DIST / "_edge_profile"
    subprocess.run([edge(), "--headless=new", "--disable-gpu", "--no-first-run",
                    f"--user-data-dir={prof}", *args], capture_output=True, timeout=180)


def main():
    only_covers = "--couvertures" in sys.argv
    (DIST / "couvertures").mkdir(parents=True, exist_ok=True)
    tmp = DIST / "_html"
    tmp.mkdir(exist_ok=True)
    catalogue = []
    for i, path in enumerate(sorted(SRC.glob("*.md")), 1):
        meta, body = parse(path)
        slug = meta["slug"]
        g = tmp / f"{slug}.html"
        g.write_text(guide_html(meta, body), "utf-8")
        c = tmp / f"{slug}_cover.html"
        c.write_text(cover_html(meta), "utf-8")
        pdf = DIST / f"{slug}.pdf"
        png = DIST / "couvertures" / f"{slug}.png"
        if not only_covers:
            run_edge(["--no-pdf-header-footer", f"--print-to-pdf={pdf}", g.as_uri()])
        run_edge([f"--screenshot={png}", "--window-size=1200,1200", "--hide-scrollbars", c.as_uri()])
        if not pdf.exists() or pdf.read_bytes()[:5] != b"%PDF-":
            sys.exit(f"échec PDF : {slug}")
        if not png.exists():
            sys.exit(f"échec couverture : {slug}")
        static_dir = BASE.parents[1] / "static" / "img" / "formations"  # bandeaux des cartes du site
        static_dir.mkdir(parents=True, exist_ok=True)
        b = tmp / f"{slug}_banner.html"
        b.write_text(banner_html(meta), "utf-8")
        run_edge([f"--screenshot={static_dir / f'{slug}.png'}", "--window-size=1200,480", "--hide-scrollbars", b.as_uri()])
        mods = programme(body)
        mots = len(re.sub(r"[#*`>-]", " ", body).split())
        catalogue.append({**{k: meta[k] for k in ("titre", "slug", "categorie", "prix", "resume", "description")},
                          "lien_maketou": meta.get("lien_maketou", ""),
                          "pdf": f"produits/formations/dist/{slug}.pdf",
                          "couverture": f"produits/formations/dist/couvertures/{slug}.png",
                          "mots": mots, "modules": mods})
        print(f"{i:2}. {slug}: {mots} mots, {len(mods)} modules, {pdf.stat().st_size // 1024} Ko")
    # conserver les liens Maketou déjà saisis dans catalogue.json
    cat_path = BASE / "catalogue.json"
    if cat_path.exists():
        old = {c["slug"]: c.get("lien_maketou", "") for c in json.loads(cat_path.read_text("utf-8"))}
        for c in catalogue:
            c["lien_maketou"] = c["lien_maketou"] or old.get(c["slug"], "")
    cat_path.write_text(json.dumps(catalogue, ensure_ascii=False, indent=2), "utf-8")
    shutil.rmtree(DIST / "_edge_profile", ignore_errors=True)
    print(f"catalogue.json : {len(catalogue)} formations")


if __name__ == "__main__":
    main()
