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


def cover_html(meta):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1200px;height:1200px;overflow:hidden}}
body{{font-family:'Segoe UI',Arial,sans-serif;color:#fff;
background:radial-gradient(circle at 80% 15%, rgba(255,255,255,.18) 0 160px, transparent 161px),
linear-gradient(150deg,{meta['couleur']} 0%,#0b1220 85%);display:flex;flex-direction:column;justify-content:space-between;
padding:90px;box-sizing:border-box}}
.cat{{font-size:30px;letter-spacing:.25em;text-transform:uppercase;opacity:.9}}
h1{{font-size:88px;line-height:1.05;margin:0 0 30px;font-weight:800}}
.acc{{font-size:38px;line-height:1.3;opacity:.95}}
.foot{{display:flex;justify-content:space-between;align-items:center;font-size:30px}}
.badge{{background:#fff;color:#0b1220;border-radius:60px;padding:18px 38px;font-weight:800;font-size:36px}}
</style></head><body><div class="cat">Formation · {html.escape(meta['categorie'])}</div>
<div><h1>{html.escape(meta.get('titre_court', meta['titre']))}</h1><div class="acc">{html.escape(meta['accroche'])}</div></div>
<div class="foot"><span>{AUTEUR}</span><span class="badge">Guide PDF</span></div></body></html>"""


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
        run_edge(["--no-pdf-header-footer", f"--print-to-pdf={pdf}", g.as_uri()])
        run_edge([f"--screenshot={png}", "--window-size=1200,1200", "--hide-scrollbars", c.as_uri()])
        if not pdf.exists() or pdf.read_bytes()[:5] != b"%PDF-":
            sys.exit(f"échec PDF : {slug}")
        if not png.exists():
            sys.exit(f"échec couverture : {slug}")
        static_dir = BASE.parents[1] / "static" / "img" / "formations"  # servi par le site
        static_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(png, static_dir / f"{slug}.png")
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
