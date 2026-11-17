#!/usr/bin/env python3
"""Convertit une note Obsidian simple en PDF imprimable, à côté de la note.

Usage : python3 outils/note-vers-pdf.py "Livrables/Manuel du propriétaire.md"

Retire la propriété du haut (---) et les commentaires Obsidian (%% … %%), puis
imprime avec Google Chrome sans tête. Couvre ce que les livrables utilisent :
titres, paragraphes, listes, cases à cocher, tableaux, gras, liens.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

STYLE = """
@page { size: Letter; margin: 18mm 18mm; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 11pt;
       line-height: 1.45; color: #1a1a1a; }
h1 { font-size: 20pt; color: #0b1712; border-bottom: 2px solid #c98a4b; padding-bottom: 4px; }
h2 { font-size: 14pt; color: #0b1712; margin-top: 18px; break-after: avoid; }
h3 { font-size: 12pt; margin-top: 12px; break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; break-inside: avoid; }
th, td { border: 1px solid #ccc; padding: 5px 7px; text-align: left; vertical-align: top; }
th { background: #f3ece4; }
ul, ol { padding-left: 22px; } li { margin: 3px 0; }
li.case { list-style: none; margin-left: -18px; }
a { color: #0b1712; }
"""


def en_ligne(texte):
    t = html.escape(texte, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"\1", t)
    t = re.sub(r"(https?://[^\s<)]+)", r'<a href="\1">\1</a>', t)
    return t


def vers_html(md):
    md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    md = re.sub(r"%%.*?%%", "", md, flags=re.S)
    sortie, liste, lignes = [], None, md.splitlines()
    i = 0

    def fermer():
        nonlocal liste
        if liste:
            sortie.append(f"</{liste}>")
            liste = None

    while i < len(lignes):
        l = lignes[i].rstrip()
        if l.startswith("|"):
            fermer()
            rangees = []
            while i < len(lignes) and lignes[i].startswith("|"):
                cellules = [c.strip() for c in lignes[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cellules):
                    rangees.append(cellules)
                i += 1
            sortie.append("<table>")
            for n, r in enumerate(rangees):
                b = "th" if n == 0 else "td"
                sortie.append("<tr>" + "".join(f"<{b}>{en_ligne(c)}</{b}>" for c in r) + "</tr>")
            sortie.append("</table>")
            continue
        m = re.match(r"(#{1,3}) (.*)", l)
        if m:
            fermer()
            n = len(m.group(1))
            sortie.append(f"<h{n}>{en_ligne(m.group(2))}</h{n}>")
        elif re.match(r"- \[[ x]\] ", l):
            if liste != "ul":
                fermer(); sortie.append("<ul>"); liste = "ul"
            sortie.append(f'<li class="case">☐ {en_ligne(l[6:])}</li>')
        elif l.startswith("- "):
            if liste != "ul":
                fermer(); sortie.append("<ul>"); liste = "ul"
            sortie.append(f"<li>{en_ligne(l[2:])}</li>")
        elif re.match(r"\d+\. ", l):
            if liste != "ol":
                fermer(); sortie.append("<ol>"); liste = "ol"
            element = re.sub(r"^\d+\. ", "", l)
            sortie.append(f"<li>{en_ligne(element)}</li>")
        elif l.strip():
            fermer()
            sortie.append(f"<p>{en_ligne(l)}</p>")
        else:
            fermer()
        i += 1
    fermer()
    return "\n".join(sortie)


def main():
    note = Path(sys.argv[1]).resolve()
    corps = vers_html(note.read_text(encoding="utf-8"))
    page = f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>{note.stem}</title><style>{STYLE}</style><body>{corps}</body></html>'
    pdf = note.with_suffix(".pdf")
    with tempfile.TemporaryDirectory() as d:
        source = Path(d) / "note.html"
        source.write_text(page, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", source.as_uri()],
                       check=True, capture_output=True)
    print(pdf)


if __name__ == "__main__":
    main()
