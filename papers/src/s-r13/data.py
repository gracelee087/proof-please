"""Made-up data of the pay study (s-r13). Every firm, worker and number is invented for the game Proof, Please!

Office workers in 140 firms that brought in AI tools in 2024 with the city's tools grant, and in 150 firms that applied for the
same grant in 2024 but were placed on the waiting list until 2026. Monthly pay and weekly hours from the city pay records,
2021 to 2025, in crowns before tax.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
GROUPS = {"ai": ("AI firms", 140, 5200), "wait": ("Waiting-list firms", 150, 5600)}
SECTORS = ["Finance and insurance", "Business services", "Public offices", "Shops and wholesale", "Transport and harbor", "Other sectors"]
SECTOR_P = {"ai": [.22, .27, .12, .15, .11, .13], "wait": [.20, .26, .14, .16, .11, .13]}
JOBS = {"Clerks and data entry": (2150, .30), "Customer service": (2250, .17), "Secretaries and assistants": (2450, .16),
        "Accounts and payroll": (2750, .17), "Specialists and advisers": (3500, .13), "Managers": (4600, .07)}
FIFTHS = ["Lowest fifth", "Second fifth", "Middle fifth", "Fourth fifth", "Highest fifth"]
TARGET = [0.2, 1.1, 1.8, 3.2, 6.1]       # extra pay growth 2023 to 2025 in AI firms, percentage points, by fifth
PRE = [0.3, -0.2, 0.4, -0.3, 0.2]        # the same difference for 2021 to 2023, before the tools
ROLE_P = {"ai": [.01, .02, .03, .05, .09], "wait": [.00, .01, .01, .01, .02]}
ROLE_TITLES = ["AI lead for accounts", "team lead", "AI tool coordinator", "lead for customer replies", "AI checker for reports",
               "process lead", "AI trainer for staff", "data and AI lead", "lead clerk for AI cases", "AI quality lead"]
PRICES = 5.0                              # rise of consumer prices from 2023 to 2025, per cent


def make():
    rng = np.random.default_rng(2026 + 13)
    workers, firms = [], []
    for g, (_, n_firms, n_workers) in GROUPS.items():
        w = rng.lognormal(0, 0.8, n_firms)
        sizes = 5 + rng.multinomial(n_workers - 5 * n_firms, w / w.sum())
        for f, size in enumerate(sizes):
            fid = f"{g}{f:03d}"
            fe = float(rng.normal(0, 0.08))
            growth_fe = float(rng.normal(0, 0.015))
            sector = int(rng.choice(len(SECTORS), p=SECTOR_P[g]))
            firms.append({"id": fid, "group": g, "size": int(size), "sector": sector})
            for _ in range(size):
                job = str(rng.choice(list(JOBS), p=[v[1] for v in JOBS.values()]))
                pay = JOBS[job][0] * np.exp(fe + rng.normal(0, 0.16))
                workers.append({"firm": fid, "group": g, "job": job, "pay23": float(pay), "growth_fe": growth_fe,
                                "woman": bool(rng.random() < 0.58), "age": int(np.clip(rng.normal(41, 11), 19, 66)),
                                "years": int(np.clip(rng.exponential(7), 0, 40)), "hours23": float(rng.choice([30, 32, 35, 37.5, 40], p=[.08, .1, .2, .42, .2]))})
    cuts = np.quantile([x["pay23"] for x in workers], [0.2, 0.4, 0.6, 0.8])
    for x in workers:
        x["fifth"] = int(np.searchsorted(cuts, x["pay23"]))
    for x in workers:
        q = x["fifth"]
        x["stay"] = bool(rng.random() < [0.84, 0.86, 0.87, 0.88, 0.88][q] - (0.008 if x["group"] == "ai" and q == 0 else 0))
        x["role"] = False
    for g in GROUPS:
        for q in range(5):
            stay = [x for x in workers if x["group"] == g and x["fifth"] == q and x["stay"]]
            for i in rng.choice(len(stay), round(ROLE_P[g][q] * len(stay)), replace=False):
                stay[i]["role"] = True
    for x in workers:
        x["role_title"] = str(rng.choice(ROLE_TITLES)) if x["role"] else ""
        g = 0.07 + x["growth_fe"] + rng.normal(0, 0.05) + (0.18 if x["role"] else 0.0)
        x["pay25"] = x["pay23"] * (1 + g)
        x["pay24"] = x["pay23"] * (1 + g * 0.45 + rng.normal(0, 0.01))
        pre = 0.06 + rng.normal(0, 0.05)
        x["here21"] = bool(rng.random() < 0.8)
        x["pay21"] = x["pay23"] / (1 + pre)
        x["pay22"] = x["pay21"] * (1 + pre * 0.5 + rng.normal(0, 0.01))
        x["hours25"] = float(x["hours23"] + rng.choice([0, 0, 0, 0, 0, 0, 0, 0, -2.5, 2.5]))
    # set the differences between the groups exactly, keeping each worker's own changes
    for q in range(5):
        for key_a, key_b, tgt, sel in (("pay23", "pay25", TARGET[q], lambda x: x["stay"]), ("pay21", "pay23", PRE[q], lambda x: x["stay"] and x["here21"])):
            wait = [x for x in workers if x["group"] == "wait" and x["fifth"] == q and sel(x)]
            ai = [x for x in workers if x["group"] == "ai" and x["fifth"] == q and sel(x)]
            gw = sum(x[key_b] for x in wait) / sum(x[key_a] for x in wait)
            ga = sum(x[key_b] for x in ai) / sum(x[key_a] for x in ai)
            if key_a == "pay23":
                f = (gw + tgt / 100) / ga
                for x in ai:
                    x["pay25"] *= f
                    x["pay24"] *= f ** 0.45
            else:
                f = ga / (gw + tgt / 100)
                for x in ai:
                    x["pay21"] *= f
                    x["pay22"] *= f ** 0.5
    # joiners between 2023 and 2025
    joiners = {"ai": 690, "wait": 790}
    return workers, firms, cuts, joiners


def growth(ws, a="pay23", b="pay25"):
    return 100 * (sum(x[b] for x in ws) / sum(x[a] for x in ws) - 1)


def boot_diff(rng, workers, q, a, b, sel, reps=400):
    """Difference in growth (AI minus waiting list) with a 95% interval from drawing firms again."""
    out = []
    by_firm = {}
    for x in workers:
        if x["fifth"] == q and sel(x):
            k = by_firm.setdefault(x["firm"], [x["group"], 0.0, 0.0])
            k[1] += x[a]
            k[2] += x[b]
    firms = {g: np.array([[v[1], v[2]] for v in by_firm.values() if v[0] == g]) for g in GROUPS}
    for _ in range(reps):
        gr = {}
        for g, arr in firms.items():
            s = arr[rng.integers(0, len(arr), len(arr))].sum(axis=0)
            gr[g] = s[1] / s[0]
        out.append(100 * (gr["ai"] - gr["wait"]))
    return np.percentile(out, [2.5, 97.5])


def tables(workers, firms, cuts, joiners):
    rng = np.random.default_rng(13)
    t, s = {}, {}
    rows = []
    for label, fn in (("Firms", lambda g: f"{sum(f['group'] == g for f in firms)}"),
                      ("Office workers in 2023", lambda g: f"{sum(x['group'] == g for x in workers):,}"),
                      ("Office workers per firm, median", lambda g: f"{int(np.median([f['size'] for f in firms if f['group'] == g]))}"),
                      *[(f"Firms in {name.lower()}", lambda g, i=i: f"{100 * np.mean([f['sector'] == i for f in firms if f['group'] == g]):.0f}%") for i, name in enumerate(SECTORS)],
                      ("Mean monthly pay in 2023 (crowns)", lambda g: f"{np.mean([x['pay23'] for x in workers if x['group'] == g]):,.0f}"),
                      ("Women", lambda g: f"{100 * np.mean([x['woman'] for x in workers if x['group'] == g]):.0f}%"),
                      ("Mean age (years)", lambda g: f"{np.mean([x['age'] for x in workers if x['group'] == g]):.1f}"),
                      ("Mean years with the firm", lambda g: f"{np.mean([x['years'] for x in workers if x['group'] == g]):.1f}"),
                      ("Mean weekly hours in 2023", lambda g: f"{np.mean([x['hours23'] for x in workers if x['group'] == g]):.1f}")):
        rows.append([label, fn("ai"), fn("wait")])
    t["firms"] = table("Firms and office workers in 2023.", ["", "AI firms", "Waiting-list firms"], rows,
                       "AI firms received the city's tools grant in 2024. Waiting-list firms applied for the grant in 2024 and were placed on the waiting list until 2026.",
                       widths=[52, 24, 24])

    bounds = [0, *[round(c) for c in cuts], None]
    rows = []
    for q in range(5):
        lo, hi = bounds[q], bounds[q + 1]
        rng_txt = f"under {hi:,}" if q == 0 else (f"{lo:,} or more" if hi is None else f"{lo:,} to {hi - 1:,}")
        rows.append([FIFTHS[q], rng_txt, f"{sum(x['fifth'] == q and x['group'] == 'ai' for x in workers):,}",
                     f"{sum(x['fifth'] == q and x['group'] == 'wait' for x in workers):,}"])
    t["fifths"] = table("Fifths of monthly pay in 2023.", ["Fifth", "Monthly pay in 2023 (crowns)", "AI firms", "Waiting-list firms"], rows,
                        "Fifths of the 10,800 office workers of both groups together.", widths=[24, 32, 22, 22])
    s["cuts"] = [round(c) for c in cuts]

    rows, s["main"] = [], []
    for q in range(5):
        st = lambda x: x["stay"]
        ga = growth([x for x in workers if x["group"] == "ai" and x["fifth"] == q and st(x)])
        gw = growth([x for x in workers if x["group"] == "wait" and x["fifth"] == q and st(x)])
        lo, hi = boot_diff(rng, workers, q, "pay23", "pay25", st)
        rows.append([FIFTHS[q], f"{ga:.1f}%", f"{gw:.1f}%", f"{ga - gw:+.1f}", f"{lo:+.1f} to {hi:+.1f}"])
        s["main"].append((round(ga, 1), round(gw, 1), round(ga - gw, 1), round(lo, 1), round(hi, 1)))
    st = lambda x: x["stay"]
    ga = growth([x for x in workers if x["group"] == "ai" and st(x)])
    gw = growth([x for x in workers if x["group"] == "wait" and st(x)])
    rows.append(["All office workers", f"{ga:.1f}%", f"{gw:.1f}%", f"{ga - gw:+.1f}", ""])
    s["main_all"] = (round(ga, 1), round(gw, 1), round(ga - gw, 1))
    t["main"] = table("Growth of monthly pay from 2023 to 2025, for office workers who stayed in the same firm.",
                      ["Fifth of pay in 2023", "AI firms", "Waiting-list firms", "Difference (points)", "95% interval"], rows,
                      "Growth of the mean monthly pay of the same workers. Prices rose by 5.0% in these two years. The interval comes from drawing the firms again 400 times.",
                      widths=[26, 15, 19, 19, 21])

    rows = []
    for q in range(5):
        r = [FIFTHS[q]]
        for g in GROUPS:
            ws = [x for x in workers if x["group"] == g and x["fifth"] == q and x["stay"]]
            r += [f"{np.mean([x['hours23'] for x in ws]):.1f}", f"{np.mean([x['hours25'] for x in ws]):.1f}"]
        rows.append(r)
    t["hours"] = table("Mean weekly hours of the office workers who stayed, 2023 and 2025.",
                       ["Fifth of pay in 2023", "AI firms 2023", "AI firms 2025", "Waiting list 2023", "Waiting list 2025"], rows, "",
                       widths=[28, 18, 18, 18, 18])

    rows = []
    s["roles"] = []
    for q in range(5):
        r = [FIFTHS[q]]
        for g in GROUPS:
            ws = [x for x in workers if x["group"] == g and x["fifth"] == q and x["stay"]]
            k = sum(x["role"] for x in ws)
            r += [f"{k} of {len(ws)}", f"{100 * k / len(ws):.0f}%"]
            s["roles"].append((g, q, k, len(ws)))
        rows.append(r)
    t["roles"] = table("Office workers who stayed and got a new role with \"AI\" or \"lead\" in its title between 2023 and 2025.",
                       ["Fifth of pay in 2023", "AI firms", "Share", "Waiting-list firms", "Share"], rows, "", widths=[26, 20, 12, 22, 12])

    role_pay = [x["pay25"] / x["pay23"] - 1 for x in workers if x["role"] and x["group"] == "ai"]
    other_pay = [x["pay25"] / x["pay23"] - 1 for x in workers if x["stay"] and not x["role"] and x["group"] == "ai"]
    s["role_gain"] = (round(100 * np.median(role_pay)), round(100 * np.median(other_pay)))
    rows, s["norole"] = [], []
    for q in range(5):
        sel = lambda x: x["stay"] and not x["role"]
        ga = growth([x for x in workers if x["group"] == "ai" and x["fifth"] == q and sel(x)])
        gw = growth([x for x in workers if x["group"] == "wait" and x["fifth"] == q and sel(x)])
        lo, hi = boot_diff(rng, workers, q, "pay23", "pay25", sel)
        rows.append([FIFTHS[q], s["main"][q][2] and f"{s['main'][q][2]:+.1f}", f"{ga - gw:+.1f}", f"{lo:+.1f} to {hi:+.1f}",
                     f"{s['main'][q][2] - (ga - gw):+.1f}"])
        s["norole"].append((round(ga - gw, 1), round(lo, 1), round(hi, 1)))
    t["norole"] = table("How much of the difference comes from new roles? The difference in pay growth with and without the workers who got a new role.",
                        ["Fifth of pay in 2023", "All who stayed", "Without new roles", "95% interval", "Part due to new roles"], rows,
                        "Differences in percentage points, AI firms minus waiting-list firms.", widths=[26, 17, 19, 21, 17])

    rows = []
    for job in JOBS:
        ga = growth([x for x in workers if x["group"] == "ai" and x["job"] == job and x["stay"]])
        gw = growth([x for x in workers if x["group"] == "wait" and x["job"] == job and x["stay"]])
        n = sum(x["job"] == job and x["stay"] for x in workers)
        mp = np.median([x["pay23"] for x in workers if x["job"] == job])
        rows.append([job, f"{n:,}", f"{mp:,.0f}", f"{ga:.1f}%", f"{gw:.1f}%", f"{ga - gw:+.1f}"])
    t["jobs"] = table("Growth of monthly pay from 2023 to 2025 by kind of office job, for workers who stayed.",
                      ["Kind of job", "Workers", "Median pay 2023", "AI firms", "Waiting list", "Difference"], rows, "", widths=[30, 12, 16, 14, 14, 14])

    rows, s["pre"] = [], []
    for q in range(5):
        sel = lambda x: x["stay"] and x["here21"]
        ga = growth([x for x in workers if x["group"] == "ai" and x["fifth"] == q and sel(x)], "pay21", "pay23")
        gw = growth([x for x in workers if x["group"] == "wait" and x["fifth"] == q and sel(x)], "pay21", "pay23")
        lo, hi = boot_diff(rng, workers, q, "pay21", "pay23", sel)
        rows.append([FIFTHS[q], f"{ga:.1f}%", f"{gw:.1f}%", f"{ga - gw:+.1f}", f"{lo:+.1f} to {hi:+.1f}"])
        s["pre"].append((round(ga - gw, 1), round(lo, 1), round(hi, 1)))
    t["pre"] = table("Before the tools: growth of monthly pay from 2021 to 2023, for the same kinds of workers.",
                     ["Fifth of pay in 2023", "AI firms", "Waiting-list firms", "Difference (points)", "95% interval"], rows,
                     "Workers who were in the same firm in 2021, 2023 and 2025.", widths=[26, 15, 19, 19, 21])
    s["n_pre"] = sum(x["stay"] and x["here21"] for x in workers)

    rows = []
    variants = [("Main result: monthly pay, all firms", lambda x: x["stay"], "pay23", "pay25"),
                ("Hourly pay instead of monthly pay", lambda x: x["stay"], "h23", "h25"),
                ("Only firms with 20 or more office workers", lambda x: x["stay"] and x["big"], "pay23", "pay25"),
                ("Without the 1% largest and 1% smallest changes", lambda x: x["stay"] and not x["extreme"], "pay23", "pay25"),
                ("Only workers with at least two years in the firm", lambda x: x["stay"] and x["years"] >= 2, "pay23", "pay25")]
    sizes = {f["id"]: f["size"] for f in firms}
    ch = np.array([x["pay25"] / x["pay23"] for x in workers if x["stay"]])
    lo_c, hi_c = np.percentile(ch, [1, 99])
    for x in workers:
        x["h23"], x["h25"] = x["pay23"] / x["hours23"], x["pay25"] / x["hours25"]
        x["big"] = sizes[x["firm"]] >= 20
        x["extreme"] = x["stay"] and not (lo_c <= x["pay25"] / x["pay23"] <= hi_c)
    s["robust"] = []
    for label, sel, a, b in variants:
        r = [label]
        for q in (0, 4):
            ga = growth([x for x in workers if x["group"] == "ai" and x["fifth"] == q and sel(x)], a, b)
            gw = growth([x for x in workers if x["group"] == "wait" and x["fifth"] == q and sel(x)], a, b)
            r.append(f"{ga - gw:+.1f}")
        rows.append(r)
        s["robust"].append(r)
    t["robust"] = table("The difference for the lowest and the highest fifth under other choices.", ["Choice", "Lowest fifth", "Highest fifth"], rows,
                        "Differences in pay growth from 2023 to 2025 in percentage points, AI firms minus waiting-list firms.", widths=[60, 20, 20])
    s["big_firms"] = (sum(f["size"] >= 20 for f in firms), sum(x["big"] for x in workers))

    rows = []
    for g, (name, _, n) in GROUPS.items():
        left = sum((not x["stay"]) for x in workers if x["group"] == g)
        n25 = n - left + joiners[g]
        rows.append([name, f"{n:,}", f"{left:,} ({100 * left / n:.1f}%)", f"{joiners[g]:,}", f"{n25:,}", f"{100 * (n25 - n) / n:+.1f}%"])
        s[f"flow_{g}"] = (n, left, joiners[g], n25)
    t["flows"] = table("Office workers who left and joined, 2023 to 2025.", ["Firms", "Office workers 2023", "Left by 2025", "Joined", "Office workers 2025",
                                                                             "Change"], rows, "", widths=[22, 17, 17, 11, 17, 16])
    rows = []
    for q in range(5):
        r = [FIFTHS[q]]
        for g in GROUPS:
            ws = [x for x in workers if x["group"] == g and x["fifth"] == q]
            r.append(f"{100 * np.mean([not x['stay'] for x in ws]):.1f}%")
        rows.append(r)
    t["leavers"] = table("Share of the office workers of 2023 who had left their firm by 2025.", ["Fifth of pay in 2023", "AI firms", "Waiting-list firms"],
                         rows, "", widths=[40, 30, 30])

    rt = [x["role_title"] for x in workers if x["role"]]
    rows = [[k, f"{sum(r == k and x['group'] == 'ai' for r, x in zip(rt, [y for y in workers if y['role']]))}",
             f"{sum(r == k and x['group'] == 'wait' for r, x in zip(rt, [y for y in workers if y['role']]))}"] for k in ROLE_TITLES]
    t["titles"] = table("The new role titles, as given in the pay records.", ["Title", "AI firms", "Waiting-list firms"], rows,
                        "Titles were cleaned as in the city's job ads statistics.", widths=[50, 25, 25])
    def diff(sel, q, a="pay23", b="pay25"):
        ga = growth([x for x in workers if x["group"] == "ai" and x["fifth"] == q and sel(x)], a, b)
        gw = growth([x for x in workers if x["group"] == "wait" and x["fifth"] == q and sel(x)], a, b)
        return ga - gw

    rows = []
    for label, sel in (("Women", lambda x: x["stay"] and x["woman"]), ("Men", lambda x: x["stay"] and not x["woman"]),
                       ("Under 35 years", lambda x: x["stay"] and x["age"] < 35), ("35 to 49 years", lambda x: x["stay"] and 35 <= x["age"] < 50),
                       ("50 years or more", lambda x: x["stay"] and x["age"] >= 50)):
        rows.append([label, f"{sum(sel(x) for x in workers):,}", *[f"{diff(sel, q):+.1f}" for q in range(5)]])
    t["groups"] = table("Difference in pay growth from 2023 to 2025 by sex and age, for workers who stayed.",
                        ["Workers", "n", "Lowest", "Second", "Middle", "Fourth", "Highest"], rows,
                        "Differences in percentage points, AI firms minus waiting-list firms, by fifth of pay in 2023.", widths=[22, 10, 13, 13, 13, 14, 15])

    sec = {f["id"]: f["sector"] for f in firms}
    rows = []
    for i, name in enumerate(SECTORS):
        sel = lambda x, i=i: x["stay"] and sec[x["firm"]] == i
        na = sum(f["sector"] == i and f["group"] == "ai" for f in firms)
        nw = sum(f["sector"] == i and f["group"] == "wait" for f in firms)
        rows.append([name, f"{na} and {nw}", f"{diff(sel, 0):+.1f}", f"{diff(sel, 4):+.1f}"])
    t["sectors"] = table("Difference in pay growth for the lowest and the highest fifth, by sector.",
                         ["Sector", "Firms (AI and waiting list)", "Lowest fifth", "Highest fifth"], rows,
                         "Differences in percentage points. With few firms in a sector, single results can vary much by chance.", widths=[34, 26, 20, 20])

    rows = []
    for g in GROUPS:
        for q in range(5):
            ws = [x for x in workers if x["group"] == g and x["fifth"] == q and x["stay"] and x["here21"]]
            rows.append([GROUPS[g][0] if q == 0 else "", FIFTHS[q], *[f"{np.mean([x[f'pay{y}'] for x in ws]):,.0f}" for y in (21, 22, 23, 24, 25)]])
    t["years"] = table("Mean monthly pay in crowns, October 2021 to October 2025, of the workers who were in the same firm in 2021, 2023 and 2025.",
                       ["Firms", "Fifth of pay in 2023", "2021", "2022", "2023", "2024", "2025"], rows, "", widths=[18, 22, 12, 12, 12, 12, 12])
    gaps = {g: [] for g in GROUPS}
    for f in firms:
        ws = [x for x in workers if x["firm"] == f["id"] and x["stay"]]
        top, bot = [x for x in ws if x["fifth"] == 4], [x for x in ws if x["fifth"] == 0]
        if len(top) >= 3 and len(bot) >= 3:
            gaps[f["group"]].append(growth(top) - growth(bot))
    rows = []
    for g in GROUPS:
        a = np.array(gaps[g])
        rows.append([GROUPS[g][0], f"{len(a)}", f"{np.median(a):+.1f}", f"{np.sum(a > 0)} ({100 * np.mean(a > 0):.0f}%)",
                     f"{np.sum(a > 5)} ({100 * np.mean(a > 5):.0f}%)"])
    t["firmgaps"] = table("Firms by the gap in pay growth between their highest and their lowest fifth, 2023 to 2025.",
                          ["Firms", "Firms with three or more stayers in both fifths", "Median gap (points)", "Gap above zero", "Gap above 5 points"],
                          rows, "Gap: pay growth of the highest fifth minus pay growth of the lowest fifth within the same firm.", widths=[22, 26, 18, 17, 17])
    s["gaps"] = gaps
    s["top_crowns"] = round(s["cuts"][3] * s["main"][4][2] / 100)
    s["n"] = {g: sum(x["group"] == g for x in workers) for g in GROUPS}
    s["stayers"] = {g: sum(x["group"] == g and x["stay"] for x in workers) for g in GROUPS}
    import re
    for x in t.values():
        x["rows"] = [[re.sub(r"(?<![\w])-(?=\d)", "–", c) if isinstance(c, str) else c for c in row] for row in x["rows"]]
    return t, s


def figures(workers, s):
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    x = np.arange(5)
    d = [m[2] for m in s["main"]]
    err = [[m[2] - m[3] for m in s["main"]], [m[4] - m[2] for m in s["main"]]]
    ax.bar(x, d, color=ACCENT, width=0.55)
    ax.errorbar(x, d, yerr=err, fmt="none", ecolor=DARK, capsize=3, lw=1)
    ax.axhline(0, color=DARK, lw=0.8)
    ax.set_xticks(x, FIFTHS, fontsize=8)
    ax.set_ylabel("Extra pay growth in AI firms,\n2023 to 2025 (points)")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    years = [2021, 2022, 2023, 2024, 2025]
    for g, ls in (("ai", "-"), ("wait", "--")):
        for q, color in ((0, SHADES[5]), (4, SHADES[0])):
            ws = [w for w in workers if w["group"] == g and w["fifth"] == q and w["stay"] and w["here21"]]
            base = sum(w["pay23"] for w in ws)
            ax.plot(years, [100 * sum(w[f"pay{y % 100}"] for w in ws) / base for y in years], ls=ls, color=color, marker="o", ms=3,
                    label=f"{'AI firms' if g == 'ai' else 'Waiting list'}, {FIFTHS[q].lower()}")
    ax.axvline(2023.5, color="#999999", lw=0.8, ls=":")
    ax.text(2023.55, 92, "tools\nbrought in", fontsize=7, color="#666666")
    ax.set_xticks(years)
    ax.set_ylabel("Mean monthly pay\n(2023 = 100)")
    ax.legend(fontsize=6.8, frameon=False, ncol=2, loc="upper left")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    with_roles = [m[2] for m in s["main"]]
    without = [m[0] for m in s["norole"]]
    ax.bar(x, without, color=SHADES[2], width=0.55, label="Same role")
    ax.bar(x, [a - b for a, b in zip(with_roles, without)], bottom=without, color=SHADES[0], width=0.55, label="New roles")
    ax.axhline(0, color=DARK, lw=0.8)
    ax.set_xticks(x, FIFTHS, fontsize=8)
    ax.set_ylabel("Extra pay growth (points)")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    for k, (key, label, color) in enumerate((("pre", "2021 to 2023 (before)", SHADES[2]), ("main", "2023 to 2025 (after)", ACCENT))):
        vals = [m[0] if key == "pre" else m[2] for m in s[key]]
        ax.bar(x + (k - 0.5) * 0.36, vals, width=0.36, color=color, label=label)
    ax.axhline(0, color=DARK, lw=0.8)
    ax.set_xticks(x, FIFTHS, fontsize=8)
    ax.set_ylabel("Difference in pay growth,\nAI firms minus waiting list (points)", fontsize=8)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    save_figure(fig, HERE, "fig4.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    names = list(JOBS)
    vals = []
    for job in names:
        ga = growth([w for w in workers if w["group"] == "ai" and w["job"] == job and w["stay"]])
        gw = growth([w for w in workers if w["group"] == "wait" and w["job"] == job and w["stay"]])
        vals.append(ga - gw)
    ax.barh(range(len(names)), vals, color=ACCENT, height=0.55)
    for i, v in enumerate(vals):
        ax.text(v + 0.1, i, f"{v:.1f}", va="center", fontsize=7.5)
    ax.set_yticks(range(len(names)), [f"{n} ({JOBS[n][0]:,})" for n in names], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Extra pay growth in AI firms, 2023 to 2025 (points)")
    save_figure(fig, HERE, "fig5.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    bins = np.arange(-16, 24, 2)
    ax.hist(s["gaps"]["wait"], bins=bins, color=SHADES[2], alpha=0.9, label="Waiting-list firms")
    ax.hist(s["gaps"]["ai"], bins=bins, color=ACCENT, alpha=0.6, label="AI firms")
    ax.axvline(0, color=DARK, lw=0.8)
    ax.set_xlabel("Pay growth of the highest fifth minus the lowest fifth in the same firm (points)")
    ax.set_ylabel("Firms")
    ax.legend(fontsize=7.5, frameon=False)
    save_figure(fig, HERE, "fig6.png")


def main():
    workers, firms, cuts, joiners = make()
    t, s = tables(workers, firms, cuts, joiners)
    save_tables(HERE, t)
    figures(workers, s)
    return t, s


if __name__ == "__main__":
    t, s = main()
    for name, x in t.items():
        print(f"\n== {name}: {x['caption']}")
        print(" | ".join(x["header"]))
        for row in x["rows"]:
            print(" | ".join(str(c) for c in row))
        print("note:", x["note"])
    print(s)
