"""Génère les couvertures des documents de concours (static/img/concours/).

Usage : python scripts/couvertures_concours.py
Rendu par Microsoft Edge en mode sans interface, comme les couvertures des formations.
Icônes Lucide (https://lucide.dev, licence ISC).
"""

import html
import subprocess
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "static" / "img" / "concours"
EDGE = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]
ICONS = {
    'file-text': '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z" /> <path d="M14 2v5a1 1 0 0 0 1 1h5" /> <path d="M10 9H8" /> <path d="M16 13H8" /> <path d="M16 17H8" />',
    'clipboard-list': '<rect width="8" height="4" x="8" y="2" rx="1" ry="1" /> <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /> <path d="M12 11h4" /> <path d="M12 16h4" /> <path d="M8 11h.01" /> <path d="M8 16h.01" />',
    'book-open': '<path d="M12 5v16" /> <path d="M20.001 19A2 2 0 0 0 22 17V5a2 2 0 0 0-1.999-2L16 3.002A5 5 0 0 0 12 5a5 5 0 0 0-4-2H4a2 2 0 0 0-2 2v12a2 2 0 0 0 1.999 2H8a5 5 0 0 1 4 2 5 5 0 0 1 4-2z" />',
}

# (fichier, concours, intitulé, ligne principale, icône)
COVERS = [
    ("ise-eco/2026.png", "Concours ISE · option Économie", "Sujets et corrigés", "Session 2026", "file-text"),
    ("ise-eco/2025.png", "Concours ISE · option Économie", "Sujets et corrigés", "Session 2025", "file-text"),
    ("ise-eco/2024.png", "Concours ISE · option Économie", "Sujets et corrigés", "Session 2024", "file-text"),
    ("ise-eco/2023.png", "Concours ISE · option Économie", "Sujets et corrigés", "Session 2023", "file-text"),
    ("ise-eco/rapport-jury-2025.png", "Concours ISE · option Économie", "Rapport du jury", "Session 2025", "clipboard-list"),
    ("ise-eco/rapport-jury-2024.png", "Concours ISE · option Économie", "Rapport du jury", "Session 2024", "clipboard-list"),
    ("ise-eco/brochure-2027.png", "Concours ISE · option Économie", "Brochure officielle", "Concours 2027", "book-open"),
]


def cover_html(contest, label, main, icon):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:600px;height:800px;overflow:hidden}}
body{{font-family:'Segoe UI',Arial,sans-serif;background:#eaf3ff;color:#09245d;box-sizing:border-box;
padding:56px 52px;display:flex;flex-direction:column;justify-content:space-between;border-top:14px solid #1762d1}}
.contest{{font-size:24px;font-weight:700;color:#1762d1}}
.tile{{display:grid;place-items:center;width:112px;height:112px;margin:56px 0 40px;border-radius:24px;background:#1762d1}}
.tile svg{{width:62px;height:62px}}
.label{{font-size:30px;font-weight:600;color:#3b4f6e}}
h1{{font-size:78px;line-height:1.02;margin:10px 0 0;font-weight:800;letter-spacing:-1px}}
.foot{{padding-top:24px;border-top:2px solid #c9dcf9;font-size:21px;color:#3b4f6e}}
.foot strong{{color:#09245d}}
</style></head><body>
<div><div class="contest">{html.escape(contest)}</div>
<div class="tile"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.75" stroke-linecap="round"
stroke-linejoin="round">{ICONS[icon]}</svg></div>
<div class="label">{html.escape(label)}</div><h1>{html.escape(main)}</h1></div>
<div class="foot">ENSEA · ENSAE · ISSEA · ENEAM<br><strong>TchadExam</strong></div>
</body></html>"""


def main():
    edge = next((str(p) for p in EDGE if p.exists()), None)
    if not edge:
        raise SystemExit("Microsoft Edge introuvable.")
    with tempfile.TemporaryDirectory() as tmp:
        for name, contest, label, main_line, icon in COVERS:
            page = Path(tmp) / "cover.html"
            page.write_text(cover_html(contest, label, main_line, icon), "utf-8")
            target = OUT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profil",
                            f"--screenshot={target}", "--window-size=600,800", page.as_uri()],
                           capture_output=True, timeout=120)
            print(("ok  " if target.exists() else "ÉCHEC ") + name)


if __name__ == "__main__":
    main()
