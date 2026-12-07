"""Make the PDFs in papers/ from papers/catalog.json and papers/src/<id>/. Every study there is made up for the game.

Run:  python src/make_papers.py            (all papers that have a papers/src/<id>/paper.md)
      python src/make_papers.py s-r01      (one paper)
Needs reportlab, matplotlib and numpy. For each paper it first runs papers/src/<id>/data.py, if there is one,
which makes the made-up data set, tables.json and the figures. It stops if a quote for the game is not in the
paper word for word, if a paper cites a study that is missing or newer, or if a term from a limited list of real names appears.
The PDFs use only the standard PDF fonts, so no font file is inside them.
"""
import json
import re
import runpy
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

PAPERS = Path(__file__).resolve().parent.parent / "papers"
NOTE = ("WRITTEN BY AI FOR A HACKATHON. MADE UP FOR THE GAME PROOF, PLEASE! This study does not exist. "
        "Its people, places, journals and numbers are invented, and no real study was used to write it.")
FOOTER = "Written by AI for a hackathon and made up for the game Proof, Please! Not a real study."
METHODS = {"test": "A test", "data": "Observational data", "estimate": "An estimate", "asked": "People were asked", "overview": "An overview"}
REAL = re.compile(r"\b(ChatGPT|GPT|OpenAI|Anthropic|Claude|Gemini|Google|Microsoft|Meta|COVID|Stanford|Harvard|Yale|MIT|Oxford|Cambridge|"
                  r"arXiv|PubMed|Altman|Hinton|WHO|IMF|Goldman|Europe|America|Asia|Africa|US|UK|EU)\b")
CITE = re.compile(r"\[@(s-[rcb]\d\d)(:n)?\]")
MARKER = re.compile(r"^\[\[(table|figure):([^|\]]+)\|([^|\]]+)(?:\|(.+))?\]\]$")

BODY = ParagraphStyle("body", fontName="Times-Roman", fontSize=10.5, leading=14.6, spaceAfter=6, alignment=TA_JUSTIFY)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=14, bulletIndent=4)
ABSTRACT = ParagraphStyle("abstract", parent=BODY, fontSize=10, leading=13.6, spaceAfter=5)
SMALL = ParagraphStyle("small", fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"), spaceAfter=3)
TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=17, leading=21, spaceBefore=6, spaceAfter=10)
AUTHORS = ParagraphStyle("authors", fontName="Times-Roman", fontSize=11.5, leading=15, spaceAfter=6)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=12, leading=15, spaceBefore=14, spaceAfter=6, keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=9, spaceAfter=4, keepWithNext=1)
H3 = ParagraphStyle("h3", fontName="Helvetica-BoldOblique", fontSize=10, leading=12.5, spaceBefore=7, spaceAfter=3, keepWithNext=1)
CAPTION = ParagraphStyle("caption", fontName="Times-Roman", fontSize=9.5, leading=12, spaceBefore=4, spaceAfter=4)
TNOTE = ParagraphStyle("tnote", fontName="Times-Italic", fontSize=8.5, leading=10.5, spaceBefore=3, spaceAfter=10)
CELL = ParagraphStyle("cell", fontName="Times-Roman", fontSize=9, leading=11)
CELL_SMALL = ParagraphStyle("cellsmall", fontName="Times-Roman", fontSize=7.6, leading=9)
REF = ParagraphStyle("ref", parent=BODY, alignment=0, leftIndent=14, firstLineIndent=-14)
WARN = ParagraphStyle("warn", fontName="Helvetica-Bold", fontSize=9, leading=12)


def surname(name):
    return name.split()[-1]


def in_text(meta, narrative):
    names = [surname(a) for a, _ in meta["authors"]]
    who = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}" if len(names) <= 3 else names[0] + " et al."
    return f"{who} ({meta['year']})" if narrative else f"({who}, {meta['year']})"


def reference(pid, meta):
    names = [f"{surname(a)}, {a[0]}." for a, _ in meta["authors"]]
    who = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
    return (f"{escape(who)} ({meta['year']}) '{escape(meta['title'])}', <i>{escape(meta['journal'])}</i>, {meta['volume']}, "
            f"article {pid}. Made up; file {pid}.pdf in this folder.")


