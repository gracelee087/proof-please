"""Made-up data of the overview of 21 classroom studies of AI and learning (s-c08). Every number is invented for the game Proof, Please!

src/make_papers.py runs this file. It holds the list of the 64 studies found, the reasons why 43 were left out, and the
21 studies kept, and writes studies.csv, tables.json and the figures next to it. Studies A to P exist only as rows of
this overview; the other five are papers of the game.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
FOUND = 64
LEFT_OUT = [("No test without AI at the end (only marks of work done with AI)", 17), ("No comparison group without AI or with another way of use", 11),
            ("Not in a school or college class", 6), ("Fewer than 20 students in a group", 5), ("The same study reported a second time", 4)]
TRY, FULL, MIX = "Try first or hints", "Full answers", "Mixed"
# id, year, students, ages, subject, help, lots, weeks, test (right after / later), marked blind, result, what was compared
CATALOG = [
    ("s-c01", 2025, 40, "16-19", "Mathematics and logic problems", FULL, True, 16, "later", True, "loss",
     "Practice with a chat assistant that could solve the problems, against practice alone"),
    ("s-c03", 2026, 600, "13-15", "Science worksheets", TRY, True, 12, "later", True, "gain",
     "A helper that only asked questions and gave hints, against no helper (a third group with an answer helper: see Section 3.7)"),
    ("s-c04", 2025, 430, "12-14", "Writing", TRY, True, 10, "right after", True, "gain",
     "AI comments on the students' own drafts, checked by the teacher, against teacher comments as usual"),
    ("s-c05", 2024, 320, "18-21", "Second language", MIX, True, 30, "later", True, "none",
     "A writing helper that students could use as they wished, against no helper"),
    ("s-c06", 2026, 240, "16-18", "History", TRY, True, 1, "later", True, "gain",
     "Ten minutes of thinking alone before the assistant, against the assistant from the start"),
]
OTHER = [
    ("A", 2023, "college", "Programming", TRY, False, 6, "right after", False, "gain", "A tutor that gave hints but no code, against no tutor"),
    ("B", 2024, "13-15", "Mathematics", TRY, True, 8, "later", True, "gain", "An assistant that opened only after a first attempt, against no assistant"),
    ("C", 2024, "16-18", "Physics", TRY, False, 12, "right after", False, "gain", "A hint helper in the homework program, against the same program without it"),
    ("D", 2025, "college", "Statistics", TRY, False, 4, "right after", False, "gain", "Try each task first, then ask the assistant, against tasks without an assistant"),
    ("E", 2025, "12-14", "Reading", TRY, False, 14, "right after", True, "none", "An assistant that asked questions about the text, against reading alone"),
    ("F", 2026, "15-17", "Chemistry", TRY, False, 3, "later", False, "gain", "A hint helper for lab reports, against no helper"),
    ("G", 2023, "college", "Essay writing", FULL, False, 5, "right after", False, "none", "Essays written with a chat assistant, against essays written alone"),
    ("H", 2024, "16-18", "Mathematics homework", FULL, True, 9, "later", True, "none", "Homework with a chat assistant, against homework alone"),
    ("I", 2024, "college", "Bookkeeping", FULL, False, 10, "right after", False, "loss", "Exercises with an assistant that gave full solutions, against exercises alone"),
    ("J", 2025, "14-16", "Second language", FULL, False, 20, "right after", True, "loss", "Homework with a translation tool, against homework without it"),
    ("K", 2025, "13-15", "Science homework", FULL, False, 2, "right after", False, "gain", "Homework with a chat assistant, against homework alone"),
    ("L", 2026, "college", "Programming", FULL, False, 7, "right after", False, "none", "Exercises with a code assistant, against exercises alone"),
    ("M", 2024, "15-17", "History projects", MIX, False, 12, "right after", False, "gain", "Projects with an assistant used freely, against projects without it"),
    ("N", 2025, "college", "Business writing", MIX, False, 16, "right after", False, "gain", "A writing course with an assistant used freely, against the course without it"),
    ("O", 2025, "12-13", "Mathematics", MIX, False, 1, "right after", False, "gain", "Two lessons with an assistant used freely, against two lessons without it"),
    ("P", 2026, "16-18", "Geography", MIX, True, 8, "later", True, "loss", "Homework with an assistant used freely, against homework without it"),
]
OTHER_STUDENTS = 5270
# what the five studies of this journal measured and found, in their own units, from their papers
CATALOG_FOUND = {
    "s-c01": ("Word problems solved alone one week after 16 weekly sessions, of 20", "9 with the assistant, 14 alone"),
    "s-c03": ("Final science test without a helper, of 100", "69 with the question helper, 61 without a helper (answer helper: 56)"),
    "s-c04": ("Gain in a writing test by hand, points of 100", "12 with checked AI comments, 7 with teacher comments"),
    "s-c05": ("Course exam without the helper, of 100", "57 with the helper, 58 without"),
    "s-c06": ("Key ideas remembered in a quiz one week later", "68% thinking first, 49% asking first"),
}
RESULTS = ["gain", "none", "loss"]
RNAME = {"gain": "Gain", "none": "No change", "loss": "Loss"}


def make(seed=2608):
    rng = np.random.default_rng(seed)
    raw = np.exp(rng.normal(5.6, 0.7, len(OTHER)))
    n = np.round(raw / raw.sum() * OTHER_STUDENTS).astype(int)
    n[np.argmax(n)] += OTHER_STUDENTS - n.sum()
    studies = []
    for c in CATALOG:
        studies.append(dict(zip(["id", "year", "students", "ages", "subject", "help", "lots", "weeks", "test", "blind", "result", "compared"], c), catalog=True))
    for o, k in zip(OTHER, n):
        d = dict(zip(["id", "year", "ages", "subject", "help", "lots", "weeks", "test", "blind", "result", "compared"], o), catalog=False)
        d["students"] = int(k)
        studies.append(d)
    for s in studies:
        s["college"] = s["ages"] in ("college", "18-21")
    return studies


def count(studies):
    return {r: sum(s["result"] == r for s in studies) for r in RESULTS}


def main():
    studies = make()
    t, out = {}, {}
    out["found"], out["kept"] = FOUND, len(studies)
    out["left_out"] = sum(k for _, k in LEFT_OUT)
    out["students"] = sum(s["students"] for s in studies)
    out["students_catalog"] = sum(s["students"] for s in studies if s["catalog"])
    out["students_other"] = sum(s["students"] for s in studies if not s["catalog"])
    out["sizes"] = (min(s["students"] for s in studies), max(s["students"] for s in studies), float(np.median([s["students"] for s in studies])))
    out["results"] = count(studies)
    out["lots"] = sum(s["lots"] for s in studies)
    out["students_by_result"] = {r: sum(s["students"] for s in studies if s["result"] == r) for r in RESULTS}
    out["lots_catalog"] = sum(s["lots"] and s["catalog"] for s in studies)
    out["short"] = sum(s["weeks"] <= 9 for s in studies)
    out["longest"] = max((s["weeks"], s["id"]) for s in studies)
    out["years"] = {y: sum(s["year"] == y for s in studies) for y in range(2022, 2027)}
    out["fsil"] = ["s-c01", "s-c03", "s-c06"]
    out["college"] = sum(s["college"] for s in studies)
    out["blind"] = sum(s["blind"] for s in studies)
    out["later"] = sum(s["test"] == "later" for s in studies)

    t["leftout"] = table("Why 43 of the 64 studies found were left out.", ["Reason", "Studies"],
                         [[r, str(k)] for r, k in LEFT_OUT] + [["All studies left out", str(out["left_out"])], ["Studies kept", str(out["kept"])]],
                         "Each study left out is counted once, under the first reason in this order that applied to it.")

    rows = []
    for s in studies:
        rows.append([s["id"], str(s["year"]), f"{s['students']:,}", s["ages"], s["subject"], s["help"], "yes" if s["lots"] else "no", str(s["weeks"]),
                     s["test"], RNAME[s["result"]]])
    t["studies"] = table("The 21 studies.", ["Study", "Year", "Students", "Ages", "Subject", "Kind of help", "Lots", "Weeks", "Test", "Result"], rows,
                         "Study: catalog number of a paper in this journal's list, or a letter for a study described in Appendix C. Ages: college means students "
                         "of a polytechnic, college or university. Test: the test without AI right after the study, or one week or more later. Result: the "
                         "result of the test without AI, as sorted in Section 2.5.", small=True)

    rows = []
    out["by_help"] = {}
    for h in (TRY, FULL, MIX):
        mine = [s for s in studies if s["help"] == h]
        c = count(mine)
        out["by_help"][h] = (len(mine), c, sum(s["students"] for s in mine))
        rows.append([h, str(len(mine)), f"{sum(s['students'] for s in mine):,}"] + [str(c[r]) for r in RESULTS] + [f"{100 * c['gain'] / len(mine):.0f}%"])
    c = out["results"]
    rows.append(["All studies", str(len(studies)), f"{out['students']:,}"] + [str(c[r]) for r in RESULTS] + [f"{100 * c['gain'] / len(studies):.0f}%"])
    t["by_help"] = table("Results by the kind of help that the AI gave.", ["Kind of help", "Studies", "Students", "Gain", "No change", "Loss", "Share with a gain"], rows,
                         "Try first or hints: students had to try first, or the AI gave only hints, questions or comments, never the solution. Full answers: the AI "
                         "gave full answers or wrote the work. Mixed: students could use the AI as they wished.")

    rows = []
    out["by_design"] = {}
    for name, f in (("Groups drawn by lot", lambda s: s["lots"]), ("Groups not drawn by lot", lambda s: not s["lots"]),
                    ("9 weeks or less", lambda s: s["weeks"] <= 9), ("More than 9 weeks", lambda s: s["weeks"] > 9),
                    ("Fewer than 200 students", lambda s: s["students"] < 200), ("200 students or more", lambda s: s["students"] >= 200),
                    ("Test right after the study", lambda s: s["test"] == "right after"), ("Test one week or more later", lambda s: s["test"] == "later"),
                    ("Test marked blind", lambda s: s["blind"]), ("Test not marked blind", lambda s: not s["blind"]),
                    ("School students", lambda s: not s["college"]), ("College students", lambda s: s["college"])):
        mine = [s for s in studies if f(s)]
        c = count(mine)
        out["by_design"][name] = (len(mine), c)
        rows.append([name, str(len(mine))] + [str(c[r]) for r in RESULTS] + [f"{100 * c['gain'] / len(mine):.0f}%"])
    t["by_design"] = table("Results by features of the studies.", ["Studies with", "Studies", "Gain", "No change", "Loss", "Share with a gain"], rows,
                           "Each pair of rows splits the same 21 studies in two.")

    # sensitivity analyses
    rows = []
    out["sens"] = {}

    def add(name, mine, extra=None):
        by = {}
        for h in (TRY, FULL, MIX):
            m = [s for s in mine if s["help"] == h]
            by[h] = count(m)
        if extra:
            by[extra[0]][extra[1]] += 1
        tot = {r: sum(by[h][r] for h in by) for r in RESULTS}
        out["sens"][name] = (tot, by)
        rows.append([name, f"{tot['gain']} / {tot['none']} / {tot['loss']}"] + [f"{by[h]['gain']} / {by[h]['none']} / {by[h]['loss']}" for h in (TRY, FULL, MIX)])
    add("All 21 studies (main analysis)", studies)
    add("The answer group of s-c03 added as a 22nd comparison", studies, (FULL, "loss"))
    add("Only the 8 studies with groups drawn by lot", [s for s in studies if s["lots"]])
    add("Without the 3 studies of the Flood Street Institute for Learning", [s for s in studies if s["id"] not in out["fsil"]])
    add("Only studies with a test one week or more later", [s for s in studies if s["test"] == "later"])
    add("Only studies with 200 students or more", [s for s in studies if s["students"] >= 200])
    t["sens"] = table("Further analyses: gain / no change / loss.", ["Studies", "All kinds of help", TRY, FULL, MIX], rows,
                      "Each cell gives the number of studies with a gain, no change and a loss.", small=True)

    t["catalog"] = table("The five studies of this journal.", ["Study", "What was compared", "Test without AI", "Result in the study's own units"],
                         [[s["id"], s["compared"], CATALOG_FOUND[s["id"]][0], CATALOG_FOUND[s["id"]][1]] for s in studies if s["catalog"]],
                         "From the papers of the five studies.", small=True, widths=[1, 4, 3, 3])

    # agreement of the two sorters
    out["agree_help"], out["agree_result"] = (19, 21), (20, 21)

    # the five catalog studies
    out["catalog_lots"] = sum(s["lots"] for s in studies if s["catalog"])
    out["other_lots"] = sum(s["lots"] for s in studies if not s["catalog"])
    out["other_sizes"] = (min(s["students"] for s in studies if not s["catalog"]), max(s["students"] for s in studies if not s["catalog"]))

    with (HERE / "studies.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        cols = ["id", "year", "students", "ages", "subject", "help", "lots", "weeks", "test", "blind", "result", "compared"]
        w.writerow(cols)
        for s in studies:
            w.writerow([s[c] for c in cols])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.axis("off")
    box = dict(boxstyle="round,pad=0.4", fc="white", ec=DARK, lw=0.8)
    ax.text(0.17, 0.75, f"{FOUND} studies found\nin four journals and\ntwo lists of conference talks", ha="center", va="center", fontsize=8, bbox=box)
    ax.text(0.17, 0.18, f"{out['kept']} studies kept\n{out['students']:,} students", ha="center", va="center", fontsize=8.5, bbox=dict(box, ec=ACCENT, lw=1.4))
    ax.annotate("", xy=(0.17, 0.32), xytext=(0.17, 0.56), arrowprops=dict(arrowstyle="->", color=DARK))
    ax.annotate("", xy=(0.42, 0.62), xytext=(0.3, 0.62), arrowprops=dict(arrowstyle="->", color=DARK))
    ax.text(0.44, 0.62, f"{out['left_out']} left out:\n" + "\n".join(f"{k}  {r.split(' (')[0]}" for r, k in LEFT_OUT), ha="left", va="center", fontsize=7.5,
            bbox=dict(box, ec=SHADES[3]))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    save_figure(fig, HERE, "fig1.png")

    fig, axes = plt.subplots(1, 3, figsize=(6.2, 2.9), sharey=True)
    colr = {"gain": ACCENT, "none": SHADES[3], "loss": SHADES[5]}
    for ax, h in zip(axes, (TRY, FULL, MIX)):
        mine = sorted([s for s in studies if s["help"] == h], key=lambda s: (RESULTS.index(s["result"]), -s["students"]))
        x = 0
        for r in RESULTS:
            for s in [m for m in mine if m["result"] == r]:
                ax.bar(x, np.sqrt(s["students"]), color=colr[r], width=0.8, hatch="" if s["lots"] else "///", edgecolor="white", lw=0.5)
                ax.text(x, np.sqrt(s["students"]) + 0.8, s["id"].replace("s-", ""), ha="center", fontsize=6, rotation=90)
                x += 1
            x += 0.6
        ax.set_title(f"{h} ({len(mine)})", fontsize=8)
        ax.set_xticks([])
    axes[0].set_ylabel("Square root of the number\nof students")
    from matplotlib.patches import Patch
    axes[1].legend(handles=[Patch(color=colr[r], label=RNAME[r]) for r in RESULTS] + [Patch(fc="white", ec=DARK, hatch="///", label="No lots")],
                   frameon=False, fontsize=7, loc="upper right")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    mk = {TRY: "o", FULL: "s", MIX: "^"}
    for s in studies:
        ax.scatter(s["weeks"], s["students"], color=colr[s["result"]], marker=mk[s["help"]], s=40, edgecolor=DARK if s["lots"] else "none", lw=1)
    for h in (TRY, FULL, MIX):
        ax.scatter([], [], color=SHADES[1], marker=mk[h], label=h)
    ax.axvline(9.5, color=SHADES[3], lw=0.8, ls="--")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([1, 2, 4, 8, 16, 30], ["1", "2", "4", "8", "16", "30"])
    ax.set_xlabel("Length of the study (weeks)")
    ax.set_ylabel("Students")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save_figure(fig, HERE, "fig3.png")

    out["by_year"] = {y: count([s for s in studies if s["year"] == y]) for y in range(2023, 2027)}
    out["try_by_year"] = {y: sum(s["year"] == y and s["help"] == TRY for s in studies) for y in range(2023, 2027)}
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    yrs = list(range(2023, 2027))
    bottom = np.zeros(4)
    for r in RESULTS:
        v = np.array([out["by_year"][y][r] for y in yrs])
        ax.bar(yrs, v, bottom=bottom, color=colr[r], width=0.6, label=RNAME[r])
        bottom += v
    ax.set_xticks(yrs, [str(y) if y < 2026 else "2026 (to May)" for y in yrs])
    ax.set_ylabel("Studies")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save_figure(fig, HERE, "fig4.png")

    save_tables(HERE, t)
    return t, out


if __name__ == "__main__":
    t, out = main()
    for name, tab in t.items():
        print(f"\n== {name}: {tab['caption']}")
        print(" | ".join(tab["header"]))
        for r in tab["rows"]:
            print(" | ".join(r))
    for k, v in out.items():
        print(k, v)
