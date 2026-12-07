"""Made-up data of the forecast study (s-r10). Every number is invented for the game Proof, Please!

It reuses the made-up job register of s-r09 (900 jobs, their task labels and the workers of 2024) and adds
a made-up list of 46 clerk jobs from 1985 for the test on the past.
"""
import runpy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
FAMILIES = {"O": "Office and administration", "S": "Sales and service", "P": "Teaching, care and health",
            "T": "Technical, science and media", "H": "Hands-on work"}
THRESHOLDS = (0.9, 0.7, 0.5)
WEIGHTS = (0.5, 0.75, 1.0)
CLERKS = ["Typist", "Filing clerk", "Shorthand writer", "Punch card operator", "Copy clerk", "Wages clerk", "Accounts clerk", "Invoice clerk",
          "Stock clerk", "Booking clerk", "Mail room clerk", "Records clerk", "Insurance clerk", "Bank clerk", "Reception clerk", "Order clerk",
          "Shipping clerk", "Customs clerk", "Ticket office clerk", "Library clerk", "School office clerk", "Hospital records clerk",
          "Court clerk", "Tax office clerk", "Telephone exchange clerk", "Purchasing clerk", "Personnel clerk", "Claims clerk", "Credit clerk",
          "Rates clerk", "Statistics clerk", "Housing office clerk", "Planning office clerk", "Harbor office clerk", "Transport clerk",
          "Market office clerk", "Post office counter clerk", "Pension office clerk", "Parish records clerk", "Land registry clerk",
          "Survey office clerk", "Licensing clerk", "Election office clerk", "Water board clerk", "Gas board clerk", "Data clerk"]


def register():
    jobs, tasks = runpy.run_path(str(HERE.parent / "s-r09" / "data.py"))["make"]()
    by = {j["job"]: j for j in jobs}
    for j in jobs:
        for w in WEIGHTS:
            j[f"s{w}"] = j["yes"] + w * j["partly"]
        j["sa"] = j["sb"] = 0.0
    for x in tasks:  # the 2035 score from each adviser's own labels, before settling
        by[x["job"]]["sa"] += x["share"] * (x["adviser_a"] != "no")
        by[x["job"]]["sb"] += x["share"] * (x["adviser_b"] != "no")
    return jobs


def clerks_1985():
    rng = np.random.default_rng(1985)
    rows = []
    open_share = np.clip(rng.normal(0.55, 0.2, len(CLERKS)), 0.12, 0.95)
    fixed = {"Typist": 0.92, "Filing clerk": 0.86, "Shorthand writer": 0.88, "Punch card operator": 0.94, "Copy clerk": 0.9, "Data clerk": 0.78,
             "Wages clerk": 0.74, "Accounts clerk": 0.62, "Reception clerk": 0.18, "Court clerk": 0.35}
    for name, s in zip(CLERKS, open_share):
        rows.append({"name": name, "open": float(fixed.get(name, s))})
    w = rng.lognormal(6.3, 0.7, len(rows))
    above = [r["open"] > 0.7 for r in rows]
    for r, x, a in zip(rows, w, above):
        r["w"] = x
    # 31,200 clerks in 1985, 30% of them in jobs above 0.7
    for flag, total in ((True, 9360), (False, 21840)):
        mine = [r for r in rows if (r["open"] > 0.7) == flag]
        s = sum(r["w"] for r in mine)
        for r in mine:
            r["n1985"] = int(round(r["w"] / s * total))
        max(mine, key=lambda r: r["n1985"])["n1985"] += total - sum(r["n1985"] for r in mine)
    change = {"Typist": -0.61, "Shorthand writer": -0.93, "Punch card operator": -1.0, "Copy clerk": -0.72, "Filing clerk": -0.38,
              "Data clerk": 1.35, "Wages clerk": 0.08, "Telephone exchange clerk": -0.55}
    for r in rows:
        if r["name"] in change:
            r["c"] = change[r["name"]]
        else:
            r["c"] = float(rng.normal(0.1 if r["open"] > 0.7 else 0.2, 0.2))
    # the clerks above 0.7 fell to 6,900 in 2000; all clerks together were 32,448 (4% more than 1985)
    for flag, total in ((True, 6900), (False, 25548)):
        mine = [r for r in rows if (r["open"] > 0.7) == flag]
        fixed_names = [r for r in mine if r["name"] in change]
        free = [r for r in mine if r["name"] not in change]
        for r in fixed_names:
            r["n2000"] = int(round(r["n1985"] * (1 + r["c"])))
        rest = total - sum(r["n2000"] for r in fixed_names)
        raw = [max(0.2, r["n1985"] * (1 + r["c"])) for r in free]
        for r, x in zip(free, raw):
            r["n2000"] = int(round(x / sum(raw) * rest))
        max(free, key=lambda r: r["n2000"])["n2000"] += total - sum(r["n2000"] for r in mine)
    return rows


