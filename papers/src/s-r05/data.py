"""Made-up data of the study of new trainee contracts (s-r05). Every trade, firm and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes register.csv (one row per new trainee contract, 2019 to 2025), tables.json and the figures
next to this file. The study s-r06 reads the same register.csv.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

SEED = 505
YEARS = list(range(2019, 2026))
TOTAL = 61400
SEASON = [0.05, 0.06, 0.09, 0.12, 0.14, 0.15, 0.13, 0.08, 0.05, 0.05, 0.04, 0.04]
PRICES = {2019: 100.0, 2020: 101.2, 2021: 103.4, 2022: 109.1, 2023: 114.0, 2024: 117.2, 2025: 119.6}
DISTRICTS = ["Neon School", "Arcade Harbor", "Flood Street", "Lantern Hill", "Old Mill", "Tin Roof"]
# trade: group, contracts per year before, target change after (per cent), job group in s-r04, openness score of that group (None: not in the two outer fifths)
TRADES = {
    "Office clerk": ("office", 820, -14.0, "Office clerks, general", 0.83),
    "Bank clerk": ("office", 260, 0.0, "Bank counter clerks", 0.83),
    "Insurance clerk": ("office", 210, -9.0, "Insurance claims clerks", 0.83),
    "Media designer": ("office", 240, -19.0, None, None),
    "Tax office assistant": ("office", 180, -6.0, "Tax office clerks", 0.83),
    "Wholesale clerk": ("office", 390, -11.0, "Purchasing clerks", 0.83),
    "Travel clerk": ("office", 120, -12.0, "Travel booking clerks", 0.83),
    "Legal office clerk": ("office", 300, -10.0, "Legal secretaries", 0.83),
    "Electrician": ("hands", 820, 6.0, "Electricians", 0.15),
    "Plumber": ("hands", 520, 4.0, "Plumbers", 0.16),
    "Cook": ("hands", 680, -1.0, "Cooks", 0.04),
    "Carer": ("hands", 1150, 5.0, "Carers", 0.07),
    "Baker": ("hands", 310, -3.0, "Bakers", 0.14),
    "Bike mechanic": ("hands", 170, 2.0, "Bike mechanics", 0.11),
    "Roofer": ("hands", 260, 3.0, "Roofers", 0.02),
    "Hairdresser": ("hands", 520, -2.0, "Hairdressers", 0.15),
    "Joiner": ("hands", 380, 4.0, "Carpenters", 0.10),
    "Motor mechanic": ("hands", 760, 3.0, "Car mechanics", 0.11),
    "Painter": ("hands", 330, 1.0, "Painters and decorators", 0.14),
}
GROUP_TARGET = {"office": -11.0, "hands": 3.0}
TUNE = {"office": "Wholesale clerk", "hands": "Carer"}


def ramp_down(y, m):
    """Share of the fall in office trades reached in month m (0 to 11) of year y; the shape of the made-up register."""
    k = (y - 2022) * 12 + m - 9          # 0 = October 2022
    steps = [0.12, 0.24, 0.36, 0.45, 0.52, 0.58, 0.62, 0.68, 0.74, 0.80, 0.86, 0.92, 0.96]
    if k < 0:
        return 0.0
    return steps[k] if k < len(steps) else 1.0


def ramp_up(y, m):
    k = (y - 2023) * 12 + m
    return 0.0 if k < 0 else min(1.0, (k + 1) / 24)


def expected(trade, factor, noise):
    group, base = TRADES[trade][0], TRADES[trade][1]
    out = np.zeros((len(YEARS), 12))
    for i, y in enumerate(YEARS):
        flu = 0.95 if y == 2020 else 1.0
        for m in range(12):
            g = ramp_down(y, m) if group == "office" else ramp_up(y, m)
            out[i, m] = base * SEASON[m] * flu * (1 + (factor - 1) * g) * noise[i, m]
    return out


def change(counts):
    yearly = counts.sum(axis=1)
    return 100 * (yearly[4:].mean() / yearly[:4].mean() - 1)


def calibrate(rng):
    noise = {t: 1 + rng.normal(0, 0.03, (len(YEARS), 12)) for t in TRADES}
    factor = {}
    for t, (group, base, target, _, _) in TRADES.items():
        lo, hi = 0.5, 1.5
        for _ in range(60):
            mid = (lo + hi) / 2
            if change(expected(t, mid, noise[t])) < target:
                lo = mid
            else:
                hi = mid
        factor[t] = (lo + hi) / 2
    # the tuning trade of each group sets the group change exactly
    for group, tt in TUNE.items():
        lo, hi = 0.5, 1.5
        for _ in range(60):
            factor[tt] = (lo + hi) / 2
            c = change(sum(expected(t, factor[t], noise[t]) for t in TRADES if TRADES[t][0] == group))
            if c < GROUP_TARGET[group]:
                lo = factor[tt]
            else:
                hi = factor[tt]
    E = {t: expected(t, factor[t], noise[t]) for t in TRADES}
    scale = TOTAL / sum(e.sum() for e in E.values())
    counts = {t: np.round(E[t] * scale).astype(int) for t in TRADES}
    diff = TOTAL - sum(c.sum() for c in counts.values())
    big = counts["Carer"]
    for k in range(abs(diff)):     # put the last few contracts in the busiest months of the largest trade
        i, m = divmod(int(np.argsort(-big, axis=None)[k % 20]), 12)
        big[i, m] += int(np.sign(diff))
    return counts


def register(counts, rng):
    n_office, n_hands = 1650, 3300
    w_off = rng.lognormal(0, 1.0, n_office)
    w_hand = rng.lognormal(0, 1.0, n_hands)
    firm_district = {}
    firm_size = {}
    for f in range(n_office + n_hands):
        firm_district[f] = DISTRICTS[rng.choice(6, p=[0.24, 0.22, 0.12, 0.15, 0.14, 0.13])]
        w = (w_off[f] if f < n_office else w_hand[f - n_office])
        firm_size[f] = "1 to 9" if w < 0.6 else "10 to 49" if w < 1.6 else "50 to 249" if w < 4.0 else "250 or more"
    rows = []
    cid = 0
    for t, c in counts.items():
        office = TRADES[t][0] == "office"
        pool, w = (np.arange(n_office), w_off) if office else (np.arange(n_office, n_office + n_hands), w_hand)
        p = w / w.sum()
        for i, y in enumerate(YEARS):
            for m in range(12):
                n = int(c[i, m])
                firms = rng.choice(pool, n, p=p)
                for f in firms:
                    cid += 1
                    pay = (960 if office else 910) * PRICES[y] / 100 * (1 + rng.normal(0, 0.06))
                    rows.append({"contract": f"TC{cid:06d}", "month": f"{y}-{m + 1:02d}", "year": y, "trade": t, "group": "office" if office else "hands-on",
                                 "firm": f"F{int(f) + 1:05d}", "district": firm_district[int(f)], "firm_size": firm_size[int(f)], "pay": round(float(pay))})
    return rows


def yearly(rows, sel):
    out = {y: 0 for y in YEARS}
    for r in rows:
        if sel(r):
            out[r["year"]] += 1
    return out


def chg(d):
    b = np.mean([d[y] for y in YEARS[:4]])
    a = np.mean([d[y] for y in YEARS[4:]])
    return b, a, 100 * (a / b - 1)


def tables(rows):
    T, S = {}, {}
    rws = []
    for group, label in (("office", "Office trades"), ("hands-on", "Hands-on trades")):
        for t, v in TRADES.items():
            if ("office" if v[0] == "office" else "hands-on") != group:
                continue
            b, a, c = chg(yearly(rows, lambda r: r["trade"] == t))
            rws.append([t, label, f"{b:,.0f}", f"{a:,.0f}", f"{c:+.0f}%", f"{sum(1 for r in rows if r['trade'] == t):,}"])
        b, a, c = chg(yearly(rows, lambda r: r["group"] == group))
        S[group] = c
        rws.append([f"All {label.lower()}", "", f"{b:,.0f}", f"{a:,.0f}", f"{c:+.1f}%", f"{sum(1 for r in rows if r['group'] == group):,}"])
    b, a, c = chg(yearly(rows, lambda r: True))
    rws.append(["All trades", "", f"{b:,.0f}", f"{a:,.0f}", f"{c:+.1f}%", f"{len(rows):,}"])
    S["all"] = c
    T["trades"] = table("New trainee contracts per year, before and after spring 2023, by trade.",
                        ["Trade", "Group", "Per year, 2019 to 2022", "Per year, 2023 to 2025", "Change", "All contracts 2019 to 2025"], rws,
                        "Contracts counted by the year in which they were signed. Change: mean per year after minus mean per year before, in per cent of the mean before.")
    rws = []
    off, han = yearly(rows, lambda r: r["group"] == "office"), yearly(rows, lambda r: r["group"] == "hands-on")
    mo, mh = np.mean([off[y] for y in YEARS[:4]]), np.mean([han[y] for y in YEARS[:4]])
    for y in YEARS:
        rws.append([str(y), f"{off[y]:,}", f"{100 * off[y] / mo - 100:+.1f}%", f"{han[y]:,}", f"{100 * han[y] / mh - 100:+.1f}%", f"{off[y] + han[y]:,}"])
    rws.append(["All years", f"{sum(off.values()):,}", "", f"{sum(han.values()):,}", "", f"{len(rows):,}"])
    T["years"] = table("New trainee contracts by year of signing.", ["Year", "Office trades", "Office: difference from mean 2019 to 2022", "Hands-on trades",
                                                                     "Hands-on: difference from mean 2019 to 2022", "All trades"], rws)
    S["off"], S["han"] = off, han
    rws = []
    for d in DISTRICTS:
        b, a, c = chg(yearly(rows, lambda r: r["group"] == "office" and r["district"] == d))
        b2, a2, c2 = chg(yearly(rows, lambda r: r["group"] == "hands-on" and r["district"] == d))
        rws.append([d, f"{b:,.0f}", f"{a:,.0f}", f"{c:+.0f}%", f"{c2:+.0f}%"])
    T["district"] = table("New trainee contracts per year in office trades, by district of the firm.",
                          ["District", "Office: per year before", "Office: per year after", "Office: change", "Hands-on: change"], rws)
    rws = []
    for s in ["1 to 9", "10 to 49", "50 to 249", "250 or more"]:
        nf = len({r["firm"] for r in rows if r["group"] == "office" and r["firm_size"] == s})
        b, a, c = chg(yearly(rows, lambda r: r["group"] == "office" and r["firm_size"] == s))
        b2, a2, c2 = chg(yearly(rows, lambda r: r["group"] == "hands-on" and r["firm_size"] == s))
        rws.append([s, str(nf), f"{b:,.0f}", f"{a:,.0f}", f"{c:+.0f}%", f"{c2:+.0f}%"])
    T["size"] = table("New trainee contracts per year in office trades, by size of the firm.",
                      ["Workers in the firm", "Firms with office trainees", "Office: per year before", "Office: per year after", "Office: change", "Hands-on: change"], rws,
                      "Size from the firm's entry in the register of firms in 2022.")
    # pay
    rws = []
    S["pay"] = {}
    for group, label in (("office", "Office trades"), ("hands-on", "Hands-on trades")):
        pb = np.mean([r["pay"] for r in rows if r["group"] == group and r["year"] <= 2022])
        pa = np.mean([r["pay"] for r in rows if r["group"] == group and r["year"] >= 2023])
        rb = np.mean([r["pay"] * 100 / PRICES[r["year"]] for r in rows if r["group"] == group and r["year"] <= 2022])
        ra = np.mean([r["pay"] * 100 / PRICES[r["year"]] for r in rows if r["group"] == group and r["year"] >= 2023])
        S["pay"][group] = 100 * (ra / rb - 1)
        rws.append([label, f"{pb:,.0f}", f"{pa:,.0f}", f"{100 * (pa / pb - 1):+.1f}%", f"{rb:,.0f}", f"{ra:,.0f}", f"{100 * (ra / rb - 1):+.1f}%"])
    T["pay"] = table("Agreed monthly pay of new trainees in the first year (crowns).",
                     ["Group", "Before", "After", "Change", "Before, in crowns of 2019", "After, in crowns of 2019", "Change after prices"], rws,
                     "Before: contracts signed 2019 to 2022; after: 2023 to 2025. Prices: the city's price index, 2019 = 100 (2025: 119.6).")
    # experienced workers in the same firms, from the work insurance register
    ten = [("More than 5 years in the firm", 41850, 42270), ("1 to 5 years in the firm", 30120, 29640), ("Less than 1 year in the firm (new staff)", 9870, 8980),
           ("Trainees in training", 7810, 7020)]
    T["tenure"] = table(f"Office workers in the {len({r['firm'] for r in rows if r['group'] == 'office'}):,} firms that signed office trainee contracts, by years in the firm.",
                        ["Workers", "31 December 2022", "31 December 2025", "Change"],
                        [[a, f"{b:,}", f"{c:,}", f"{100 * (c / b - 1):+.1f}%"] for a, b, c in ten] +
                        [["All office workers", f"{sum(x[1] for x in ten):,}", f"{sum(x[2] for x in ten):,}", f"{100 * (sum(x[2] for x in ten) / sum(x[1] for x in ten) - 1):+.1f}%"]],
                        "Source: the city's work insurance register, in which every job is recorded with its first day. Office workers: workers in office job groups.")
    S["tenure"] = ten
    # link to the openness score of s-r04
    rws = []
    for t, v in TRADES.items():
        b, a, c = chg(yearly(rows, lambda r: r["trade"] == t))
        rws.append([t, v[3] or "(a job group outside the two outer fifths)", f"{v[4]:.2f}" if v[4] is not None else "-", f"{c:+.0f}%"])
    T["openness"] = table("Each trade, the job group that it leads to, the openness score of that job group, and the change in new contracts.",
                          ["Trade", "Job group", "Openness score", "Change in new contracts"], rws,
                          "Job groups and scores as in the staff count study of the City Work Office (2025): the most open fifth has scores from 0.66 to 0.91, "
                          "the least open fifth from 0.02 to 0.17.")
    # every trade and year
    rws = []
    for t in TRADES:
        d = yearly(rows, lambda r: r["trade"] == t)
        rws.append([t] + [f"{d[y]:,}" for y in YEARS])
    T["appendix"] = table("New trainee contracts by trade and year of signing.", ["Trade"] + [str(y) for y in YEARS], rws, small=True)
    # checks of the main comparison
    def chg_years(sel, before):
        d = yearly(rows, sel)
        bm = np.mean([d[y] for y in before])
        am = np.mean([d[y] for y in YEARS[4:]])
        return 100 * (am / bm - 1)
    office = lambda r: r["group"] == "office"  # noqa: E731
    hands = lambda r: r["group"] == "hands-on"  # noqa: E731
    by_firm_year = {}
    for r in rows:
        if office(r):
            by_firm_year.setdefault(r["firm"], set()).add(r["year"])
    steady = {f for f, ys in by_firm_year.items() if all(y in ys for y in YEARS[:4])}
    checks = [("Main comparison: 2023 to 2025 against 2019 to 2022", chg_years(office, YEARS[:4]), chg_years(hands, YEARS[:4])),
              ("Without 2020 in the years before", chg_years(office, [2019, 2021, 2022]), chg_years(hands, [2019, 2021, 2022])),
              ("Only 2022 as the year before", chg_years(office, [2022]), chg_years(hands, [2022])),
              ("Office trades without office clerks", chg_years(lambda r: office(r) and r["trade"] != "Office clerk", YEARS[:4]), None),
              ("Hands-on trades without carers and electricians", None, chg_years(lambda r: hands(r) and r["trade"] not in ("Carer", "Electrician"), YEARS[:4])),
              (f"Only the {len(steady)} firms that signed office contracts in every year from 2019 to 2022",
               chg_years(lambda r: office(r) and r["firm"] in steady, YEARS[:4]), None)]
    T["checks"] = table("Change in new trainee contracts per year under other choices.", ["Choice", "Office trades", "Hands-on trades"],
                        [[a_, f"{o:+.1f}%" if o is not None else "-", f"{h:+.1f}%" if h is not None else "-"] for a_, o, h in checks])
    # where the fall came from: firms that stopped, firms that took fewer, firms that took more, new firms
    def per_year(sel_years, f):
        return sum(1 for r in rows if office(r) and r["firm"] == f and r["year"] in sel_years) / len(sel_years)
    from collections import defaultdict
    cnt = defaultdict(lambda: [0, 0])
    for r in rows:
        if office(r):
            cnt[r["firm"]][0 if r["year"] <= 2022 else 1] += 1
    cats = {"Signed office contracts before, none after": [0, 0.0, 0.0], "Signed fewer per year after": [0, 0.0, 0.0],
            "Signed the same number per year": [0, 0.0, 0.0], "Signed more per year after": [0, 0.0, 0.0], "Signed none before, some after": [0, 0.0, 0.0]}
    for f, (b4, af) in cnt.items():
        bpy, apy = b4 / 4, af / 3
        k = ("Signed office contracts before, none after" if b4 and not af else "Signed none before, some after" if af and not b4 else
             "Signed fewer per year after" if apy < bpy - 1e-9 else "Signed more per year after" if apy > bpy + 1e-9 else "Signed the same number per year")
        cats[k][0] += 1
        cats[k][1] += bpy
        cats[k][2] += apy
    tot = sum(v[2] - v[1] for v in cats.values())
    T["firms"] = table("Where the fall in office contracts came from: firms grouped by what they did after spring 2023.",
                       ["Firms", "Number of firms", "Contracts per year before", "Contracts per year after", "Difference per year"],
                       [[k, f"{v[0]:,}", f"{v[1]:,.0f}", f"{v[2]:,.0f}", f"{v[2] - v[1]:+,.0f}"] for k, v in cats.items()] +
                       [["All firms", f"{sum(v[0] for v in cats.values()):,}", f"{sum(v[1] for v in cats.values()):,.0f}", f"{sum(v[2] for v in cats.values()):,.0f}", f"{tot:+,.0f}"]],
                       "Before: mean per year 2019 to 2022; after: mean per year 2023 to 2025. Most firms sign few office contracts, so many firms move between groups by chance.")
    rws = []
    for group, label in (("office", "Office trades"), ("hands-on", "Hands-on trades")):
        bef = [r for r in rows if r["group"] == group and r["year"] <= 2022]
        aft = [r for r in rows if r["group"] == group and r["year"] in (2023, 2024)]
        rws.append([label, f"{len(bef):,}", f"{100 * sum(r['ended_first_year'] for r in bef) / len(bef):.1f}%", f"{len(aft):,}",
                    f"{100 * sum(r['ended_first_year'] for r in aft) / len(aft):.1f}%"])
    T["ended"] = table("Contracts that ended in the first year of training.", ["Group", "Contracts signed 2019 to 2022", "Ended in the first year",
                                                                               "Contracts signed 2023 and 2024", "Ended in the first year"], rws,
                       "Contracts signed in 2025 are left out, because their first year was not over when the data were drawn.")
    rws = []
    for tr, v in TRADES.items():
        if v[0] != "office":
            continue
        rws.append([tr] + [f"{chg(yearly(rows, lambda r: r['trade'] == tr and r['district'] == d))[2]:+.0f}%" for d in DISTRICTS])
    T["tradedistrict"] = table("Change in new office trainee contracts per year, by trade and district.", ["Trade"] + DISTRICTS, rws,
                               "Small trades in small districts have few contracts per year, so single cells carry much chance.", small=True)
    S["season"] = [sum(1 for r in rows if int(r["month"][5:]) == m + 1) / len(rows) for m in range(12)]
    T["years"]["note"] = (f"{100 * sum(S['season'][3:7]):.0f}% of all contracts were signed in April to July, and "
                          f"{100 * sum(S['season'][8:12]):.0f}% in September to December.")
    S["n_office_firms"] = len({r["firm"] for r in rows if r["group"] == "office"})
    S["n_hands_firms"] = len({r["firm"] for r in rows if r["group"] == "hands-on"})
    for tb in T.values():
        tb["rows"] = [[("0%" if c in ("-0%", "+0%") else "0.0%" if c in ("-0.0%", "+0.0%") else c) for c in row] for row in tb["rows"]]
    return T, S


def figures(rows, S):
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    for key, label, color in (("off", "Office trades", ACCENT), ("han", "Hands-on trades", "#8c8c8c")):
        d = S[key]
        base = np.mean([d[y] for y in YEARS[:4]])
        ax.plot(YEARS, [100 * d[y] / base for y in YEARS], "o-", color=color, label=label, ms=4)
    ax.axvline(2022.5, color="#999999", lw=0.8, ls="--")
    ax.text(2022.55, 113, "spring 2023:\nchat assistants\nbecome common", fontsize=6.5, va="top", color="#666666")
    ax.set_ylim(80, 115)
    ax.set_ylabel("New contracts\n(mean 2019 to 2022 = 100)")
    ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    items = []
    for t, v in TRADES.items():
        _, _, c = chg(yearly(rows, lambda r: r["trade"] == t))
        items.append((c, t, v[0]))
    items.sort()
    ax.barh(range(len(items)), [c for c, _, _ in items], color=[ACCENT if g == "office" else "#a9c1dc" for _, _, g in items])
    ax.set_yticks(range(len(items)), [t for _, t, _ in items], fontsize=7.5)
    ax.axvline(0, color=DARK, lw=0.8)
    ax.set_xlabel("Change in new contracts per year, 2023 to 2025 against 2019 to 2022 (per cent)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=ACCENT, label="Office trades"), Patch(color="#a9c1dc", label="Hands-on trades")], fontsize=7, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.3))
    ten = S["tenure"]
    vals = [100 * (c / b - 1) for _, b, c in ten]
    ax.barh(range(len(ten)), vals, color=[ACCENT if v >= 0 else "#c0504d" for v in vals])
    for i, v in enumerate(vals):
        ax.text(v + (0.3 if v >= 0 else -0.3), i, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=7.5)
    ax.set_yticks(range(len(ten)), [a for a, _, _ in ten], fontsize=7.5)
    ax.invert_yaxis()
    ax.axvline(0, color=DARK, lw=0.8)
    ax.set_xlim(-14, 5)
    ax.set_xlabel("Change from 31 December 2022 to 31 December 2025 (per cent)")
    save_figure(fig, HERE, "fig3.png")


def season_figure(S):
    fig, ax = plt.subplots(figsize=(6.2, 2.2))
    ax.bar(range(12), [100 * s for s in S["season"]], color=ACCENT)
    ax.set_xticks(range(12), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], fontsize=8)
    ax.set_ylabel("Per cent of all contracts", fontsize=8)
    save_figure(fig, HERE, "fig4.png")


def main():
    rng = np.random.default_rng(SEED)
    counts = calibrate(rng)
    rows = register(counts, rng)
    rng2 = np.random.default_rng(SEED + 7)
    for r in rows:      # contracts that ended in the first year; the first year of contracts signed in 2025 is not over yet
        r["ended_first_year"] = "" if r["year"] == 2025 else bool(rng2.random() < (0.09 if r["group"] == "office" else 0.12))
    T, S = tables(rows)
    save_tables(HERE, T)
    figures(rows, S)
    season_figure(S)
    with open(HERE / "register.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        keys = ["contract", "month", "trade", "group", "firm", "district", "firm_size", "pay", "ended_first_year"]
        w.writerow(keys)
        for r in rows:
            w.writerow([r[k] for k in keys])
    return S


if __name__ == "__main__":
    S = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
    print({k: v for k, v in S.items() if k not in ("off", "han", "tenure")})