def inline(text, catalog):
    text = escape(text)
    text = CITE.sub(lambda m: escape(in_text(catalog[m.group(1)], bool(m.group(2)))), text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)


def plain(text, catalog):
    text = CITE.sub(lambda m: in_text(catalog[m.group(1)], bool(m.group(2))), text)
    return text.replace("**", "").replace("*", "")


def load(pid):
    head, body = (PAPERS / "src" / pid / "paper.md").read_text(encoding="utf-8").split("\n---\n", 1)
    p = {"ideas": []}
    for line in head.strip().splitlines():
        key, _, value = line.partition(":")
        if key == "idea":
            p["ideas"].append(dict(zip(("idea", "stance", "found", "quote"), (x.strip() for x in value.split(" | ")))))
        else:
            p[key] = value.strip()
    p["blocks"] = []
    for b in (b.strip() for b in re.split(r"\n\s*\n", body) if b.strip()):
        while b.startswith("#") and "\n" in b:  # every heading line at the top of a block is a block of its own
            first, b = b.split("\n", 1)
            p["blocks"].append(first)
            b = b.strip()
        p["blocks"].append(b)
    p["cites"] = list(dict.fromkeys(m.group(1) for m in CITE.finditer(body)))
    return p


def check(pid, p, catalog, tables):
    meta = catalog[pid]
    assert meta["method"] in METHODS and meta["case"] in ("robots", "breath", "brain"), pid
    text = " ".join(plain(b, catalog) for b in p["blocks"])
    for i in p["ideas"]:
        assert i["stance"] in ("SUPPORTS", "REFUTES", "UNSURE"), f"{pid}: {i['stance']}"
        assert i["quote"] in text, f"{pid}: this quote is not in the paper word for word: {i['quote']}"
    for c in p["cites"]:
        assert c in catalog and c != pid and catalog[c]["year"] <= meta["year"], f"{pid} cites {c}"
    for b in p["blocks"]:
        m = MARKER.match(b)
        if m and m.group(1) == "table":
            assert m.group(2) in tables, f"{pid}: no table {m.group(2)}"
        if m and m.group(1) == "figure":
            assert (PAPERS / "src" / pid / m.group(2)).exists(), f"{pid}: no figure {m.group(2)}"
    names = [meta["title"], meta["journal"], *[a for a, _ in meta["authors"]], *meta["affiliations"], text,
             json.dumps(tables)]
    real = REAL.search(" ".join(names))
    assert not real, f"{pid}: a real name: {real.group(0)}"


def table_flow(label, t, width):
    small = t.get("small")
    style = CELL_SMALL if small else CELL
    head = [Paragraph(f"<b>{escape(h)}</b>", style) for h in t["header"]]
    rows = [[Paragraph(escape(c), style) for c in row] for row in t["rows"]]
    if "widths" in t:
        widths = [width * w / sum(t["widths"]) for w in t["widths"]]
    else:
        first = width * (0.30 if len(t["header"]) > 4 else 0.40)
        widths = [first] + [(width - first) / (len(t["header"]) - 1)] * (len(t["header"]) - 1)
    ts = [("LINEABOVE", (0, 0), (-1, 0), 1, colors.black), ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
          ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 2 if small else 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 2 if small else 3),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if not small and t["rows"] and re.match(r"(All|Any|Total)", t["rows"][-1][0]):
        ts.append(("LINEABOVE", (0, -1), (-1, -1), 0.5, colors.black))
    table = Table([head] + rows, colWidths=widths, repeatRows=1, style=TableStyle(ts))
    caption = Paragraph(f"<b>{escape(label)}.</b> {escape(t['caption'])}", CAPTION)
    note = Paragraph(escape(t["note"]), TNOTE) if t.get("note") else Spacer(1, 8)
    return [caption, table, note] if small else [KeepTogether([caption, table, note])]