def tables(jobs, clerks):
    t, stats = {}, {}
    total = sum(j["workers_2024"] for j in jobs)
    rows = []
    for f, name in FAMILIES.items():
        mine = [j for j in jobs if j["family"] == f]
        wk = sum(j["workers_2024"] for j in mine)
        rows.append([name, len(mine), f"{wk:,}", f"{100 * wk / total:.0f}%", f"{np.average([j['score'] for j in mine], weights=[j['workers_2024'] for j in mine]):.2f}",
                     f"{np.average([j['s1.0'] for j in mine], weights=[j['workers_2024'] for j in mine]):.2f}"])
    rows.append(["All jobs", len(jobs), f"{total:,}", "100%", f"{np.average([j['score'] for j in jobs], weights=[j['workers_2024'] for j in jobs]):.2f}",
                 f"{np.average([j['s1.0'] for j in jobs], weights=[j['workers_2024'] for j in jobs]):.2f}"])
    t["inputs"] = table("The inputs: jobs, workers in 2024 and openness scores.", ["Job family", "Jobs", "Workers 2024", "Share", "Score 2023", "Score 2035"],
                        rows, "Scores are means weighted by the number of workers. Score 2023: as published, partly counts half. "
                        "Score 2035: our assumption that every task labelled partly can be done fully by 2035.")

    rows = []
    for th in THRESHOLDS:
        mine = [j for j in jobs if j["s1.0"] > th]
        wk = sum(j["workers_2024"] for j in mine)
        rows.append([f"Above {th}", len(mine), f"{wk:,}", f"{100 * wk / total:.0f}%"])
        stats[f"main_{th}"] = (len(mine), wk, round(100 * wk / total, 1))
    t["main"] = table("The three forecasts: jobs counted as lost by 2035 under three thresholds.",
                      ["Score 2035 must be", "Jobs", "Workers", "Share of all workers"], rows,
                      f"All three runs use the same register, the same {total:,} workers and the same score for 2035. Only the threshold differs.")

    rows = []
    for w in WEIGHTS:
        row = [{0.5: "Partly counts half (as in 2023)", 0.75: "Partly counts three quarters", 1.0: "Partly counts fully (main runs)"}[w]]
        for th in (0.9, 0.8, 0.7, 0.6, 0.5):
            row.append(f"{100 * sum(j['workers_2024'] for j in jobs if j[f's{w}'] > th) / total:.0f}%")
        rows.append(row)
        stats[f"grid_{w}"] = row[1:]
    t["grid"] = table("Share of all workers counted as lost, by threshold and by what a partly task counts for in 2035.",
                      ["Score rule", "Above 0.9", "Above 0.8", "Above 0.7", "Above 0.6", "Above 0.5"], rows, "", widths=[36, 12, 12, 12, 12, 12])

    rows = []
    for adopt in (1.0, 0.6, 0.3):
        row = [f"{int(adopt * 100)}% of firms use the tools by 2035"]
        for th in THRESHOLDS:
            wk = sum(j["workers_2024"] for j in jobs if j["s1.0"] > th) * adopt
            row.append(f"{wk:,.0f} ({100 * wk / total:.0f}%)")
        rows.append(row)
    t["adopt"] = table("Workers counted as lost when only some firms use the tools.", ["Assumption", "Above 0.9", "Above 0.7", "Above 0.5"], rows,
                       "A firm that does not use the tools by 2035 is assumed to keep its jobs. Score 2035: partly counts fully.", widths=[40, 20, 20, 20])

    rows = []
    for th in THRESHOLDS:
        mine = [j for j in jobs if j["s1.0"] > th]
        wk = sum(j["workers_2024"] for j in mine)
        rows.append([f"Above {th}", *[f"{100 * sum(j['workers_2024'] for j in mine if j['family'] == f) / wk:.0f}%" for f in FAMILIES]])
    t["families"] = table("Which families the counted workers come from.", ["Threshold", "Office", "Sales", "Care", "Technical", "Hands-on"], rows,
                          "Per cent of the workers counted as lost under each threshold.")

    rows = []
    n85, n00 = sum(r["n1985"] for r in clerks), sum(r["n2000"] for r in clerks)
    for flag, label in ((True, "Computer-open share above 0.7"), (False, "Computer-open share 0.7 or less")):
        mine = [r for r in clerks if (r["open"] > 0.7) == flag]
        a, b = sum(r["n1985"] for r in mine), sum(r["n2000"] for r in mine)
        rows.append([label, len(mine), f"{a:,}", "all" if flag else "none", f"{b:,}", f"{100 * (b - a) / a:+.0f}%"])
    rows.append(["All clerk jobs", len(clerks), f"{n85:,}", f"{sum(r['n1985'] for r in clerks if r['open'] > 0.7):,} (30%)", f"{n00:,}", f"{100 * (n00 - n85) / n85:+.0f}%"])
    t["backtest"] = table("The test on the past: the forecast for 2000 made with the 1985 list, and the clerks counted in 2000.",
                          ["Clerk jobs", "Jobs", "Clerks 1985", "Forecast lost by 2000", "Clerks 2000", "Change"], rows,
                          "Computer-open share: share of a clerk job's hours in tasks that the 1985 list marked as possible for office computers.",
                          widths=[34, 8, 13, 17, 13, 10])
    stats["backtest"] = (n85, n00, round(100 * (n00 - n85) / n85, 1))

    rows = []
    for key, label in (("s1.0", "Final labels (main runs)"), ("sa", "Labels of adviser 1 only"), ("sb", "Labels of adviser 2 only")):
        rows.append([label, *[f"{100 * sum(j['workers_2024'] for j in jobs if j[key] > th) / total:.0f}%" for th in THRESHOLDS]])
        stats[f"adv_{key}"] = rows[-1][1:]
    t["advisers"] = table("Forecasts when the labels of only one adviser are used.", ["Labels", "Above 0.9", "Above 0.7", "Above 0.5"], rows,
                          "Share of all workers counted as lost by 2035. Score 2035: partly counts fully.", widths=[40, 20, 20, 20])

    rows = []
    for k in (1.0, 0.5, 0.25):
        lost = sum(j["workers_2024"] * j["s1.0"] * k for j in jobs)
        rows.append([f"{int(k * 100)}% of the freed hours are cut", f"{lost:,.0f}", f"{100 * lost / total:.0f}%"])
        stats[f"hours_{k}"] = rows[-1][1:]
    t["hours"] = table("A different rule: jobs shrink by the hours that the tools free.", ["Assumption", "Jobs lost", "Share of all workers"], rows,
                       "Each job loses workers in proportion to its score in 2035 (partly counts fully), times the share of freed hours that firms cut.",
                       widths=[50, 25, 25])

    rows = []
    for th in (0.9, 0.7, 0.5):
        mine = [r for r in clerks if r["open"] > th]
        a, b = sum(r["n1985"] for r in mine), sum(r["n2000"] for r in mine)
        rows.append([f"Above {th}", len(mine), f"{a:,} ({100 * a / n85:.0f}%)", f"{b:,}", f"{100 * (b - a) / a:+.0f}%"])
        stats[f"past_{th}"] = rows[-1]
    t["past"] = table("The test on the past with three thresholds.", ["Computer-open share", "Jobs", "Forecast lost by 2000", "Clerks 2000 in these jobs", "Change"],
                      rows, f"All clerks: {n85:,} in 1985 and {n00:,} in 2000.")

    rows = []
    for name in ("Translator", "Payroll clerk", "Call centre worker", "Data entry clerk", "Bank clerk", "Journalist", "School teacher", "Nurse", "Electrician", "Roofer"):
        j = next(j for j in jobs if j["name"] == name)
        rows.append([name, f"{j['score']:.2f}", f"{j['s1.0']:.2f}", f"{j['workers_2024']:,}", *["lost" if j["s1.0"] > th else "kept" for th in THRESHOLDS]])
    t["examples"] = table("Ten jobs under the three main runs.", ["Job", "Score 2023", "Score 2035", "Workers 2024", "Above 0.9", "Above 0.7", "Above 0.5"], rows,
                          "Score 2035: partly counts fully. Lost: the job's score in 2035 is above the threshold, so all its workers count as lost.",
                          widths=[26, 12, 12, 14, 12, 12, 12])

    rows = [[r["name"], f"{r['open']:.2f}", f"{r['n1985']:,}", f"{r['n2000']:,}", f"{100 * (r['n2000'] - r['n1985']) / r['n1985']:+.0f}%"]
            for r in sorted(clerks, key=lambda r: -r["open"])]
    t["clerks"] = table("The 46 clerk jobs of the 1985 list.", ["Clerk job", "Computer-open share", "Clerks 1985", "Clerks 2000", "Change"], rows,
                        "Clerks 1985 and 2000: city staff counts. A change of -100% means that the job no longer existed in 2000.", small=True,
                        widths=[38, 16, 14, 14, 12])
    return t, stats


