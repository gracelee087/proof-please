"""Make the news PDFs in news/ from news/src/<id>.md and news/outlets.json. Every article, newspaper and person is made up for the game.

Run:  python src/make_news.py            (all articles)
      python src/make_news.py n-r1       (one article)
An article reports studies from papers/ (header line 'reports:'). The builder stops if a reported study is missing,
if a quote for the game is not in the article word for word, or if a real name slipped in.
The PDFs use only the standard PDF fonts, so no font file is inside them.
"""
import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import BaseDocTemplate, Frame, FrameBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
NEWS, PAPERS = ROOT / "news", ROOT / "papers"
NOTE = ("WRITTEN BY AI FOR A HACKATHON. MADE UP FOR THE GAME PROOF, PLEASE! This article, its newspaper and its people are invented. "
        "The studies that it reports are made up as well; they are in the papers folder.")
REAL = re.compile(r"\b(ChatGPT|GPT|OpenAI|Anthropic|Claude|Gemini|Google|Microsoft|Meta|COVID|Stanford|Harvard|Yale|MIT|Oxford|Cambridge|"
                  r"arXiv|PubMed|Altman|Hinton|WHO|IMF|Goldman|Europe|America|Asia|Africa|US|UK|EU|Christmas|Easter)\b")
M = 18 * mm
WARN = ParagraphStyle("warn", fontName="Helvetica-Bold", fontSize=8.5, leading=11)
SMALL = ParagraphStyle("small", fontName="Helvetica", fontSize=8, leading=10, textColor=colors.HexColor("#444444"))
SECTION = ParagraphStyle("section", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=colors.HexColor("#7a7a7a"), spaceBefore=8)
STAND = ParagraphStyle("stand", fontName="Times-Italic", fontSize=13, leading=17, spaceAfter=6)
BYLINE = ParagraphStyle("byline", fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#333333"), spaceAfter=4)
BODY = ParagraphStyle("body", fontName="Times-Roman", fontSize=10.2, leading=13.6, spaceAfter=5, alignment=TA_JUSTIFY)
SUBHEAD = ParagraphStyle("subhead", fontName="Helvetica-Bold", fontSize=9.5, leading=12, spaceBefore=6, spaceAfter=3, keepWithNext=1)
PULL = ParagraphStyle("pull", fontName="Times-BoldItalic", fontSize=13, leading=16.5, spaceBefore=6, spaceAfter=8, leftIndent=6,
                      borderPadding=(4, 0, 4, 6), borderColor=colors.HexColor("#999999"), borderWidth=0)
BOXTEXT = ParagraphStyle("boxtext", fontName="Helvetica", fontSize=8, leading=10.5)


def load(path):
    head, body = path.read_text(encoding="utf-8").split("\n---\n", 1)
    a = {"ideas": [], "id": path.stem}
    for line in head.strip().splitlines():
        key, _, value = line.partition(":")
        if key == "idea":
            a["ideas"].append(dict(zip(("idea", "stance", "found", "quote"), (x.strip() for x in value.split(" | ")))))
        else:
            a[key.strip()] = value.strip()
    a["reports"] = [r for r in a.get("reports", "").split(", ") if r]
    a["blocks"] = []
    for b in (b.strip() for b in re.split(r"\n\s*\n", body)):
        if b.startswith("## ") and "\n" in b:  # a subheading and the text that follows it
            a["blocks"] += [x.strip() for x in b.split("\n", 1)]
        elif b:
            a["blocks"].append(b)
    return a


def plain(b):
    return re.sub(r"^(## |> )", "", b).replace("**", "").replace("*", "")


def inline(text):
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)


def check(a, outlets, catalog):
    assert a["outlet"] in outlets, f"{a['id']}: no outlet {a['outlet']}"
    for r in a["reports"]:
        assert r in catalog, f"{a['id']}: reports {r}, which is not in papers/catalog.json"
        assert catalog[r]["year"] <= int(a["date"][-4:]), f"{a['id']}: reports {r} from {catalog[r]['year']}, after the article"
    text = " ".join(plain(b) for b in a["blocks"])
    for i in a["ideas"]:
        assert i["stance"] in ("SUPPORTS", "REFUTES", "UNSURE"), f"{a['id']}: {i['stance']}"
        assert i["quote"] in text, f"{a['id']}: this quote is not in the article word for word: {i['quote']}"
    real = REAL.search(" ".join([a["headline"], a["standfirst"], a["byline"], text]))
    assert not real, f"{a['id']}: a real name: {real.group(0)}"