def figure_flow(path, label, caption, width):
    w, h = ImageReader(str(path)).getSize()
    img = Image(str(path), width=width * 0.94, height=width * 0.94 * h / w)
    return [KeepTogether([Spacer(1, 4), img, Paragraph(f"<b>{escape(label)}.</b> {escape(caption)}", CAPTION), Spacer(1, 6)])]


def make_canvas(pid, meta):
    first = surname(meta["authors"][0][0]) + (" et al." if len(meta["authors"]) > 2 else
                                               f" and {surname(meta['authors'][1][0])}" if len(meta["authors"]) == 2 else "")

    class PaperCanvas(pdfcanvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.pages = []

        def showPage(self):
            self.pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            for state in self.pages:
                self.__dict__.update(state)
                self.setFont("Helvetica", 7.5)
                self.setFillColor(colors.HexColor("#555555"))
                if self._pageNumber > 1:
                    self.drawString(22 * mm, A4[1] - 12 * mm, f"{meta['journal']} {meta['volume']} ({meta['year']}), article {pid}")
                    self.drawRightString(A4[0] - 22 * mm, A4[1] - 12 * mm, first)
                    self.setStrokeColor(colors.HexColor("#999999"))
                    self.line(22 * mm, A4[1] - 13.5 * mm, A4[0] - 22 * mm, A4[1] - 13.5 * mm)
                self.setFont("Helvetica-Bold", 7.5)
                self.drawString(22 * mm, 11 * mm, FOOTER)
                self.setFont("Helvetica", 7.5)
                self.drawRightString(A4[0] - 22 * mm, 11 * mm, f"page {self._pageNumber} of {len(self.pages)}")
                super().showPage()
            super().save()

    return PaperCanvas


def build(pid, catalog):
    meta, p = catalog[pid], load(pid)
    folder = PAPERS / "src" / pid
    if (folder / "data.py").exists():
        runpy.run_path(str(folder / "data.py"))["main"]()
    tables = json.loads((folder / "tables.json").read_text(encoding="utf-8")) if (folder / "tables.json").exists() else {}
    check(pid, p, catalog, tables)

    doc = SimpleDocTemplate(str(PAPERS / f"{pid}.pdf"), pagesize=A4, leftMargin=22 * mm, rightMargin=22 * mm, topMargin=20 * mm,
                            bottomMargin=20 * mm, title=meta["title"], subject=NOTE, invariant=1,
                            author=", ".join(a for a, _ in meta["authors"]) + " (made-up names)")
    box = TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff3bf")), ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#b08900")),
                      ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                      ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)])
    authors = ", ".join(f"{escape(a)}<super>{','.join(map(str, aff))}</super>" for a, aff in meta["authors"])
    flow = [Table([[Paragraph(NOTE, WARN)]], colWidths=[doc.width], style=box), Spacer(1, 10),
            Paragraph(escape(f"{meta['journal']} {meta['volume']} ({meta['year']}), article {pid}  ·  Research article  ·  "
                             f"Kind of study: {METHODS[meta['method']]}"), SMALL),
            Paragraph(escape(meta["title"]), TITLE), Paragraph(authors, AUTHORS)]
    flow += [Paragraph(f"<super>{n}</super> {escape(a)}", SMALL) for n, a in enumerate(meta["affiliations"], 1)]
    flow.append(Paragraph(escape(f"Correspondence: {p['correspondence']}.  Received {p['received']}; accepted {p['accepted']}."), SMALL))
    flow.append(Spacer(1, 8))

    blocks, i = p["blocks"], 0
    if blocks[0] == "# Abstract":
        i = 1
        inner = [Paragraph("<b>Abstract</b>", H2)]
        while not blocks[i].startswith("# "):
            inner.append(Paragraph(inline(blocks[i], catalog), ABSTRACT))
            i += 1
        inner.append(Paragraph(f"<b>Keywords:</b> {escape(p['keywords'])}", ABSTRACT))
        flow.append(Table([[inner]], colWidths=[doc.width], style=TableStyle(
            [("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f3f3")), ("LEFTPADDING", (0, 0), (-1, -1), 10),
             ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)])))
    for b in blocks[i:]:
        m = MARKER.match(b)
        if b.startswith("### "):
            flow.append(Paragraph(escape(b[4:]), H3))
        elif b.startswith("## "):
            flow.append(Paragraph(escape(b[3:]), H2))
        elif b.startswith("# "):
            flow.append(Paragraph(escape(b[2:]), H1))
        elif b == "[[pagebreak]]":
            flow.append(PageBreak())
        elif b == "[[references]]":
            flow.append(Paragraph("References", H1))
            if p["cites"]:
                refs = sorted(p["cites"], key=lambda c: (surname(catalog[c]["authors"][0][0]), catalog[c]["year"]))
                flow += [Paragraph(reference(c, catalog[c]), REF) for c in refs]
            else:
                flow.append(Paragraph("This paper cites no other study.", BODY))
        elif m and m.group(1) == "table":
            flow += table_flow(m.group(3), tables[m.group(2)], doc.width)
        elif m and m.group(1) == "figure":
            flow += figure_flow(folder / m.group(2), m.group(3), m.group(4), doc.width)
        elif all(line.startswith("- ") for line in b.splitlines()):
            flow += [Paragraph(inline(line[2:], catalog), BULLET, bulletText="•") for line in b.splitlines()]
        elif all(re.match(r"\d+\. ", line) for line in b.splitlines()):
            flow += [Paragraph(inline(line.split(" ", 1)[1], catalog), BULLET, bulletText=line.split(" ", 1)[0]) for line in b.splitlines()]
        else:
            flow.append(Paragraph(inline(b, catalog), BODY))
    doc.build(flow, canvasmaker=make_canvas(pid, meta))
    words = sum(len(plain(b, catalog).split()) for b in blocks if not b.startswith("[["))
    return p, words