def figures(jobs, clerks):
    total = sum(j["workers_2024"] for j in jobs)
    xs = np.linspace(0.3, 0.99, 140)
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    for w, color, label in zip(WEIGHTS, (SHADES[2], SHADES[1], SHADES[0]), ("partly counts half", "partly counts three quarters", "partly counts fully")):
        ys = [100 * sum(j["workers_2024"] for j in jobs if j[f"s{w}"] > x) / total for x in xs]
        ax.plot(xs, ys, color=color, lw=1.8, label=label)
    for th in THRESHOLDS:
        y = 100 * sum(j["workers_2024"] for j in jobs if j["s1.0"] > th) / total
        ax.plot(th, y, "o", color=DARK, ms=5)
        ax.text(th + 0.01, y + 2, f"{y:.0f}%", fontsize=8)
    ax.set_xlabel("Threshold: score in 2035 above which a job counts as lost")
    ax.set_ylabel("Workers counted as lost\n(per cent of all workers)")
    ax.legend(fontsize=7.5, frameon=False)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.3))
    for i, th in enumerate(THRESHOLDS):
        y = 100 * sum(j["workers_2024"] for j in jobs if j["s1.0"] > th) / total
        ax.barh(i, y, color=ACCENT, height=0.55)
        ax.text(y + 1, i, f"{y:.0f}%", va="center", fontsize=8.5)
    ax.set_yticks(range(3), [f"Threshold {th}" for th in THRESHOLDS])
    ax.invert_yaxis()
    ax.set_xlim(0, 55)
    ax.set_xlabel("Share of the city's workers counted as lost by 2035 (per cent)")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for i, flag in enumerate((True, False)):
        mine = [r for r in clerks if (r["open"] > 0.7) == flag]
        a, b = sum(r["n1985"] for r in mine), sum(r["n2000"] for r in mine)
        ax.bar(i * 3, -100 if flag else 0, color=SHADES[3], width=0.8, label="Forecast for 2000" if i == 0 else None)
        ax.bar(i * 3 + 1, 100 * (b - a) / a, color=ACCENT, width=0.8, label="Counted in 2000" if i == 0 else None)
    a, b = sum(r["n1985"] for r in clerks), sum(r["n2000"] for r in clerks)
    ax.bar(6, -30, color=SHADES[3], width=0.8)
    ax.bar(7, 100 * (b - a) / a, color=ACCENT, width=0.8)
    ax.axhline(0, color=DARK, lw=0.8)
    ax.set_xticks([0.5, 3.5, 6.5], ["Clerk jobs above 0.7", "Clerk jobs 0.7 or less", "All clerk jobs"])
    ax.set_ylabel("Change in clerks,\n1985 to 2000 (per cent)")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig3.png")