def masthead(o, width):
    style = ParagraphStyle("mast", fontName=o["font"], fontSize=o["size"], leading=o["size"] * 1.15, textColor=colors.HexColor(o["colour"]))
    inner = [Paragraph(escape(o["name"]), style),
             Paragraph(escape(o["tagline"]), ParagraphStyle("tag", fontName="Helvetica", fontSize=8.5, leading=11,
                                                            textColor=colors.white if o["band"] else colors.HexColor("#555555")))]
    ts = [("LEFTPADDING", (0, 0), (-1, -1), 8 if o["band"] else 0), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
          ("LINEBELOW", (0, 0), (-1, -1), 2, colors.HexColor(o["band"] or o["colour"]))]
    if o["band"]:
        ts.append(("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(o["band"])))
    return Table([[inner]], colWidths=[width], style=TableStyle(ts))


def build(a, outlets, catalog):
    o = outlets[a["outlet"]]
    width = A4[0] - 2 * M
    head_style = ParagraphStyle("head", fontName="Helvetica-Bold" if o["caps"] else "Times-Bold", fontSize=26 if o["caps"] else 25,
                                leading=29 if o["caps"] else 28.5, spaceBefore=4, spaceAfter=6)
    box = TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff3bf")), ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#b08900")),
                      ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                      ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)])
    header = [Table([[Paragraph(NOTE, WARN)]], colWidths=[width], style=box), Spacer(1, 8), masthead(o, width),
              Paragraph(escape(a["date"]), SMALL),
              Paragraph(escape(a["section"].upper()), SECTION),
              Paragraph(escape(a["headline"].upper() if o["caps"] else a["headline"]), head_style),
              Paragraph(inline(a["standfirst"]), STAND), Paragraph(escape(a["byline"]), BYLINE)]
    height = sum(f.wrap(width, A4[1])[1] + getattr(f, "style", None).spaceBefore + getattr(f, "style", None).spaceAfter
                 if isinstance(f, Paragraph) else f.wrap(width, A4[1])[1] for f in header) + 14
    gap, colw = 7 * mm, (width - 7 * mm) / 2
    top = A4[1] - M
    body_top = top - height
    first = [Frame(M, body_top, width, height, id="head", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
             Frame(M, M + 6 * mm, colw, body_top - M - 6 * mm, id="c1", leftPadding=0, rightPadding=0),
             Frame(M + colw + gap, M + 6 * mm, colw, body_top - M - 6 * mm, id="c2", leftPadding=0, rightPadding=0)]
    later = [Frame(M, M + 6 * mm, colw, top - M - 6 * mm, id="d1", leftPadding=0, rightPadding=0),
             Frame(M + colw + gap, M + 6 * mm, colw, top - M - 6 * mm, id="d2", leftPadding=0, rightPadding=0)]

    def foot(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#999999"))
        canvas.line(M + colw + gap / 2, M + 8 * mm, M + colw + gap / 2, (body_top if doc.page == 1 else top) - 2)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.drawString(M, M - 2 * mm, f"Written by AI for a hackathon and made up for the game Proof, Please! {o['name'].title() if o['caps'] else o['name']} is not a real newspaper.")
        canvas.setFont("Helvetica", 7.5)
        canvas.drawRightString(A4[0] - M, M - 2 * mm, f"{a['id']} · page {doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(str(NEWS / f"{a['id']}.pdf"), pagesize=A4, title=a["headline"], author=a["byline"] + " (made up)", subject=NOTE, invariant=1,
                          pageTemplates=[PageTemplate("first", first, onPage=foot, autoNextPageTemplate="later"), PageTemplate("later", later, onPage=foot)])
    flow = header + [FrameBreak()]
    for b in a["blocks"]:
        if b.startswith("## "):
            flow.append(Paragraph(escape(b[3:]), SUBHEAD))
        elif b.startswith("> "):
            flow.append(Paragraph(inline(b[2:]), PULL))
        else:
            flow.append(Paragraph(inline(b), BODY))
    if a["reports"]:
        lines = "<br/>".join(escape(f"{catalog[r]['title']} ({catalog[r]['journal']}, {catalog[r]['year']}). File {r}.pdf") for r in a["reports"])
        flow += [Spacer(1, 6), Table([[Paragraph("<b>The studies behind this article</b> (made up, in the papers folder)<br/>" + lines, BOXTEXT)]],
                                     colWidths=[colw], style=TableStyle([("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#777777")),
                                                                         ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f3f3")),
                                                                         ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]))]
    doc.build(flow)


def merged_catalog():
    """The study list, with titles set in each paper.md (as src/make_papers.py does)."""
    sys.path.insert(0, str(ROOT / "src"))
    from make_papers import merge
    return merge(json.loads((PAPERS / "catalog.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    outlets = json.loads((NEWS / "outlets.json").read_text(encoding="utf-8"))
    catalog = merged_catalog()
    ids = sys.argv[1:] or sorted(p.stem for p in (NEWS / "src").glob("*.md"))
    articles = []
    for nid in ids:
        a = load(NEWS / "src" / f"{nid}.md")
        check(a, outlets, catalog)
        build(a, outlets, catalog)
        words = sum(len(plain(b).split()) for b in a["blocks"])
        articles.append(a)
        print(f"{nid}: {outlets[a['outlet']]['name']}, {a['date']}, {words} words, reports {', '.join(a['reports']) or 'nothing'}, {len(a['ideas'])} quotes checked")
    if not sys.argv[1:]:
        rows = [f"| [{a['id']}.pdf]({a['id']}.pdf) | {outlets[a['outlet']]['name']} | {a['date']} | {a['headline']} | {', '.join(a['reports'])} |" for a in articles]
        (NEWS / "README.md").write_text(
            "# The news of Proof, Please!\n\n**Every article in this folder is made up for the game.** The newspapers, the journalists, the people quoted "
            "and the events are invented. Each article reports one or more of the made-up studies in `papers/`; some report them well, some do not. "
            "That is the point of the game.\n\n`outlets.json` lists the five made-up newspapers. The texts are in `src/`. "
            "`python src/make_news.py` checks them and makes the PDFs.\n\n| File | Newspaper (made up) | Date | Headline | Reports |\n|---|---|---|---|---|\n"
            + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