def merge(catalog):
    """A paper.md may set its own title, authors ('Name [1]; Name [1,2]') and affiliations ('First | Second')."""
    for f in (PAPERS / "src").glob("*/paper.md"):
        text = f.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        head = dict(line.split(": ", 1) for line in text.splitlines() if ": " in line and not line.startswith("idea:"))
        meta = catalog[f.parent.name]
        if "title" in head:
            meta["title"] = head["title"].strip()
        if "authors" in head:
            meta["authors"] = [[re.sub(r"\s*\[.*\]$", "", a).strip(), [int(x) for x in re.findall(r"\d+", re.search(r"\[(.*)\]$", a).group(1))]]
                               for a in head["authors"].split("; ")]
        if "affiliations" in head:
            meta["affiliations"] = [a.strip() for a in head["affiliations"].split(" | ")]
        assert all(1 <= n <= len(meta["affiliations"]) for _, aff in meta["authors"] for n in aff), f.parent.name
    return catalog


if __name__ == "__main__":
    catalog = merge(json.loads((PAPERS / "catalog.json").read_text(encoding="utf-8")))
    ids = sys.argv[1:] or sorted(d.name for d in (PAPERS / "src").iterdir() if (d / "paper.md").exists())
    for pid in ids:
        p, words = build(pid, catalog)
        print(f"{pid}: {words} words, {len(p['ideas'])} quotes checked, cites {', '.join(p['cites']) or 'none'}")
    built = sorted(f.stem for f in PAPERS.glob("s-*.pdf") if (PAPERS / "src" / f.stem / "paper.md").exists())
    rows = [f"| [{pid}.pdf]({pid}.pdf) | {catalog[pid]['title']} | {in_text(catalog[pid], True)} | {catalog[pid]['journal']} | "
            f"{METHODS[catalog[pid]['method']]} |" for pid in built]
    (PAPERS / "README.md").write_text(
        "# The studies of Proof, Please!\n\n**Every study in this folder is made up for the game.** The people, the places, the journals, "
        "the data and the numbers are invented. No real study was used to write them, and none of them is a source for anything outside the game.\n\n"
        "`catalog.json` lists all 30 studies. Each finished study has a folder in `src/` with its text (`paper.md`) and, for most, a script "
        "(`data.py`) that makes its made-up data, tables and figures. `python src/make_papers.py` checks the texts and makes the PDFs.\n\n"
        "| File | Title | Authors (made up) | Journal (made up) | Kind of study |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8", newline="\n")