def statements():
    """57 statements in city papers and broadcasts, 2023-2024, that gave a share of jobs that AI would take."""
    rng = np.random.default_rng(57)
    shares = np.clip(np.round(rng.lognormal(np.log(24), 0.6, 57)), 4, 60).astype(int)
    shares[0], shares[1] = 4, 60
    named = {"what the tools can do today": 28, "how the tools will improve": 14, "how much of a job must be open (threshold or similar)": 9,
             "how many firms will use the tools": 6, "a test of the method on the past": 1, "a range instead of one number": 11}
    keys = list(named)
    flags = {k: set(rng.choice(57, v, replace=False).tolist()) for k, v in named.items()}
    outlets = ["Daily paper A", "Daily paper B", "Daily paper C", "City broadcaster", "Evening paper", "Weekly business paper"]
    months = sorted(rng.choice(24, 57))
    rows = []
    for i in range(57):
        m = months[i]
        named_i = [str(n + 1) for n, k in enumerate(keys) if i in flags[k]]
        rows.append([f"S{i + 1:02d}", f"{['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m % 12]} {2023 + m // 12}",
                     str(rng.choice(outlets)), f"{shares[i]}%", ", ".join(named_i) or "none"])
    return shares.tolist(), named, rows


def main():
    jobs = register()
    clerks = clerks_1985()
    t, stats = tables(jobs, clerks)
    shares, named, srows = statements()
    t["statement_list"] = table("The 57 statements.", ["No.", "Month", "Where", "Share stated", "Guesses named"], srows,
                                "Guesses named: 1 what the tools can do today; 2 how they will improve; 3 how much of a job must be open; "
                                "4 how many firms will use them; 5 a test on the past; 6 a range instead of one number.", small=True, widths=[8, 14, 30, 14, 34])
    fig, ax = plt.subplots(figsize=(6.2, 2.2))
    for i, th in enumerate(THRESHOLDS):
        mine = [j for j in jobs if j["s1.0"] > th]
        wk = sum(j["workers_2024"] for j in mine)
        left = 0
        for k, (f, shade) in enumerate(zip(FAMILIES, SHADES)):
            share = 100 * sum(j["workers_2024"] for j in mine if j["family"] == f) / wk
            ax.barh(i, share, left=left, color=shade, height=0.55, label=FAMILIES[f] if i == 0 else None)
            if share >= 8:
                ax.text(left + share / 2, i, f"{share:.0f}%", ha="center", va="center", fontsize=7.5, color="white" if k < 2 else DARK)
            left += share
    ax.set_yticks(range(3), [f"Threshold {th}" for th in THRESHOLDS])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Workers counted as lost, by job family (per cent)")
    ax.legend(ncol=3, fontsize=7, loc="upper center", bbox_to_anchor=(0.42, -0.38), frameon=False)
    save_figure(fig, HERE, "fig5.png")
    t["statements"] = table("What the 57 statements told their readers.", ["The statement named", "Statements", "Share"],
                            [[k, v, f"{100 * v / 57:.0f}%"] for k, v in named.items()],
                            "Statements in city papers and broadcasts, January 2023 to December 2024, that gave a share of jobs that AI would take or put at risk.",
                            widths=[60, 20, 20])
    stats["statements"] = {"min": min(shares), "max": max(shares), "median": float(np.median(shares)), "n": len(shares),
                           "under10": sum(s < 10 for s in shares), "over40": sum(s > 40 for s in shares)}
    fig, ax = plt.subplots(figsize=(6.2, 1.9))
    jitter = np.random.default_rng(3).uniform(-0.25, 0.25, len(shares))
    ax.scatter(shares, jitter, s=18, color=ACCENT, alpha=0.8)
    for th, x in zip(THRESHOLDS, (5, 19, 46)):
        ax.axvline(x, color=DARK, lw=0.8, ls="--")
        ax.text(x + 0.5, 0.33, f"our run {th}", fontsize=7)
    ax.set_yticks([])
    ax.set_ylim(-0.4, 0.45)
    ax.set_xlim(0, 65)
    ax.set_xlabel("Share of jobs that AI would take or put at risk, as stated (per cent)")
    save_figure(fig, HERE, "fig4.png")
    save_tables(HERE, t)
    figures(jobs, clerks)
    return t, stats


if __name__ == "__main__":
    t, stats = main()
    for name, x in t.items():
        if name == "clerks":
            continue
        print(f"\n== {name}: {x['caption']}")
        print(" | ".join(x["header"]))
        for row in x["rows"]:
            print(" | ".join(row))
        print("note:", x["note"])
    print(stats)
    for r in t["clerks"]["rows"][:12]:
        print(r)
