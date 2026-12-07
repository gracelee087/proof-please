"""Made-up data of the X-ray doctor jobs study (s-r15). Every hospital, ad and number is invented for the game Proof, Please!

Ten years (2015 to 2024) of job ads, staff numbers, pictures and pay for X-ray doctors in the 38 hospitals of the Harbor Lands.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
YEARS = list(range(2015, 2025))
N_HOSP = 38
POSTS = dict(zip(YEARS, [212, 218, 224, 229, 236, 251, 258, 249, 262, 271]))
DOCTORS = dict(zip(YEARS, [1180, 1188, 1197, 1205, 1214, 1226, 1238, 1249, 1262, 1276]))
PICTURES = dict(zip(YEARS, [6.20, 6.41, 6.66, 6.93, 7.21, 6.98, 7.62, 8.10, 8.58, 9.05]))   # millions
PAY = dict(zip(YEARS, [9450, 9520, 9610, 9700, 9790, 9950, 10180, 10430, 10800, 11250]))     # crowns a month, prices of 2024
AI_COUNT = dict(zip(YEARS, [0, 0, 0, 0, 2, 4, 7, 12, 18, 23]))
OLD70 = dict(zip(YEARS, [31.0, 31.6, 32.3, 33.1, 33.8, 34.6, 35.4, 36.3, 37.2, 38.2]))      # per cent of pictures
TASKS = dict(zip(YEARS, [34, 36, 38, 41, 43, 45, 48, 51, 55, 58]))                           # per cent of ads naming other tasks
WEEKS = dict(zip(YEARS, [9.8, 10.1, 10.6, 11.0, 11.4, 12.3, 13.4, 13.9, 14.8, 15.6]))
WORKDAYS = 220
REPOSTED = dict(zip(YEARS, [14, 15, 16, 18, 19, 22, 25, 26, 28, 31]))       # per cent of posts advertised more than once
UNFILLED = dict(zip(YEARS, [6, 6, 7, 8, 8, 10, 12, 12, 14, 15]))           # per cent of posts not filled six months after the first ad
AGE60 = dict(zip(YEARS, [18, 19, 19, 20, 21, 21, 22, 23, 23, 24]))         # per cent of X-ray doctors aged 60 or more
ROLES = {"As a second reader next to the doctor": 23, "To sort pictures, so that some are read first": 6,
         "As a first reader, with a doctor checking afterwards": 0, "To read some pictures without a doctor": 0}
PICKINDS = {"Chest pictures": 21, "Bone pictures": 9, "Breast pictures": 7, "Scans of the head": 8, "Other scans": 5, "Other": 2}
NEED = {"Fewer": 1, "The same": 12, "More": 4, "Do not know": 6}
TASKLIST = {"Procedures guided by pictures": (41, 102), "Meetings with other doctors about patients": (30, 88), "Teaching": (26, 61),
            "Research": (12, 23), "Leading the department's quality checks": (5, 19), "Checking the output of AI programs": (0, 14)}  # posts of 2015, 2024
KINDS = {"Senior X-ray doctor, full time": 0.52, "Senior X-ray doctor, part time": 0.14, "X-ray doctor in training": 0.26, "Stand-in for up to a year": 0.08}


def alloc(rng, total, w):
    w = np.asarray(w, dtype=float)
    return rng.multinomial(total, w / w.sum())


def make():
    rng = np.random.default_rng(2025 + 15)
    size = rng.lognormal(0, 0.6, N_HOSP)
    growth = rng.normal(0, 0.015, N_HOSP)
    h = []
    for i in range(N_HOSP):
        h.append({"id": f"H{i + 1:02d}", "size": size[i], "g": growth[i], "prod": float(np.exp(rng.normal(0, 0.1)))})
    # doctors: whole numbers per hospital that add up to the year's total
    for y in YEARS:
        w = [x["size"] * np.exp(x["g"] * (y - 2015)) for x in h]
        base = np.floor(DOCTORS[y] * np.array(w) / sum(w)).astype(int)
        rest = DOCTORS[y] - base.sum()
        frac = DOCTORS[y] * np.array(w) / sum(w) - base
        base[np.argsort(-frac)[:rest]] += 1
        for x, d in zip(h, base):
            x.setdefault("doctors", {})[y] = int(d)
    # AI start: larger hospitals earlier
    order = sorted(range(N_HOSP), key=lambda i: -(h[i]["size"] * np.exp(rng.normal(0, 0.5))))
    starts = []
    for y in YEARS:
        starts += [y] * (AI_COUNT[y] - (AI_COUNT[y - 1] if y > 2015 else 0))
    for i, x in enumerate(order):
        h[x]["ai_start"] = starts[i] if i < len(starts) else None
    # the hospital of the authors began in 2024 and is one of the smaller hospitals that started that year; it is not named in the tables
    for y in YEARS:
        pics = alloc(rng, int(round(PICTURES[y] * 1e6)), [x["doctors"][y] * x["prod"] * np.exp(rng.normal(0, 0.03)) for x in h])
        posts = alloc(rng, POSTS[y], [x["doctors"][y] * np.exp(rng.normal(0, 0.25)) for x in h])
        for x, pc, ps in zip(h, pics, posts):
            x.setdefault("pictures", {})[y] = int(pc)
            x.setdefault("posts", {})[y] = int(ps)
            x.setdefault("pay", {})[y] = PAY[y] * float(np.exp(rng.normal(0, 0.03)))
            x.setdefault("weeks", {})[y] = WEEKS[y] * float(np.exp(rng.normal(0, 0.2)))
            x.setdefault("further", {})[y] = 4.0 + 0.03 * (y - 2015) + float(rng.normal(0, 0.25)) + \
                (1.1 if x["ai_start"] and y >= x["ai_start"] else 0.0)
    return h


def ai_on(x, y):
    return x["ai_start"] is not None and y >= x["ai_start"]


def per_doctors(x, y):
    return 100 * x["posts"][y] / x["doctors"][y]


def fe_estimate(h, idx=None, years=YEARS, outcome=per_doctors):
    """Change in the outcome (posts per 100 doctors) when a hospital uses AI, with a constant for each hospital and each year."""
    idx = list(range(len(h))) if idx is None else idx
    rows, ys = [], []
    for k, i in enumerate(idx):
        x = h[i]
        for j, y in enumerate(years):
            r = np.zeros(1 + len(idx) + len(years) - 1)
            r[0] = ai_on(x, y)
            r[1 + k] = 1
            if j:
                r[len(idx) + j] = 1
            rows.append(r)
            ys.append(outcome(x, y))
    beta = np.linalg.lstsq(np.array(rows), np.array(ys), rcond=None)[0]
    return beta[0]


def tables(h):
    t, s = {}, {}
    rows = []
    for y in YEARS:
        ppd = PICTURES[y] * 1e6 / (DOCTORS[y] * WORKDAYS)
        rows.append([str(y), f"{sum(x['posts'][y] for x in h)}", f"{sum(x['doctors'][y] for x in h):,}", f"{PICTURES[y]:.2f}", f"{ppd:.1f}",
                     f"{PAY[y]:,}", f"{AI_COUNT[y]}", f"{WEEKS[y]:.1f}"])
    t["years"] = table("Open posts, doctors, pictures, pay and AI in the 38 hospitals, 2015 to 2024.",
                       ["Year", "Open posts advertised", "X-ray doctors", "Pictures (millions)", "Pictures per doctor per working day", "Pay offered (crowns a month)",
                        "Hospitals using AI", "Weeks to fill a post"], rows,
                       "Pay: median monthly pay offered in ads for full-time senior posts, in prices of 2024. Weeks to fill: median time from the first ad to the start of the new doctor, for the posts filled in the year.",
                       widths=[8, 13, 12, 12, 15, 15, 12, 13])
    p15, p24 = PICTURES[2015], PICTURES[2024]
    d15, d24 = DOCTORS[2015], DOCTORS[2024]
    ppd15, ppd24 = p15 * 1e6 / (d15 * WORKDAYS), p24 * 1e6 / (d24 * WORKDAYS)
    rows = [["Open posts advertised per year", f"{POSTS[2015]}", f"{POSTS[2024]}", f"{100 * (POSTS[2024] / POSTS[2015] - 1):+.0f}%"],
            ["X-ray doctors employed", f"{d15:,}", f"{d24:,}", f"{100 * (d24 / d15 - 1):+.0f}%"],
            ["Pictures per year (millions)", f"{p15:.2f}", f"{p24:.2f}", f"{100 * (p24 / p15 - 1):+.0f}%"],
            ["Pictures per doctor per working day", f"{ppd15:.1f}", f"{ppd24:.1f}", f"{100 * (ppd24 / ppd15 - 1):+.0f}%"],
            ["Pay offered, crowns a month in prices of 2024", f"{PAY[2015]:,}", f"{PAY[2024]:,}", f"{100 * (PAY[2024] / PAY[2015] - 1):+.0f}%"],
            ["Weeks to fill a post", f"{WEEKS[2015]:.1f}", f"{WEEKS[2024]:.1f}", f"{100 * (WEEKS[2024] / WEEKS[2015] - 1):+.0f}%"],
            ["Hospitals using AI to read pictures", f"{AI_COUNT[2015]} of 38", f"{AI_COUNT[2024]} of 38", ""]]
    t["change"] = table("Change from 2015 to 2024.", ["", "2015", "2024", "Change"], rows, "", widths=[52, 16, 16, 16])
    s["change"] = {"posts": round(100 * (POSTS[2024] / POSTS[2015] - 1)), "doctors": round(100 * (d24 / d15 - 1)), "pics": round(100 * (p24 / p15 - 1)),
                   "ppd": (round(ppd15, 1), round(ppd24, 1), round(100 * (ppd24 / ppd15 - 1))), "pay": round(100 * (PAY[2024] / PAY[2015] - 1)),
                   "weeks": round(100 * (WEEKS[2024] / WEEKS[2015] - 1))}

    # hospitals with and without AI
    def rate(sel_years, test):
        p = sum(x["posts"][y] for x in h for y in sel_years if test(x, y))
        d = sum(x["doctors"][y] for x in h for y in sel_years if test(x, y))
        return 100 * p / d, p, d
    rows = []
    for label, test in (("Hospital-years with AI in use", lambda x, y: ai_on(x, y)), ("Hospital-years without AI", lambda x, y: not ai_on(x, y))):
        r, p, d = rate(range(2019, 2025), test)
        n = sum(test(x, y) for x in h for y in range(2019, 2025))
        rows.append([label, f"{n}", f"{p}", f"{r:.1f}"])
    t["withai"] = table("Open posts per 100 doctors in hospitals with and without AI, 2019 to 2024.", ["", "Hospital-years", "Open posts", "Posts per 100 doctors"], rows,
                        "A hospital-year is one hospital in one year. A hospital counts as using AI from the year in which it began.", widths=[46, 18, 16, 20])
    s["withai"] = rows

    rows = []
    for k in range(-4, 4):
        sel = [(x, x["ai_start"] + k) for x in h if x["ai_start"] and 2015 <= x["ai_start"] + k <= 2024]
        if not sel:
            continue
        p = sum(x["posts"][y] for x, y in sel)
        d = sum(x["doctors"][y] for x, y in sel)
        ys = sorted({y for _, y in sel})
        pn = sum(x["posts"][y] for x in h if not x["ai_start"] for y in ys)
        dn = sum(x["doctors"][y] for x in h if not x["ai_start"] for y in ys)
        label = "Year of start" if k == 0 else (f"{-k} years before" if k < -1 else ("1 year before" if k == -1 else (f"{k} year after" if k == 1 else f"{k} years after")))
        rows.append([label, f"{len(sel)}", f"{100 * p / d:.1f}", f"{100 * pn / dn:.1f}"])
    t["event"] = table("Open posts per 100 doctors in the 23 hospitals that began to use AI, in the years around the start, and in the 15 hospitals without AI in the same calendar years.",
                       ["Year compared with the start of AI", "Hospitals", "Hospitals with AI", "Hospitals without AI"], rows,
                       "Hospitals without AI: posts per 100 doctors in the calendar years that the hospitals with AI cover in each row.", widths=[34, 16, 25, 25])
    s["event"] = rows

    est = fe_estimate(h)
    brng = np.random.default_rng(15)
    boots = [fe_estimate(h, list(brng.integers(0, N_HOSP, N_HOSP))) for _ in range(300)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    s["fe"] = (round(est, 1), round(lo, 1), round(hi, 1))

    # other ways of estimating; a separate random draw so that the main interval stays as it is
    rrng = np.random.default_rng(16)
    big3 = sorted(range(N_HOSP), key=lambda i: -h[i]["doctors"][2024])[:3]
    rest = [i for i in range(N_HOSP) if i not in big3]
    per_pics = lambda x, y: 1e5 * x["posts"][y] / x["pictures"][y]  # noqa: E731
    variants = [("Main estimate: all 38 hospitals, 2015 to 2024", list(range(N_HOSP)), YEARS, per_doctors, "posts per 100 doctors"),
                ("Without the harbor flu years 2020 and 2021", list(range(N_HOSP)), [y for y in YEARS if y not in (2020, 2021)], per_doctors, "posts per 100 doctors"),
                ("Only the years 2019 to 2024", list(range(N_HOSP)), YEARS[4:], per_doctors, "posts per 100 doctors"),
                ("Without the three largest hospitals", rest, YEARS, per_doctors, "posts per 100 doctors"),
                ("Open posts per 100,000 pictures instead of per 100 doctors", list(range(N_HOSP)), YEARS, per_pics, "posts per 100,000 pictures")]
    rows, s["robust"] = [], []
    for label, idx, years, outcome, unit in variants:
        e = fe_estimate(h, idx, years, outcome)
        if label.startswith("Main"):
            lo2, hi2 = lo, hi
        else:
            bs = [fe_estimate(h, [idx[j] for j in rrng.integers(0, len(idx), len(idx))], years, outcome) for _ in range(300)]
            lo2, hi2 = np.percentile(bs, [2.5, 97.5])
        level = np.mean([outcome(h[i], y) for i in idx for y in years])
        rows.append([label, unit, f"{level:.1f}", f"{e:.1f}".replace("-", "–"), f"{lo2:.1f} to {hi2:.1f}".replace("-", "–")])
        s["robust"].append((label, round(level, 1), round(e, 1), round(lo2, 1), round(hi2, 1)))
    t["robust"] = table("The change in open posts when a hospital began to use AI, estimated in other ways.",
                        ["Estimate", "Measure", "Mean level", "Change with AI", "95% interval"], rows,
                        "Each estimate allows each hospital its own level and each year its own level. Intervals from drawing the hospitals again 300 times.",
                        widths=[38, 20, 12, 14, 16])

    rows = []
    for label, test in (("Hospitals that began to use AI by 2024", lambda x: x["ai_start"] is not None), ("Hospitals without AI in 2024", lambda x: x["ai_start"] is None)):
        hs = [x for x in h if test(x)]
        d15 = sum(x["doctors"][2015] for x in hs)
        d24 = sum(x["doctors"][2024] for x in hs)
        p15 = sum(x["pictures"][2015] for x in hs)
        p24 = sum(x["pictures"][2024] for x in hs)
        pay = np.mean([x["pay"][2024] / x["pay"][2015] - 1 for x in hs])
        po15 = sum(x["posts"][2015] for x in hs)
        po24 = sum(x["posts"][2024] for x in hs)
        rows.append([label, f"{len(hs)}", f"{100 * (po24 / po15 - 1):+.0f}%", f"{100 * (d24 / d15 - 1):+.0f}%", f"{100 * (p24 / p15 - 1):+.0f}%", f"{100 * pay:+.0f}%"])
    t["groups"] = table("Change from 2015 to 2024 in hospitals with and without AI.", ["Hospitals", "Number", "Open posts", "Doctors", "Pictures", "Pay offered"],
                        rows, "Pay offered: mean over hospitals of the change in the median pay offered, in prices of 2024.", widths=[36, 11, 13, 13, 13, 14])
    s["groups"] = rows

    rows = []
    for y in YEARS:
        ai = [x["further"][y] for x in h if ai_on(x, y)]
        no = [x["further"][y] for x in h if not ai_on(x, y)]
        rows.append([str(y), f"{OLD70[y]:.1f}%", f"{TASKS[y]}%", f"{np.mean(no):.1f}", f"{np.mean(ai):.1f}" if ai else ""])
    t["reasons"] = table("Three reasons why demand for X-ray doctors grew.", ["Year", "Pictures of patients aged 70 or more", "Ads that name tasks besides reading pictures",
                                                                              "Further scans per 100 chest pictures, hospitals without AI", "Further scans per 100 chest pictures, hospitals with AI"],
                         rows, "Further scans: scans ordered after a chest picture because of a finding on it.", widths=[10, 20, 22, 24, 24])
    any15, any24 = round(TASKS[2015] * POSTS[2015] / 100), round(TASKS[2024] * POSTS[2024] / 100)
    rows = [["Any task besides reading pictures", f"{any15} ({100 * any15 / POSTS[2015]:.0f}%)", f"{any24} ({100 * any24 / POSTS[2024]:.0f}%)"]]
    for k, (a, b) in TASKLIST.items():
        assert a <= any15 and b <= any24
        rows.append([f"  {k}", f"{a}", f"{b}"])
    t["tasks"] = table("Tasks besides reading pictures named in the ads, 2015 and 2024.", ["Task named in the ad", f"Posts of 2015 (of {POSTS[2015]})",
                                                                                      f"Posts of 2024 (of {POSTS[2024]})"], rows,
                       "One ad could name several tasks.", widths=[56, 22, 22])
    s["tasks_any"] = (any15, any24)
    both = [x for x in h if x["ai_start"] and x["ai_start"] < 2024]
    pre = [x["further"][x["ai_start"] - 1] for x in both]
    post = [x["further"][x["ai_start"] + 1] for x in both]
    s["further"] = (round(np.mean(pre), 1), round(np.mean(post), 1), len(pre), len(post))

    rows = []
    rng = np.random.default_rng(1515)
    s["kinds"] = {}
    for y in (2015, 2019, 2024):
        c = rng.multinomial(POSTS[y], list(KINDS.values()))
        rows.append([str(y), *[f"{k}" for k in c], f"{POSTS[y]}"])
        s["kinds"][y] = c.tolist()
    t["kinds"] = table("Open posts by kind, in three years.", ["Year", *KINDS, "All"], rows, "", widths=[10, 20, 20, 18, 18, 14])

    rows = [[str(y), f"{WEEKS[y]:.1f}", f"{REPOSTED[y]}%", f"{UNFILLED[y]}%", f"{AGE60[y]}%"] for y in YEARS]
    t["shortage"] = table("Signs of a shortage of X-ray doctors, 2015 to 2024.", ["Year", "Weeks to fill a post", "Posts advertised more than once",
                                                                                  "Posts not filled after six months", "X-ray doctors aged 60 or more"],
                          rows, "Posts not filled after six months: for 2024, only posts first advertised from January to June, which could be followed for six months.",
                          widths=[12, 20, 23, 23, 22])
    rows = []
    for y in (2022, 2023, 2024):
        a = [x["weeks"][y] for x in h if ai_on(x, y)]
        b = [x["weeks"][y] for x in h if not ai_on(x, y)]
        rows.append([str(y), f"{len(a)}", f"{np.median(a):.1f}", f"{len(b)}", f"{np.median(b):.1f}"])
    t["weeks"] = table("Median weeks to fill a post in hospitals with and without AI.", ["Year", "Hospitals with AI", "Weeks", "Hospitals without AI", "Weeks"],
                       rows, "Median over hospitals of each hospital's median time to fill the posts filled in the year.", widths=[16, 22, 16, 26, 20])
    rows = []
    for y in YEARS:
        r = [str(y)]
        for test in (lambda x: x["ai_start"] is not None, lambda x: x["ai_start"] is None):
            hs = [x for x in h if test(x)]
            r.append(f"{100 * sum(x['posts'][y] for x in hs) / sum(x['doctors'][y] for x in hs):.1f}")
        r.append(f"{sum(ai_on(x, y) for x in h)}")
        rows.append(r)
    t["calendar"] = table("Open posts per 100 doctors in each year, in the 23 hospitals that used AI by 2024 and the 15 without AI.",
                          ["Year", "The 23 hospitals that used AI by 2024", "The 15 hospitals without AI", "Of the 23, using AI in the year"], rows, "",
                          widths=[14, 30, 28, 28])
    s["weeks_groups"] = rows
    rows = [[k, f"{v}"] for k, v in ROLES.items()]
    t["roles"] = table("Roles in which the 23 hospitals with AI use the programs (Q4).", ["Role", "Hospitals"], rows, "More than one answer was possible.",
                       widths=[80, 20])
    rows = [[k, f"{v}"] for k, v in PICKINDS.items()]
    t["pickinds"] = table("Kinds of pictures that the 23 hospitals with AI read with the programs (Q3).", ["Kind of picture", "Hospitals"], rows,
                          "More than one answer was possible.", widths=[80, 20])
    rows = [[k, f"{v}"] for k, v in NEED.items()]
    assert sum(NEED.values()) == AI_COUNT[2024]
    t["need"] = table("Has the use of the program changed the number of X-ray doctors the department needs? Answers of the 23 heads of departments with AI (Q5).",
                      ["Answer", "Hospitals"], rows, "", widths=[80, 20])
    rows = []
    for x in sorted(h, key=lambda x: -x["doctors"][2024]):
        rows.append([x["id"], f"{x['doctors'][2015]}", f"{x['doctors'][2024]}", f"{sum(x['posts'][y] for y in YEARS[:5])}",
                     f"{sum(x['posts'][y] for y in YEARS[5:])}", str(x["ai_start"] or "–")])
    t["hospitals"] = table("The 38 hospitals.", ["Hospital", "Doctors 2015", "Doctors 2024", "Open posts 2015 to 2019", "Open posts 2020 to 2024", "AI in use since"],
                           rows, "Hospitals are sorted by their doctors in 2024 and numbered by lot.", small=True, widths=[14, 15, 15, 19, 19, 18])
    s["sizes"] = (min(x["doctors"][2024] for x in h), max(x["doctors"][2024] for x in h))
    s["ai_doctors"] = (sum(x["doctors"][2024] for x in h if x["ai_start"]), DOCTORS[2024])
    return t, s


def figures(h, s):
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    for key, series, label, color in (("posts", POSTS, "Open posts", ACCENT), ("pics", PICTURES, "Pictures", SHADES[0]),
                                      ("doctors", DOCTORS, "X-ray doctors", SHADES[2]), ("pay", PAY, "Pay offered (after prices)", DARK)):
        ax.plot(YEARS, [100 * series[y] / series[2015] for y in YEARS], marker="o", ms=3, color=color, label=label)
    ax.set_xticks(YEARS)
    ax.set_ylabel("Index (2015 = 100)")
    ax.legend(fontsize=7, frameon=False, ncol=2, loc="upper left")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.2))
    ax.bar(YEARS, [AI_COUNT[y] for y in YEARS], color=ACCENT, width=0.6)
    for y in YEARS:
        if AI_COUNT[y]:
            ax.text(y, AI_COUNT[y] + 0.5, str(AI_COUNT[y]), ha="center", fontsize=7.5)
    ax.set_xticks(YEARS)
    ax.set_ylabel("Hospitals using AI\n(of 38)")
    ax.set_ylim(0, 30)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    labels = [r[0].replace(" years", " y").replace(" year", " y") for r in s["event"]]
    x = np.arange(len(labels))
    ax.plot(x, [float(r[2]) for r in s["event"]], marker="o", color=ACCENT, label="Hospitals with AI")
    ax.plot(x, [float(r[3]) for r in s["event"]], marker="s", color=SHADES[2], ls="--", label="Hospitals without AI, same years")
    ax.axvline(list(r[0] for r in s["event"]).index("Year of start"), color="#999999", lw=0.8, ls=":")
    ax.set_xticks(x, labels, fontsize=7)
    ax.set_ylabel("Open posts per\n100 doctors")
    ax.set_ylim(0, 30)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    ax.plot(YEARS, [OLD70[y] for y in YEARS], marker="o", ms=3, color=ACCENT, label="Pictures of patients aged 70 or more")
    ax.plot(YEARS, [TASKS[y] for y in YEARS], marker="s", ms=3, color=SHADES[0], label="Ads that name tasks besides reading pictures")
    ax.set_xticks(YEARS)
    ax.set_ylabel("Per cent")
    ax.set_ylim(0, 70)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig4.png")


def figure_calendar(h):
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    for test, label, color, ls in ((lambda x: x["ai_start"] is not None, "The 23 hospitals that used AI by 2024", ACCENT, "-"),
                                   (lambda x: x["ai_start"] is None, "The 15 hospitals without AI", SHADES[2], "--")):
        hs = [x for x in h if test(x)]
        ax.plot(YEARS, [100 * sum(x["posts"][y] for x in hs) / sum(x["doctors"][y] for x in hs) for y in YEARS], marker="o", ms=3, color=color, ls=ls, label=label)
    ax.set_xticks(YEARS)
    ax.set_ylabel("Open posts per 100 doctors")
    ax.set_ylim(0, 30)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig5.png")


def main():
    h = make()
    t, s = tables(h)
    save_tables(HERE, t)
    figures(h, s)
    figure_calendar(h)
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
