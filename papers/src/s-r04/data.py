"""Made-up data of the staff-count study (s-r04). Every firm, job group and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes jobgroups.csv, tables.json and the figures next to this file.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

QUARTERS = [f"{y} Q{q}" for y in range(2021, 2026) for q in range(1, 5)][:17]  # 2021 Q1 .. 2025 Q1
BASE = QUARTERS.index("2023 Q1")
OPEN = ["Translators and interpreters", "Payroll and wage clerks", "Call centre workers", "Bookkeeping clerks", "Data entry clerks",
        "Insurance claims clerks", "Tax office clerks", "Billing clerks", "Office clerks, general", "Bank counter clerks",
        "Proofreaders", "Customer service writers", "Market research assistants", "Legal secretaries", "Medical secretaries",
        "Travel booking clerks", "Purchasing clerks", "Statistical clerks", "Mail order clerks", "Library assistants",
        "Records clerks", "Personnel clerks", "Advertising copywriters", "Technical writers", "Office managers",
        "Receptionists", "Freight clerks", "Credit clerks", "Debt collectors", "Loan officers", "Survey interviewers",
        "Real estate clerks", "Court clerks", "Rental clerks", "Online shop clerks", "Ticket clerks", "Archive clerks",
        "Telephone operators", "Editors", "Press officers", "Software testers", "Web content editors", "Grant clerks"]
HANDS = ["Roofers", "Cooks", "Carers", "Bricklayers", "Plumbers", "Electricians", "Hairdressers", "Gardeners", "Cleaners",
         "Painters and decorators", "Bakers", "Butchers", "Bus drivers", "Delivery riders", "Warehouse pickers", "Nurses",
         "Nursing aides", "Physiotherapists", "Car mechanics", "Bike mechanics", "Welders", "Carpenters", "Tilers",
         "Glaziers", "Scaffolders", "Road workers", "Waste collectors", "Kitchen helpers", "Waiters", "Bar staff",
         "Childminders", "Preschool teachers", "Dental assistants", "Midwives", "Firefighters", "Dock workers",
         "Boat crew", "Movers", "Window cleaners", "Pest controllers", "Chimney sweeps", "Locksmiths"]
PINNED = {"Translators and interpreters": 0.91, "Payroll and wage clerks": 0.88, "Call centre workers": 0.84,
          "Roofers": 0.02, "Cooks": 0.04, "Carers": 0.07}
TARGET = {"est": -0.4, "se": (1.3 - (-2.1)) / 2 / 1.96}   # top fifth minus bottom fifth, per cent, two years after 2023 Q1
PAY = {0: 2.9, 4: 3.1}     # per cent pay change 2023 Q1 to 2025 Q1, bottom and top fifth
ADS = {"top": -6.0, "other": -5.0}   # per cent change in job ads, 2022 to 2024


def make():
    rng = np.random.default_rng(2025)
    n = 212
    scores = np.sort(np.clip(rng.beta(1.1, 1.6, n), 0.08, 0.83))[::-1]
    scores[:3] = [0.91, 0.88, 0.84]
    scores[-3:] = [0.07, 0.04, 0.02]
    fifth = np.zeros(n, dtype=int)
    bounds = [0, 43, 85, 127, 170, 212]
    for f in range(5):
        fifth[bounds[f]:bounds[f + 1]] = 4 - f          # 4 = most open fifth, 0 = least open
    names = [None] * n
    top_names = ["Translators and interpreters", "Payroll and wage clerks", "Call centre workers"] + [x for x in OPEN if x not in PINNED]
    for i in range(43):
        names[i] = top_names[i]
    bottom_names = [x for x in HANDS if x not in PINNED] + ["Carers", "Cooks", "Roofers"]
    for i, name in zip(range(170, 212), bottom_names[-42:]):
        names[i] = name
    for i in range(n):
        if names[i] is None:
            names[i] = f"Job group {i + 1:03d}"
    workers = np.maximum(80, rng.lognormal(6.2, 0.75, n))
    workers = np.round(workers / workers.sum() * 148000).astype(int)
    workers[np.argmax(workers)] += 148000 - workers.sum()

    # two-year changes before (2021 Q1 to 2023 Q1) and after (2023 Q1 to 2025 Q1), in per cent
    before = 2.4 + rng.normal(0, 3.8, n)
    after = 2.0 + rng.normal(0, 3.8, n)
    top, bot = fifth == 4, fifth == 0
    se_now = sqrt(after[top].var(ddof=1) / top.sum() + after[bot].var(ddof=1) / bot.sum())
    k = TARGET["se"] / se_now
    after[top] = after[top].mean() + (after[top] - after[top].mean()) * k
    after[bot] = after[bot].mean() + (after[bot] - after[bot].mean()) * k
    after[top] += (after[bot].mean() + TARGET["est"]) - after[top].mean()
    for k, rel in ((3, -0.3), (2, 0.2), (1, -0.2)):
        after[fifth == k] += after[bot].mean() + rel - after[fifth == k].mean()
    before[top] += before[bot].mean() + 0.2 - before[top].mean()
    # quarterly paths: smooth path to the two-year changes plus small noise
    level = np.zeros((n, 17))
    for i in range(n):
        for q in range(17):
            if q <= BASE:
                share = (q - 0) / BASE
                level[i, q] = (share - 1) * before[i] + rng.normal(0, 0.35) * (q not in (0, BASE))
            else:
                level[i, q] = (q - BASE) / 8 * after[i] + rng.normal(0, 0.35) * (q != 16)
    pay = 3.0 + rng.normal(0, 1.2, n)
    for f, target in PAY.items():
        pay[fifth == f] += target - pay[fifth == f].mean()
    ads22 = np.maximum(20, workers * rng.uniform(0.08, 0.16, n)).round().astype(int)
    ads24 = ads22 * (1 + rng.normal(-0.05, 0.08, n))
    for mask, target in ((top, ADS["top"]), (~top, ADS["other"])):
        ads24[mask] *= (1 + target / 100) * ads22[mask].sum() / ads24[mask].sum()
    ads24 = ads24.round().astype(int)
    return {"name": names, "score": scores, "fifth": fifth, "workers": workers, "before": before, "after": after, "level": level,
            "pay": pay, "ads22": ads22, "ads24": ads24}


def comp(values, fifth, f, ref=0, weights=None):
    a, b = values[fifth == f], values[fifth == ref]
    if weights is None:
        d = a.mean() - b.mean()
        se = sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    else:
        wa, wb = weights[fifth == f], weights[fifth == ref]
        ma, mb = np.average(a, weights=wa), np.average(b, weights=wb)
        d = ma - mb
        va = np.average((a - ma) ** 2, weights=wa) * (wa ** 2).sum() / wa.sum() ** 2
        vb = np.average((b - mb) ** 2, weights=wb) * (wb ** 2).sum() / wb.sum() ** 2
        se = sqrt(va + vb)
    return d, d - 1.96 * se, d + 1.96 * se


def fmt(c):
    return f"{c[0]:+.1f} ({c[1]:+.1f} to {c[2]:+.1f})"


def tables(D):
    T = {}
    f, s, w = D["fifth"], D["score"], D["workers"]
    labels = ["Least open fifth", "Second fifth", "Middle fifth", "Fourth fifth", "Most open fifth"]
    examples = {4: "translators, payroll clerks, call centre workers", 3: "", 2: "", 1: "", 0: "roofers, cooks, carers"}
    rws = []
    for k in (4, 3, 2, 1, 0):
        m = f == k
        rws.append([labels[k], str(m.sum()), f"{w[m].sum():,}", f"{s[m].min():.2f} to {s[m].max():.2f}", f"{s[m].mean():.2f}"])
    rws.append(["All job groups", str(len(s)), f"{w.sum():,}", f"{s.min():.2f} to {s.max():.2f}", f"{np.average(s):.2f}"])
    T["fifths"] = table("The five parts of the job groups, by openness score.",
                        ["Part", "Job groups", "Workers, 2023 Q1", "Openness score, range", "Openness score, mean"], rws,
                        "Openness score: share of working hours that a chat assistant could take over, from Dunmarrow, Yarrowind and Okarell (2023), "
                        "averaged over the job descriptions in each job group. Workers: in the 2,300 firms.")
    rws = []
    for k in (4, 3, 2, 1, 0):
        m = f == k
        rws.append([labels[k], f"{D['before'][m].mean():+.1f}", f"{D['after'][m].mean():+.1f}",
                    fmt(comp(D["before"], f, k)) if k else "reference", fmt(comp(D["after"], f, k)) if k else "reference"])
    T["main"] = table("Change in the number of workers over two years, before and after chat assistants became common (per cent).",
                      ["Part", "Before: 2021 Q1 to 2023 Q1", "After: 2023 Q1 to 2025 Q1", "Before, minus least open fifth", "After, minus least open fifth"], rws,
                      "Each job group counts once. 95% intervals from the spread between job groups.")
    slope = np.polyfit(s, D["after"], 1)[0] / 10
    resid = D["after"] - np.polyval(np.polyfit(s, D["after"], 1), s)
    se_slope = sqrt(resid.var(ddof=2) / ((s - s.mean()) ** 2).sum()) / 10
    slope_b = np.polyfit(s, D["before"], 1)[0] / 10
    rws = [["Main result: most open minus least open fifth", fmt(comp(D["after"], f, 4))],
           ["Each job group weighted by its workers", fmt(comp(D["after"], f, 4, weights=w.astype(float)))],
           ["Most open fifth minus the four other fifths together", fmt((lambda a, b: (a.mean() - b.mean(), a.mean() - b.mean() - 1.96 * sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)),
                                                                   a.mean() - b.mean() + 1.96 * sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))))(D["after"][f == 4], D["after"][f != 4]))],
           ["Without the three largest job groups", fmt((lambda keep: comp(D["after"][keep], f[keep], 4))(~np.isin(np.arange(len(s)), np.argsort(w)[-3:])))],
           ["Change after minus change before, most open minus least open", fmt((lambda d: comp(d, f, 4))(D["after"] - D["before"]))],
           ["Openness score as a number: change per 0.1 of score", f"{slope:+.2f} ({slope - 1.96 * se_slope:+.2f} to {slope + 1.96 * se_slope:+.2f})"],
           ["The same before 2023: change per 0.1 of score", f"{slope_b:+.2f}"]]
    T["checks"] = table("Checks of the main result (per cent, two years after 2023 Q1 unless stated).", ["Version", "Estimate (95% interval)"], rws,
                        "Weighted: job groups with more workers count more; the interval then rests mainly on the largest groups.")
    rws = []
    for k in (4, 3, 2, 1, 0):
        m = f == k
        rws.append([labels[k], f"{D['pay'][m].mean():+.1f}%", f"{D['ads22'][m].sum():,}", f"{D['ads24'][m].sum():,}",
                    f"{100 * (D['ads24'][m].sum() / D['ads22'][m].sum() - 1):+.1f}%"])
    top = f == 4
    rws.append(["All but the most open fifth", f"{D['pay'][~top].mean():+.1f}%", f"{D['ads22'][~top].sum():,}", f"{D['ads24'][~top].sum():,}",
                f"{100 * (D['ads24'][~top].sum() / D['ads22'][~top].sum() - 1):+.1f}%"])
    T["payads"] = table("Pay and job ads by part.", ["Part", "Change in mean pay, 2023 Q1 to 2025 Q1", "Job ads 2022", "Job ads 2024", "Change in job ads"], rws,
                        "Pay: mean gross monthly pay reported by the firms, before prices. Job ads: ads of the 2,300 firms on the city job board.")
    rws = []
    for i in list(range(43)) + list(range(170, 212)):
        rws.append([D["name"][i], f"{s[i]:.2f}", "most open" if f[i] == 4 else "least open", f"{w[i]:,}", f"{D['before'][i]:+.1f}", f"{D['after'][i]:+.1f}"])
    T["groups"] = table("The job groups of the most open and the least open fifth.",
                        ["Job group", "Openness score", "Fifth", "Workers 2023 Q1", "Change before (%)", "Change after (%)"], rws,
                        "Changes over two years: before, 2021 Q1 to 2023 Q1; after, 2023 Q1 to 2025 Q1.", small=True, widths=[34, 12, 13, 14, 13, 13])
    # hours and flows: quarterly rates per 100 workers, means over the eight quarters before and after 2023 Q1
    rng = np.random.default_rng(77)
    flows = {}
    for k in range(5):
        jb = 4.3 + rng.normal(0, 0.1)
        ja = jb - (0.5 if k == 4 else 0.2 + 0.05 * k)
        grow_b, grow_a = D["before"][f == k].mean() / 8, D["after"][f == k].mean() / 8   # net joiners per quarter must match the growth
        flows[k] = {"join_b": jb, "join_a": ja, "leave_b": jb - grow_b, "leave_a": ja - grow_a,
                    "hours_b": 34.6 - 0.8 * (k == 4) + rng.normal(0, 0.2), "hours_chg": -0.3 if k == 4 else -0.1 - 0.05 * (k == 2)}
    D["flows"] = flows
    rws = []
    for k in (4, 3, 2, 1, 0):
        x = flows[k]
        rws.append([labels[k], f"{x['join_b']:.1f}", f"{x['join_a']:.1f}", f"{x['leave_b']:.1f}", f"{x['leave_a']:.1f}", f"{x['hours_b']:.1f}", f"{x['hours_chg']:+.1f}%"])
    T["flows"] = table("Workers who joined and left per quarter, and weekly hours, by part.",
                       ["Part", "Joined, before", "Joined, after", "Left, before", "Left, after", "Weekly hours per worker, 2023 Q1", "Change in hours, 2023 Q1 to 2025 Q1"], rws,
                       "Joined and left: per 100 workers per quarter, mean of the eight quarters before and the eight quarters after 2023 Q1.")
    rws = []
    for q in range(17):
        rws.append([QUARTERS[q]] + [f"{100 + D['level'][f == k, q].mean():.1f}" for k in (4, 3, 2, 1, 0)])
    T["quarters"] = table("Workers in each part by quarter (2023 Q1 = 100).", ["Quarter", "Most open", "Fourth", "Middle", "Second", "Least open"], rws,
                          "Mean over the job groups of each part; each job group counts once.")
    # the main comparison inside groups of firms: made-up estimates around the main result, with wider intervals for smaller groups
    rng = np.random.default_rng(31)
    groups = [("Firms with 10 to 49 workers", 1480, 31200), ("Firms with 50 to 249 workers", 690, 52400), ("Firms with 250 workers or more", 130, 64400),
              ("Banks and insurance", 140, 18900), ("Public offices", 90, 21700), ("Shops and trade", 610, 29800), ("Health and care", 260, 26300),
              ("Building and repair", 520, 17100), ("Other services", 680, 34200)]
    sub = []
    for name, firms, workers in groups:
        se = 0.87 * sqrt(148000 / workers) * 0.6
        est = -0.4 + rng.normal(0, 0.5)
        sub.append((name, firms, workers, est, est - 1.96 * se, est + 1.96 * se))
    D["sub"] = sub
    T["sub"] = table("The main comparison within groups of firms: most open minus least open fifth, change after (per cent).",
                     ["Group of firms", "Firms", "Workers 2023 Q1", "Estimate (95% interval)"],
                     [[n, f"{a:,}", f"{b:,}", f"{e:+.1f} ({lo:+.1f} to {hi:+.1f})".replace("-0.0 (", "0.0 (")] for n, a, b, e, lo, hi in sub],
                     "The first three rows split the firms by size, the last six by trade. Groups of firms with few workers in one of the two fifths have wide intervals.")
    T["allfirms"] = table("The main comparison with and without the firms that opened or closed during the period.",
                          ["Firms included", "Firms", "Workers 2023 Q1", "Most open minus least open fifth, change after (95% interval)"],
                          [["Firms that reported in every quarter (main result)", "2,300", "148,000", "-0.4 (-2.1 to +1.3)"],
                           ["All firms that reported in 2023 Q1 or 2025 Q1, counting a closed firm as zero and a new firm from zero", "2,780", "161,400", "-0.6 (-2.5 to +1.3)"],
                           ["All firms, without the 24 firms that moved to another district", "2,756", "159,900", "-0.6 (-2.5 to +1.3)"]],
                          "A firm that closed counts with all its workers as a loss; a new firm counts with all its workers as a gain.")
    return T


def figures(D):
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for i, (n, a, b, e, lo, hi) in enumerate(D["sub"]):
        ax.plot([lo, hi], [i, i], color=DARK, lw=1)
        ax.plot(e, i, "o", color=ACCENT, ms=5)
    ax.axvline(0, color="#999999", lw=0.8)
    ax.axvline(-0.4, color=ACCENT, lw=0.6, ls="--")
    ax.set_yticks(range(len(D["sub"])), [s[0] for s in D["sub"]], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Most open minus least open fifth, change after (per cent); dashed: all firms")
    save_figure(fig, HERE, "fig5.png")

    f, lvl = D["fifth"], D["level"]
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    d, lo, hi = [], [], []
    for q in range(17):
        c = comp(lvl[:, q], f, 4)
        d.append(c[0]); lo.append(c[1]); hi.append(c[2])
    ax.fill_between(range(17), lo, hi, color="#a9c1dc", alpha=0.6, lw=0)
    ax.plot(range(17), d, "o-", color=ACCENT, ms=3, lw=1.2)
    ax.axhline(0, color="#999999", lw=0.8)
    ax.axvline(BASE + 0.5, color="#999999", ls="--", lw=0.8)
    ax.text(BASE + 0.6, 2.4, "chat assistants common\n(spring 2023)", fontsize=7, va="top")
    ax.set_ylim(-3, 3)
    ax.set_xticks(range(0, 17, 2), [QUARTERS[i] for i in range(0, 17, 2)], rotation=45, ha="right", fontsize=7)
    ax.set_ylabel("Most open minus least\nopen fifth (per cent)")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    labels = ["Least open", "Second", "Middle", "Fourth", "Most open"]
    for k, color in zip(range(5), ["#d9d9d9", "#a9c1dc", "#8c8c8c", "#5b84b1", ACCENT]):
        m = f == k
        ax.plot(range(17), 100 + lvl[m].mean(axis=0), lw=1.4 if k in (0, 4) else 0.9, color=color, label=labels[k])
    ax.axvline(BASE + 0.5, color="#999999", ls="--", lw=0.8)
    ax.set_xticks(range(0, 17, 2), [QUARTERS[i] for i in range(0, 17, 2)], rotation=45, ha="right", fontsize=7)
    ax.set_ylabel("Workers (2023 Q1 = 100)")
    ax.legend(fontsize=7, frameon=False, ncol=5, loc="upper left")
    ax.set_ylim(95, 106)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    x = D["flows"]
    labels = ["Least open", "Second", "Middle", "Fourth", "Most open"]
    pos = np.arange(5)
    ax.bar(pos - 0.18, [x[k]["join_b"] for k in range(5)], 0.36, color="#a9c1dc", label="Before (2021 Q2 to 2023 Q1)")
    ax.bar(pos + 0.18, [x[k]["join_a"] for k in range(5)], 0.36, color=ACCENT, label="After (2023 Q2 to 2025 Q1)")
    ax.set_xticks(pos, labels)
    ax.set_ylabel("Workers who joined, per\n100 workers and quarter")
    ax.set_ylim(0, 5.5)
    ax.legend(fontsize=7, frameon=False, ncol=2, loc="upper left")
    save_figure(fig, HERE, "fig4.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    ax.scatter(D["score"], D["after"], s=8, color=ACCENT, alpha=0.7)
    b = np.polyfit(D["score"], D["after"], 1)
    xs = np.linspace(0, 1, 2)
    ax.plot(xs, np.polyval(b, xs), color=DARK, lw=1)
    ax.axhline(0, color="#999999", lw=0.6)
    ax.set_xlabel("Openness score of the job group")
    ax.set_ylabel("Change in workers,\n2023 Q1 to 2025 Q1 (%)")
    save_figure(fig, HERE, "fig3.png")


def main():
    D = make()
    save_tables(HERE, tables(D))
    figures(D)
    with open(HERE / "jobgroups.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["job_group", "openness_score", "fifth", "workers_2023Q1", "change_before_pct", "change_after_pct", "pay_change_pct", "ads_2022", "ads_2024"])
        for i in range(len(D["score"])):
            wr.writerow([D["name"][i], f"{D['score'][i]:.2f}", int(D["fifth"][i]) + 1, D["workers"][i], f"{D['before'][i]:.2f}", f"{D['after'][i]:.2f}",
                         f"{D['pay'][i]:.2f}", D["ads22"][i], D["ads24"][i]])
    return D


if __name__ == "__main__":
    D = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        if k == "groups":
            continue
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
    s = D["score"]
    print("\nscore > 0.7:", (s > 0.7).sum(), "of", len(s), "| median score", round(float(np.median(s)), 2))
    print("first named groups:", D["name"][:5], D["name"][-5:])
    print("workers top/bottom:", D["workers"][D["fifth"] == 4].sum(), D["workers"][D["fifth"] == 0].sum())
    print("all groups mean change after/before:", round(D["after"].mean(), 2), round(D["before"].mean(), 2))
