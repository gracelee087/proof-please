"""Made-up data of the permit desk study (s-r07). Every office, clerk and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes clerks.csv, offices.csv, tables.json and the figures next to this file.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

OFFICES = [("Neon School North", "Neon School"), ("Neon School South", "Neon School"), ("Arcade Harbor Quay", "Arcade Harbor"),
           ("Arcade Harbor Market", "Arcade Harbor"), ("Arcade Harbor West", "Arcade Harbor"), ("Flood Street Upper", "Flood Street"),
           ("Flood Street Lower", "Flood Street"), ("Lantern Hill", "Lantern Hill"), ("Lantern Hill Gardens", "Lantern Hill"),
           ("Old Mill", "Old Mill"), ("Old Mill Bridge", "Old Mill"), ("Tin Roof", "Tin Roof"), ("Tin Roof East", "Tin Roof"),
           ("City Hall", "City Hall")]
CLERKS = [52, 41, 58, 47, 39, 44, 36, 49, 33, 45, 40, 42, 38, 56]   # 620 clerks
MONTHS = ["Apr 2022", "May 2022", "Jun 2022", "Jul 2022", "Aug 2022", "Sep 2022", "Oct 2022", "Nov 2022", "Dec 2022", "Jan 2023",
          "Feb 2023", "Mar 2023", "Apr 2023", "May 2023", "Jun 2023", "Jul 2023", "Aug 2023", "Sep 2023", "Oct 2023", "Nov 2023"]
DAYS = [20, 21, 22, 21, 22, 22, 21, 21, 20, 21, 20, 23, 19, 22, 21, 21, 23, 21, 22, 21]  # working days per month
EXP = ("first year", "1 to 5 years", "more than 5 years")
# target mean files per day: (group, period) -> (overall, first year, more than 5 years); the middle group follows from the rest
TARGET = {("none", "before"): (11.2, 7.8, 12.8), ("assistant", "before"): (11.2, 7.8, 12.8),
          ("none", "after"): (11.3, 7.9, 12.8), ("assistant", "after"): (12.3, 9.6, 12.9)}
SENT_BACK = {("none", "before"): 0.042, ("assistant", "before"): 0.041, ("none", "after"): 0.041, ("assistant", "after"): 0.040}
WAIT = {("none", "before"): 9.5, ("assistant", "before"): 9.4, ("none", "after"): 9.3, ("assistant", "after"): 8.1}  # days to decision
COMPLAINTS = {("none", "before"): 3.1, ("assistant", "before"): 3.0, ("none", "after"): 3.0, ("assistant", "after"): 2.9}  # per 1,000 files


def make():
    rng = np.random.default_rng(2023)
    treated = {0, 1, 2, 3, 8, 9, 11}   # the lot drawn on 6 February 2023 (Appendix B)
    clerks, rows = [], []
    for o, ((name, district), n) in enumerate(zip(OFFICES, CLERKS)):
        office_effect = rng.normal(0, 0.35)
        office_change = rng.normal(0, 0.28)
        for i in range(n):
            exp = rng.choice(3, p=[0.16, 0.39, 0.45])
            base = (7.8, 10.9, 12.8)[exp] + office_effect + rng.normal(0, 0.9)
            clerks.append({"clerk": f"C{len(clerks) + 1:03d}", "office": name, "district": district, "group": "assistant" if o in treated else "none",
                           "experience": EXP[exp], "base": base})
            for m in range(20):
                period = "before" if m < 10 else "after"
                rows.append({"clerk": clerks[-1]["clerk"], "office": name, "group": clerks[-1]["group"], "experience": EXP[exp], "month": MONTHS[m],
                             "m": m, "period": period, "fpd": base + (office_change if period == "after" else 0) + rng.normal(0, 0.6)})
    # shift every (group, period, experience) cell so that the cell means are exactly the targets
    for (g, per), (overall, new, old) in TARGET.items():
        cell = {e: [r for r in rows if r["group"] == g and r["period"] == per and r["experience"] == e] for e in EXP}
        n = {e: len(cell[e]) for e in EXP}
        mid = (overall * sum(n.values()) - new * n[EXP[0]] - old * n[EXP[2]]) / n[EXP[1]]
        for e, target in zip(EXP, (new, mid, old)):
            shift = target - np.mean([r["fpd"] for r in cell[e]])
            for r in cell[e]:
                r["fpd"] += shift
    for r in rows:
        r["files"] = int(round(r["fpd"] * DAYS[r["m"]]))
        r["sent_back"] = 0
    for key, rate in SENT_BACK.items():
        cell = [r for r in rows if (r["group"], r["period"]) == key]
        files = np.array([r["files"] for r in cell], dtype=float)
        for r, k in zip(cell, rng.multinomial(int(round(rate * files.sum())), files / files.sum())):
            r["sent_back"] = int(k)
    return clerks, rows, treated


def mean_fpd(rows):
    return float(np.mean([r["fpd"] for r in rows]))


def office_changes(rows):
    out = {}
    for name, _ in OFFICES:
        mine = [r for r in rows if r["office"] == name]
        out[name] = (mean_fpd([r for r in mine if r["period"] == "before"]), mean_fpd([r for r in mine if r["period"] == "after"]), mine[0]["group"])
    return out


def results(clerks, rows):
    R = {}
    sel = lambda **k: [r for r in rows if all(r[a] == b for a, b in k.items())]  # noqa: E731
    for g in ("none", "assistant"):
        for per in ("before", "after"):
            R[g, per] = mean_fpd(sel(group=g, period=per))
            for e in EXP:
                R[g, per, e] = mean_fpd(sel(group=g, period=per, experience=e))
            files = sum(r["files"] for r in sel(group=g, period=per))
            R[g, per, "files"] = files
            R[g, per, "sent"] = 100 * sum(r["sent_back"] for r in sel(group=g, period=per)) / files
    did = (R["assistant", "after"] - R["assistant", "before"]) - (R["none", "after"] - R["none", "before"])
    oc = office_changes(rows)
    t = [a - b for b, a, g in oc.values() if g == "assistant"]
    c = [a - b for b, a, g in oc.values() if g == "none"]
    se = sqrt(np.var(t, ddof=1) / len(t) + np.var(c, ddof=1) / len(c))
    R["did"], R["did_lo"], R["did_hi"] = did, did - 2.18 * se, did + 2.18 * se   # t value for 12 degrees of freedom
    R["rel"], R["rel_lo"], R["rel_hi"] = (100 * x / R["none", "after"] for x in (did, did - 2.18 * se, did + 2.18 * se))
    for e in EXP:
        d = (R["assistant", "after", e] - R["assistant", "before", e]) - (R["none", "after", e] - R["none", "before", e])
        R["did", e] = d
        R["gain", e] = 100 * (R["assistant", "after", e] / R["none", "after", e] - 1)
    R["gap_none"] = R["none", "after", EXP[2]] - R["none", "after", EXP[0]]
    R["gap_assist"] = R["assistant", "after", EXP[2]] - R["assistant", "after", EXP[0]]
    R["shrink"] = 100 * (1 - R["gap_assist"] / R["gap_none"])
    R["files_total"] = sum(r["files"] for r in rows)
    R["n"] = {g: sum(1 for c in clerks if c["group"] == g) for g in ("none", "assistant")}
    R["exp_share"] = {g: [100 * sum(1 for c in clerks if c["group"] == g and c["experience"] == e) / R["n"][g] for e in EXP] for g in ("none", "assistant")}
    return R, oc


def tables(clerks, rows, R, oc, treated):
    T = {}
    rws = []
    for o, ((name, district), n) in enumerate(zip(OFFICES, CLERKS)):
        mine = [c for c in clerks if c["office"] == name]
        rws.append([name, district, str(n), f"{100 * sum(c['experience'] == EXP[0] for c in mine) / n:.0f}%",
                    "assistant" if o in treated else "none", f"{oc[name][0]:.1f}"])
    T["offices"] = table("The fourteen permit offices.", ["Office", "District", "Clerks", "In first year", "Group (by lot)", "Files per day before"], rws,
                         "Clerks: clerks who worked in the office in February 2023. Files per day: mean of April 2022 to January 2023.")
    rws = [["Clerks", str(R["n"]["assistant"]), str(R["n"]["none"])]]
    for i, e in enumerate(EXP):
        rws.append([f"Share in {e}", f"{R['exp_share']['assistant'][i]:.1f}%", f"{R['exp_share']['none'][i]:.1f}%"])
    rws += [["Files per day", f"{R['assistant', 'before']:.1f}", f"{R['none', 'before']:.1f}"],
            ["Files sent back", f"{R['assistant', 'before', 'sent']:.1f}%", f"{R['none', 'before', 'sent']:.1f}%"],
            ["Days from request to decision", f"{WAIT['assistant', 'before']:.1f}", f"{WAIT['none', 'before']:.1f}"],
            ["Complaints per 1,000 files", f"{COMPLAINTS['assistant', 'before']:.1f}", f"{COMPLAINTS['none', 'before']:.1f}"]]
    T["balance"] = table("The two groups in the ten months before the assistant came (April 2022 to January 2023).",
                         ["", "Offices with the assistant (7)", "Offices without (7)"], rws,
                         "Experience is counted in February 2023.")
    rws = [["Offices with the assistant", f"{R['assistant', 'before']:.1f}", f"{R['assistant', 'after']:.1f}", f"{R['assistant', 'after'] - R['assistant', 'before']:+.1f}"],
           ["Offices without the assistant", f"{R['none', 'before']:.1f}", f"{R['none', 'after']:.1f}", f"{R['none', 'after'] - R['none', 'before']:+.1f}"],
           ["Difference of the changes", "", "", f"{R['did']:+.1f} ({R['did_lo']:+.1f} to {R['did_hi']:+.1f})"],
           ["In per cent of the offices without", "", "", f"{R['rel']:+.1f}% ({R['rel_lo']:+.1f} to {R['rel_hi']:+.1f})"]]
    T["main"] = table("Files closed per clerk and working day, before and after February 2023.",
                      ["", "Before (10 months)", "After (10 months)", "Change"], rws,
                      "95% intervals from the spread of the changes between the 14 offices (t distribution, 12 degrees of freedom).")
    rws = []
    for e in EXP:
        rws.append([e.capitalize(), f"{R['none', 'before', e]:.1f}", f"{R['none', 'after', e]:.1f}", f"{R['assistant', 'before', e]:.1f}",
                    f"{R['assistant', 'after', e]:.1f}", f"{R['gain', e]:+.0f}%"])
    rws.append(["Gap: more than 5 years minus first year", f"{R['none', 'before', EXP[2]] - R['none', 'before', EXP[0]]:.1f}", f"{R['gap_none']:.1f}",
                f"{R['assistant', 'before', EXP[2]] - R['assistant', 'before', EXP[0]]:.1f}", f"{R['gap_assist']:.1f}", ""])
    T["experience"] = table("Files per day by experience in the job.",
                            ["Experience", "Without: before", "Without: after", "With: before", "With: after", "With vs without, after"], rws,
                            "Without/With: offices without or with the assistant. Last column: files per day after February 2023 with the assistant, "
                            "in per cent of the same experience group without it.")
    rws = []
    for label, f in (("Files sent back by a senior clerk", lambda g, p: f"{R[g, p, 'sent']:.1f}%"),
                     ("Days from request to decision", lambda g, p: f"{WAIT[g, p]:.1f}"),
                     ("Complaints per 1,000 files", lambda g, p: f"{COMPLAINTS[g, p]:.1f}")):
        rws.append([label, f("none", "before"), f("none", "after"), f("assistant", "before"), f("assistant", "after")])
    T["quality"] = table("Mistakes, waiting time and complaints.",
                         ["Measure", "Without: before", "Without: after", "With: before", "With: after"], rws,
                         "Days to decision and complaints come from the citizens' service records, not from the clerks' files.")
    T["drafts"] = table("What the clerks did with 300 drafts of the assistant, by experience.",
                        ["Experience", "Drafts read", "Kept with small changes", "Rewritten in part", "Not used", "Right rule named in draft"],
                        [["First year", "64", "41 (64%)", "19 (30%)", "4 (6%)", "57 (89%)"],
                         ["1 to 5 years", "118", "58 (49%)", "48 (41%)", "12 (10%)", "104 (88%)"],
                         ["More than 5 years", "118", "37 (31%)", "57 (48%)", "24 (20%)", "103 (87%)"],
                         ["All", "300", "136 (45%)", "124 (41%)", "40 (13%)", "264 (88%)"]],
                        "A random sample of files from the seven offices with the assistant, read by two senior clerks from offices without it.")
    rws = []
    for name, (b, a, g) in oc.items():
        rws.append([name, g, f"{b:.1f}", f"{a:.1f}", f"{a - b:+.1f}"])
    T["officeresults"] = table("Files per day in each office.", ["Office", "Group", "Before", "After", "Change"], rws,
                               "The 95% interval of the main result in Table 3 is computed from the spread of the changes in the last column.")
    return T


def did_of(rows, keep=lambda r: True, by_clerk=False):
    """Difference of the changes (with minus without) in files per day, for the rows that keep() selects."""
    rows = [r for r in rows if keep(r)]
    out = {}
    for g in ("none", "assistant"):
        for per in ("before", "after"):
            cell = [r for r in rows if r["group"] == g and r["period"] == per]
            if by_clerk:
                per_clerk = {}
                for r in cell:
                    per_clerk.setdefault(r["clerk"], []).append(r["fpd"])
                out[g, per] = float(np.mean([np.mean(v) for v in per_clerk.values()]))
            else:
                out[g, per] = mean_fpd(cell)
    return (out["assistant", "after"] - out["assistant", "before"]) - (out["none", "after"] - out["none", "before"]), out["none", "after"]


def extra_tables(rows, R):
    T = {}
    blocks = [("February and March 2023", range(10, 12)), ("April to June 2023", range(12, 15)), ("July to September 2023", range(15, 18)),
              ("October and November 2023", range(18, 20))]
    rws = []
    for label, ms in blocks:
        d, base = did_of(rows, lambda r, ms=ms: r["m"] < 10 or r["m"] in ms)
        rws.append([label, f"{d:+.2f}", f"{100 * d / base:+.1f}%"])
    T["months"] = table("The gain of the offices with the assistant over time.", ["Months after the start", "Difference of the changes (files per day)", "In per cent"], rws,
                        "Each row compares the months named with the same ten months before the start.")
    rws = [["Main result (Table 3)", f"{R['did']:+.2f}", f"{R['rel']:+.1f}%"]]
    d, b = did_of(rows, by_clerk=True)
    rws.append(["Each clerk counts once, whatever the number of months", f"{d:+.2f}", f"{100 * d / b:+.1f}%"])
    d, b = did_of(rows, lambda r: r["m"] != 10)
    rws.append(["Without February 2023, the month of the start", f"{d:+.2f}", f"{100 * d / b:+.1f}%"])
    d, b = did_of(rows, lambda r: r["m"] not in (8, 9, 10, 11))
    rws.append(["Without the two months before and after the start", f"{d:+.2f}", f"{100 * d / b:+.1f}%"])
    loo = []
    for name, _ in OFFICES:
        d, b = did_of(rows, lambda r, name=name: r["office"] != name)
        loo.append(100 * d / b)
    rws.append(["Leaving out one office at a time: smallest and largest result", "", f"{min(loo):+.1f}% and {max(loo):+.1f}%"])
    d, b = did_of(rows, lambda r: r["experience"] != "first year")
    rws.append(["Without clerks in their first year", f"{d:+.2f}", f"{100 * d / b:+.1f}%"])
    T["robust"] = table("Checks of the main result.", ["Version", "Difference of the changes (files per day)", "In per cent"], rws,
                        "In per cent: of the files per day of the offices without the assistant after the start, in the same version.")
    T["types"] = table("Kinds of request in the 300 files that were read.",
                       ["Kind of request", "Files read", "Draft kept with small changes", "Right rule named in draft"],
                       [["Garden shed or small building", "52", "30 (58%)", "48 (92%)"], ["Shop sign", "48", "25 (52%)", "44 (92%)"],
                        ["Tables and chairs on the pavement", "61", "26 (43%)", "53 (87%)"], ["Market stall", "37", "21 (57%)", "34 (92%)"],
                        ["Street closed for an event", "29", "9 (31%)", "23 (79%)"], ["Skip or crane on the road", "40", "19 (48%)", "38 (95%)"],
                        ["Change to the front of a house", "33", "6 (18%)", "24 (73%)"], ["All", "300", "136 (45%)", "264 (88%)"]],
                       "Street closures and changes to house fronts need the most weighing of different rules; there the clerks kept the fewest drafts.")
    licence, clerk_month = 42.0, 3150.0
    extra_files = R["did"] * 21
    files_month = R["none", "after"] * 21
    T["cost"] = table("Cost of the assistant and cost of a clerk, per clerk and month.",
                      ["Item", "Crowns or files"],
                      [["Licence of the assistant per clerk and month", f"{licence:.0f} crowns"],
                       ["Training and extra senior clerk in the first month, spread over ten months, per clerk", "11 crowns"],
                       ["Extra files per clerk and month (1.0 files a day, 21 working days)", f"{extra_files:.0f} files"],
                       ["Cost of the assistant per extra file", f"{(licence + 11) / extra_files:.2f} crowns"],
                       ["Cost of a clerk per month, with social charges", f"{clerk_month:.0f} crowns"],
                       ["Files per clerk and month without the assistant", f"{files_month:.0f} files"],
                       ["Cost of a clerk per file without the assistant", f"{clerk_month / files_month:.2f} crowns"]],
                      "Prices of 2023. The licence price is the price in the city's contract.")
    T["use"] = table("How often the clerks opened the assistant's draft, from the assistant's own log.",
                     ["Experience", "Clerks", "Files with the draft opened", "Files in which the clerk asked for a changed draft", "Median seconds until the draft was ready"],
                     [["First year", "39", "96%", "34%", "11"], ["1 to 5 years", "129", "91%", "22%", "11"], ["More than 5 years", "150", "72%", "9%", "12"],
                      ["All", "318", "84%", "18%", "11"]],
                     "Log of the assistant from February to November 2023, offices with the assistant only. The log does not show how long a clerk read a draft.")
    return T


def gap_figure(R):
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    labels = ["Without: before", "Without: after", "With: before", "With: after"]
    vals = [R["none", "before", EXP[2]] - R["none", "before", EXP[0]], R["gap_none"],
            R["assistant", "before", EXP[2]] - R["assistant", "before", EXP[0]], R["gap_assist"]]
    ax.barh(range(4), vals, color=["#a9c1dc", "#a9c1dc", ACCENT, ACCENT], height=0.55)
    for i, v in enumerate(vals):
        ax.text(v + 0.05, i, f"{v:.1f}", va="center", fontsize=8)
    ax.set_yticks(range(4), labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 6)
    ax.set_xlabel("Files per day: clerks with more than five years minus clerks in their first year")
    save_figure(fig, HERE, "fig4.png")


def figures(rows, R, oc):
    gap_figure(R)
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    for g, color, label in (("assistant", ACCENT, "Offices with the assistant"), ("none", DARK, "Offices without the assistant")):
        ys = [mean_fpd([r for r in rows if r["group"] == g and r["m"] == m]) for m in range(20)]
        ax.plot(range(20), ys, "o-", color=color, ms=3, lw=1.2, label=label)
    ax.axvline(9.5, color="#999999", ls="--", lw=0.8)
    ax.text(9.7, 12.85, "assistant starts (February 2023)", fontsize=7, va="top")
    ax.set_ylim(10, 13)
    ax.set_xticks(range(0, 20, 2), [MONTHS[i] for i in range(0, 20, 2)], rotation=45, ha="right", fontsize=7)
    ax.set_ylabel("Files per clerk and day")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    x = np.arange(3)
    ax.bar(x - 0.18, [R["none", "after", e] for e in EXP], 0.36, color="#a9c1dc", label="Without the assistant")
    ax.bar(x + 0.18, [R["assistant", "after", e] for e in EXP], 0.36, color=ACCENT, label="With the assistant")
    for i, e in enumerate(EXP):
        ax.text(i + 0.18, R["assistant", "after", e] + 0.2, f"{R['gain', e]:+.0f}%", ha="center", fontsize=8)
    ax.set_xticks(x, [e.capitalize() for e in EXP])
    ax.set_ylabel("Files per day after\nFebruary 2023")
    ax.set_ylim(0, 15)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    items = sorted(oc.items(), key=lambda kv: kv[1][1] - kv[1][0])
    for i, (name, (b, a, g)) in enumerate(items):
        ax.plot(a - b, i, "o", color=ACCENT if g == "assistant" else DARK, ms=5)
    ax.set_yticks(range(len(items)), [k for k, _ in items], fontsize=7)
    ax.axvline(0, color="#999999", lw=0.8)
    ax.set_xlabel("Change in files per day, after minus before (blue: with the assistant)")
    save_figure(fig, HERE, "fig3.png")


def main():
    clerks, rows, treated = make()
    R, oc = results(clerks, rows)
    T = tables(clerks, rows, R, oc, treated)
    T.update(extra_tables(rows, R))
    save_tables(HERE, T)
    figures(rows, R, oc)
    with open(HERE / "clerks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["clerk", "office", "group", "experience", "month", "files", "files_per_day", "sent_back"])
        for r in rows:
            w.writerow([r["clerk"], r["office"], r["group"], r["experience"], r["month"], r["files"], f"{r['fpd']:.2f}", r["sent_back"]])
    return R


if __name__ == "__main__":
    R = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
    print("\ndid", round(R["did"], 2), round(R["did_lo"], 2), round(R["did_hi"], 2), "rel", round(R["rel"], 1), round(R["rel_lo"], 1), round(R["rel_hi"], 1))
    print("gaps", round(R["gap_none"], 2), round(R["gap_assist"], 2), "shrink", round(R["shrink"], 1), "files", R["files_total"], "n", R["n"])
    print({e: round(R["did", e], 2) for e in EXP})
