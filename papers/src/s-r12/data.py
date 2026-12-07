"""Made-up data of the job ads study (s-r12). Every ad, title and number is invented for the game Proof, Please!

The data are kept at the level of job titles: for each of the 18,400 cleaned titles, the number of ads in each year from 2019 to 2025.
A year runs from 1 October to 30 September and is named after the year in which it ends.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
YEARS = list(range(2019, 2026))
TOTAL = dict(zip(YEARS, [148000, 121000, 139000, 171000, 182000, 176000, 163000]))
NEW_T = dict(zip(YEARS, [0, 1100, 2600, 5300, 8400, 11900, 14700]))
MINOR_T = dict(zip(YEARS, [0, 700, 1000, 1200, 1400, 1700, 1900]))
GONE_T = dict(zip(YEARS, [5920, 4100, 3300, 2600, 1700, 700, 0]))
N_CONT, N_GONE, N_MINOR = 12980, 1640, 2630
DISTRICTS = ["Neon School", "Arcade Harbor", "Flood Street", "Lantern Hill", "Old Mill", "Tin Roof"]
GROUPS = {"ai": "Names AI, robots or data", "energy": "Energy and building", "online": "Online trade and delivery",
          "care": "Care and health", "other": "Other new titles"}
N_GROUP = {"ai": 391, "energy": 207, "online": 184, "care": 149, "other": 219}
SIZE_MULT = {"ai": 0.85, "energy": 1.1, "online": 1.25, "care": 0.9, "other": 0.95}
FIRST_P = {"ai": [.03, .03, .05, .22, .30, .37], "energy": [.10, .12, .18, .22, .20, .18], "online": [.22, .22, .16, .14, .13, .13],
           "care": [.16, .16, .16, .16, .18, .18], "other": [.14, .14, .16, .18, .18, .20]}
FAMILIES = {"O": "Office and administration", "S": "Sales and service", "P": "Teaching, care and health",
            "T": "Technical, science and media", "H": "Hands-on work"}
FAM_P = {"ai": {"O": .45, "T": .40, "H": .15}, "energy": {"H": .75, "T": .20, "S": .05}, "online": {"H": .55, "S": .30, "O": .15},
         "care": {"P": .85, "O": .15}, "other": {"S": .40, "H": .35, "P": .10, "O": .15},
         "cont": {"O": .30, "S": .16, "P": .17, "T": .09, "H": .28}, "gone": {"O": .48, "S": .28, "P": .04, "T": .10, "H": .10},
         "minor": {"O": .25, "S": .20, "P": .15, "T": .15, "H": .25}}
PAY_MULT = {"ai": 1.15, "energy": 1.08, "online": 0.90, "care": 0.95, "other": 0.92, "cont": 1.0, "gone": 0.93, "minor": 1.0}
NAMES = {
    "ai": ["AI output checker", "robot fleet minder", "data steward", "AI tool trainer", "chat assistant editor", "AI helpdesk agent",
           "data quality checker", "automation coordinator", "AI text reviewer", "robot cell operator", "AI safety officer", "data labeller",
           "chat assistant instructor", "AI project lead", "data care officer", "robot maintenance technician", "AI tool tester",
           "AI rules officer", "warehouse robot supervisor", "AI translation checker", "data protection assistant", "AI content editor",
           "chat assistant support worker", "AI adoption coach", "robot mower technician", "data catalogue keeper", "AI image checker",
           "AI case reviewer", "automation analyst", "AI tool administrator", "chat log reviewer", "robot kitchen operator",
           "data pipeline clerk", "AI accounts checker", "AI knowledge base editor", "data access officer", "AI reply writer",
           "robot cleaner supervisor", "AI training data writer", "AI customer reply checker", "AI tutor assistant", "data map keeper",
           "AI meeting note checker", "robot parcel sorter operator", "AI quality lead"],
    "energy": ["heat pump fitter", "home battery planner", "solar roof fitter", "insulation adviser", "charging point installer",
               "heat network technician", "energy saving adviser", "heat pump service technician", "solar panel cleaner",
               "home battery installer", "charging point inspector", "heat pump sales adviser", "roof insulation fitter",
               "rain water system fitter", "energy check inspector", "district heat planner", "window seal fitter", "solar roof sales adviser",
               "heat pump apprentice", "battery recycling worker", "bus charging attendant", "home energy coach", "cold store energy planner",
               "wind turbine climber", "solar farm groundskeeper", "energy meter fitter", "heat network planner", "green roof gardener",
               "boiler swap planner", "draught proofing fitter"],
    "online": ["online shop packer", "parcel locker attendant", "delivery route planner", "returns clerk", "click and collect assistant",
               "online marketplace seller", "online shop photographer", "parcel hub picker", "same-day courier", "online order clerk",
               "returns sorter", "food box packer", "online shop customer adviser", "cargo bike rider", "parcel locker technician",
               "online shop content writer", "delivery app support agent", "grocery picker", "second-hand online seller", "dark store manager",
               "online shop stock planner", "meal kit packer", "online auction clerk", "parcel point clerk", "delivery van loader",
               "online shop returns planner", "shop live video host", "online booking clerk", "pick-up point assistant", "cargo bike mechanic"],
    "care": ["home care coordinator", "telecare operator", "dementia care assistant", "care home activity leader", "night care visitor",
             "home care planner", "harbor flu after-care nurse", "young carers adviser", "mental health first-aid trainer", "telecare installer",
             "care navigator", "hospital discharge coordinator", "home visit nurse assistant", "care home well-being worker", "phone check-in caller",
             "memory café host", "care meal planner", "falls prevention coach", "care equipment fitter", "remote care nurse",
             "care staff scheduler", "link worker for social help", "home adaptation adviser", "care home digital helper", "dementia day centre host"],
    "other": ["repair café host", "customer happiness agent", "second-hand clothes sorter", "people partner", "escape room game master",
              "plant-based cook", "coffee roaster", "talent finder", "event safety steward", "noise officer", "vintage furniture restorer",
              "tool library keeper", "zero-waste shop assistant", "dog day-care worker", "street food trader", "board game café host",
              "city beekeeper", "guest host", "tiny house builder", "pop-up shop manager", "sourdough baker", "climbing wall instructor",
              "festival site manager", "bike park attendant", "laundry café assistant", "allotment officer", "flea market organiser",
              "craft brewery assistant", "outdoor gym instructor", "store team member"],
}
RENAMED = {"returns clerk", "online order clerk", "same-day courier", "grocery picker", "delivery van loader", "online booking clerk",
           "customer happiness agent", "people partner", "talent finder", "guest host", "store team member", "data protection assistant",
           "home care planner", "care staff scheduler", "parcel point clerk", "solar panel cleaner", "AI helpdesk agent", "online auction clerk"}
NEWWORK = {"AI output checker", "robot fleet minder", "AI tool trainer", "chat assistant editor", "AI text reviewer", "heat pump fitter",
           "home battery planner", "charging point installer", "parcel locker attendant", "telecare operator", "repair café host",
           "AI translation checker", "robot cell operator", "home battery installer", "heat pump service technician"}
OLD_TITLE = {"solar roof fitter": "roofer", "insulation adviser": "building adviser", "dementia care assistant": "care assistant",
             "customer happiness agent": "customer service clerk", "parcel locker technician": "maintenance technician",
             "people partner": "personnel officer", "escape room game master": "games host", "plant-based cook": "cook",
             "energy saving adviser": "energy adviser", "delivery app support agent": "customer service clerk",
             "solar panel cleaner": "window cleaner", "AI helpdesk agent": "helpdesk agent", "night care visitor": "home help",
             "grocery picker": "warehouse picker", "home care planner": "care rota planner", "returns clerk": "shop clerk",
             "online order clerk": "order clerk", "same-day courier": "courier", "talent finder": "recruiter", "guest host": "waiter",
             "store team member": "shop assistant", "delivery van loader": "loader", "online booking clerk": "booking clerk",
             "data protection assistant": "records clerk", "care staff scheduler": "rota planner", "parcel point clerk": "post office clerk",
             "online auction clerk": "auction clerk"}
GONE_NAMES = ["fax clerk", "video shop assistant", "phone book editor", "photo lab developer", "typing pool secretary", "switchboard operator",
              "film projector operator", "map seller", "music shop assistant", "dictation typist", "paper invoice clerk", "lottery ticket seller",
              "coin counting clerk", "photo booth attendant", "newspaper deliverer"]
CLEAN = {"ads": [("Ads collected from the city job board", 1187300), ("Same ad posted twice or on several days", -71900),
                 ("Ads without a title, or for work outside the city", -15400)],
         "titles": [("Different spellings of titles in the ads", 63700),
                    ("After removing words about hours, seniority and place, and lower-casing", 31900),
                    ("After merging spelling mistakes and word order", 22600),
                    ("After merging titles listed as the same by two of us", 18400)]}


def alloc(rng, total, w, lo, hi=None):
    """Whole numbers that sum to total, at least lo (array) and at most hi."""
    c = np.array(lo, dtype=int).copy()
    rem = total - c.sum()
    assert rem >= 0, (total, c.sum())
    c += rng.multinomial(rem, w / w.sum())
    if hi is not None:
        while (c > hi).any():
            excess = int((c - hi).clip(0).sum())
            c = np.minimum(c, hi)
            room = np.where(c < hi, w, 0.0)
            c += rng.multinomial(excess, room / room.sum())
    return c


def make():
    rng = np.random.default_rng(2025 + 12)
    titles = []
    # titles that had ads in 2019 and still have ads in 2025
    w = rng.lognormal(0, 1.4, N_CONT)
    trend = rng.normal(0, 0.05, N_CONT)
    for i in range(N_CONT):
        titles.append({"kind": "cont", "w": w[i], "trend": trend[i], "first": 2019, "last": 2025})
    # titles that had ads in 2019 and none in 2025
    w = rng.lognormal(-0.3, 1.0, N_GONE)
    last = rng.choice([2019, 2020, 2021, 2022, 2023, 2024], N_GONE, p=[.30, .18, .16, .14, .12, .10])
    for i in range(N_GONE):
        titles.append({"kind": "gone", "w": w[i], "trend": -0.1, "first": 2019, "last": int(last[i])})
    # new titles: no ad in 2019, at least five ads in 2025
    for g, n in N_GROUP.items():
        w = rng.lognormal(0, 1.0, n) * SIZE_MULT[g]
        first = rng.choice(YEARS[1:], n, p=FIRST_P[g])
        for i in range(n):
            titles.append({"kind": "new", "group": g, "w": w[i], "trend": 0.0, "first": int(first[i]), "last": 2025})
    # minor titles: no ad in 2019, fewer than five ads in 2025
    w = rng.lognormal(-0.5, 0.6, N_MINOR)
    first = rng.choice(YEARS[1:], N_MINOR, p=[.20, .18, .16, .16, .15, .15])
    for i in range(N_MINOR):
        # one in four of the minor titles that began in the harbor flu years grew fast and faded again
        titles.append({"kind": "minor", "w": w[i], "trend": 0.0, "first": int(first[i]), "last": 2025,
                       "faded": int(first[i]) <= 2021 and i % 4 == 0})
    assert len(titles) == 18400
    for t in titles:
        t["ads"] = {y: 0 for y in YEARS}

    for y in YEARS:
        for kind, tot in (("gone", GONE_T[y]), ("new", NEW_T[y]), ("minor", MINOR_T[y])):
            act = [t for t in titles if t["kind"] == kind and t["first"] <= y <= t["last"]]
            if not tot:
                continue
            w = np.array([t["w"] * (y - t["first"] + 1) ** 0.6 * np.exp(rng.normal(0, 0.15))
                          * (12 * 0.3 ** (y - t["first"]) if t.get("faded") else 1.0) for t in act])
            lo = [5 if (kind == "new" and y == 2025) else (1 if (t["first"] == y or (kind == "gone" and y == 2019)) else 0) for t in act]
            hi = np.array([4 if (kind == "minor" and y == 2025) else 10 ** 9 for t in act])
            c = alloc(rng, tot, w, lo, hi)
            for t, k in zip(act, c):
                t["ads"][y] = int(k)
        cont = [t for t in titles if t["kind"] == "cont"]
        w = np.array([t["w"] * np.exp(t["trend"] * (y - 2019) + rng.normal(0, 0.15)) for t in cont])
        lo = [1 for _ in cont]
        c = alloc(rng, TOTAL[y] - GONE_T[y] - NEW_T[y] - MINOR_T[y], w, lo)
        for t, k in zip(cont, c):
            t["ads"][y] = int(k)

    # the hand check: 500 new titles drawn by lot
    new = [t for t in titles if t["kind"] == "new"]
    check = [new[i] for i in sorted(rng.choice(len(new), 500, replace=False))]
    for t in check:
        t["checked"] = True
    shown = {id(t) for t in sorted(new, key=lambda t: -t["ads"][2025])[:20]} | {id(t) for t in sorted(check, key=lambda t: -t["ads"][2025])[:40]}
    # names: the titles that the paper shows get names first, then the largest titles of each group
    for g in N_GROUP:
        mine = sorted([t for t in titles if t.get("group") == g], key=lambda t: (id(t) not in shown, -t["ads"][2025]))
        if g == "ai":
            # names about chat assistants and AI tools only for titles whose first ad came in 2023 or later
            early = [n for n in NAMES[g] if n.startswith(("robot", "data", "automation", "warehouse robot"))]
            late = [n for n in NAMES[g] if n not in early]
            for i, t in enumerate(mine):
                pool = late if (t["first"] >= 2023 and late) else early
                t["name"] = pool.pop(0) if pool else f"{g} title {i + 1}"
            continue
        for i, t in enumerate(mine):
            t["name"] = NAMES[g][i] if i < len(NAMES[g]) else f"{g} title {i + 1}"
    gone = sorted([t for t in titles if t["kind"] == "gone"], key=lambda t: -t["ads"][2019])
    for i, t in enumerate(gone):
        t["name"] = GONE_NAMES[i] if i < len(GONE_NAMES) else f"gone title {i + 1}"
    for t in titles:
        key = t.get("group", t["kind"])
        fam = FAM_P[key]
        t["family"] = str(rng.choice(list(fam), p=list(fam.values())))
        t["pay"] = PAY_MULT[key] * float(np.exp(rng.normal(0, 0.18)))
        t["pay_shown"] = float(rng.uniform(0.45, 0.70))
    dist_p = {"ai": [.24, .30, .14, .12, .10, .10], "online": [.12, .18, .26, .10, .20, .14], "energy": [.14, .12, .16, .18, .20, .20],
              "care": [.14, .12, .16, .26, .16, .16], "other": [.20, .20, .16, .14, .14, .16]}
    for t in titles:
        pr = dist_p.get(t.get("group"), [.18, .21, .18, .14, .15, .14])
        t["dist"] = dict(zip(DISTRICTS, (int(k) for k in rng.multinomial(t["ads"][2025], pr))))

    # verdicts of the hand check: 310 judged new work and 190 renamed
    for t in check:
        t["verdict"] = "renamed" if t["name"] in RENAMED else ("new work" if t["name"] in NEWWORK else "")
    p_new = {"ai": 0.72, "energy": 0.62, "online": 0.48, "care": 0.55, "other": 0.62}
    open_ = [t for t in check if not t["verdict"]]
    k = 310 - sum(t["verdict"] == "new work" for t in check)
    wts = np.array([p_new[t["group"]] * (1 + 0.004 * t["ads"][2025]) for t in open_])
    chosen = set(rng.choice(len(open_), k, replace=False, p=wts / wts.sum()))
    for i, t in enumerate(open_):
        t["verdict"] = "new work" if i in chosen else "renamed"

    def ads_share():
        return sum(t["ads"][2025] for t in check if t["verdict"] == "new work") / sum(t["ads"][2025] for t in check)
    while ads_share() < 0.645:
        a = max([t for t in open_ if t["verdict"] == "renamed"], key=lambda t: t["ads"][2025])
        b = min([t for t in open_ if t["verdict"] == "new work" and t["group"] == a["group"]], key=lambda t: t["ads"][2025])
        a["verdict"], b["verdict"] = "new work", "renamed"
    return titles


def share_rule(titles, test):
    sel = [t for t in titles if test(t)]
    return len(sel), sum(t["ads"][2025] for t in sel)


def tables(titles):
    t, s = {}, {}
    T25 = TOTAL[2025]
    rows = []
    for y in YEARS:
        live = sum(x["ads"][y] > 0 for x in titles)
        notin19 = sum(x["ads"][y] for x in titles if x["ads"][2019] == 0)
        rows.append([str(y), f"{TOTAL[y]:,}", f"{live:,}", f"{notin19:,}", f"{100 * notin19 / TOTAL[y]:.1f}%"])
    rows.append(["2019 to 2025", f"{sum(TOTAL.values()):,}", f"{len(titles):,}", "", ""])
    t["years"] = table("Ads and job titles per year.", ["Year", "Ads", "Different titles", "Ads with a title that had no ad in 2019", "Share"], rows,
                       "A year runs from October of the year before to September. Titles after cleaning.", widths=[18, 18, 20, 30, 14])

    new = [x for x in titles if x["kind"] == "new"]
    new_ads = sum(x["ads"][2025] for x in new)
    assert new_ads == 14700 and len(new) == 1150
    rows = []
    for g, name in GROUPS.items():
        mine = [x for x in new if x["group"] == g]
        a = sum(x["ads"][2025] for x in mine)
        ex = ", ".join(sorted(mine, key=lambda x: -x["ads"][2025])[i]["name"] for i in range(3))
        rows.append([name, len(mine), f"{100 * len(mine) / len(new):.0f}%", f"{a:,}", f"{100 * a / new_ads:.0f}%", ex])
        s[f"group_{g}"] = (len(mine), a)
    rows.append(["All new titles", len(new), "100%", f"{new_ads:,}", "100%", ""])
    t["groups"] = table("New titles in 2025, by group.", ["Group", "Titles", "Share of titles", "Ads 2025", "Share of ads", "Largest titles"], rows,
                        "New title: at least five ads in 2025 and no ad in 2019.", widths=[22, 8, 10, 10, 10, 40])

    top = sorted(new, key=lambda x: -x["ads"][2025])[:20]
    rows = [[str(i), x["name"], GROUPS[x["group"]], str(x["first"]), f"{x['ads'][2025]:,}"] for i, x in enumerate(top, 1)]
    t["top"] = table("The 20 new titles with the most ads in 2025.", ["Rank", "Title", "Group", "First ad", "Ads 2025"], rows,
                     "First ad: the year of the first ad with this title.", widths=[7, 33, 30, 12, 18])
    s["top"] = [(x["name"], x["ads"][2025], x["first"]) for x in top[:6]]

    gone = [x for x in titles if x["kind"] == "gone"]
    g19 = sum(x["ads"][2019] for x in gone)
    rows = [[str(i), x["name"], f"{x['ads'][2019]:,}", str(max(y for y in YEARS if x["ads"][y] > 0))]
            for i, x in enumerate(sorted(gone, key=lambda x: -x["ads"][2019])[:15], 1)]
    t["gone"] = table(f"The 15 titles with the most ads in 2019 among the {len(gone):,} titles that had no ad in 2025.",
                      ["Rank", "Title", "Ads 2019", "Last ad"], rows,
                      f"All {len(gone):,} such titles together had {g19:,} ads in 2019, {100 * g19 / TOTAL[2019]:.1f}% of the ads of that year.",
                      widths=[8, 50, 20, 22])
    s["gone"] = (len(gone), g19, round(100 * g19 / TOTAL[2019], 1))

    rows = []
    for f, name in FAMILIES.items():
        allf = sum(x["ads"][2025] for x in titles if x["family"] == f)
        nf = sum(x["ads"][2025] for x in new if x["family"] == f)
        g19f = sum(x["ads"][2019] for x in gone if x["family"] == f)
        a19 = sum(x["ads"][2019] for x in titles if x["family"] == f)
        rows.append([name, f"{allf:,}", f"{nf:,}", f"{100 * nf / allf:.1f}%", f"{100 * g19f / a19:.1f}%"])
    t["families"] = table("New and vanished titles by job family.", ["Job family", "Ads 2025", "Ads 2025 with new titles", "Share new",
                                                                    "Share of 2019 ads with titles gone by 2025"], rows,
                          "Each title was placed in one of the five job families of the city job register.", widths=[30, 14, 18, 14, 24])

    check = [x for x in new if x.get("checked")]
    rows = []
    for g, name in [*GROUPS.items(), ("all", "All checked titles")]:
        mine = [x for x in check if g == "all" or x["group"] == g]
        nw = [x for x in mine if x["verdict"] == "new work"]
        a, b = sum(x["ads"][2025] for x in nw), sum(x["ads"][2025] for x in mine)
        rows.append([name, len(mine), f"{len(nw)} ({100 * len(nw) / len(mine):.0f}%)", f"{len(mine) - len(nw)}", f"{100 * a / b:.0f}%"])
    nw_all = [x for x in check if x["verdict"] == "new work"]
    ads_share = sum(x["ads"][2025] for x in nw_all) / sum(x["ads"][2025] for x in check)
    t["check"] = table("The hand check of 500 new titles, drawn by lot.", ["Group", "Checked", "New work", "Renamed", "Share of ads: new work"], rows,
                       "New work: the tasks in the ad were not done under any title of 2019. Renamed: the ad describes work done in 2019 under another title.",
                       widths=[30, 13, 20, 13, 24])
    s["check"] = (len(check), len(nw_all), round(100 * ads_share), round(100 * new_ads * ads_share / T25, 1))

    rules = [("At least one ad in 2025, none in 2019", lambda x: x["ads"][2019] == 0 and x["ads"][2025] >= 1),
             ("At least five ads in 2025, none in 2019 (main rule)", lambda x: x["ads"][2019] == 0 and x["ads"][2025] >= 5),
             ("At least ten ads in 2025, none in 2019", lambda x: x["ads"][2019] == 0 and x["ads"][2025] >= 10),
             ("At least twenty ads in 2025, none in 2019", lambda x: x["ads"][2019] == 0 and x["ads"][2025] >= 20),
             ("At least five ads in 2025, none in 2019 or 2020", lambda x: x["ads"][2019] == 0 and x["ads"][2020] == 0 and x["ads"][2025] >= 5),
             ("At least five ads in 2024 and in 2025, none in 2019", lambda x: x["ads"][2019] == 0 and x["ads"][2024] >= 5 and x["ads"][2025] >= 5)]
    rows = []
    s["rules"] = []
    for label, test in rules:
        n, a = share_rule(titles, test)
        rows.append([label, f"{n:,}", f"{a:,}", f"{100 * a / T25:.1f}%"])
        s["rules"].append((label, n, a, round(100 * a / T25, 1)))
    t["rules"] = table("New titles in 2025 under other rules.", ["Rule", "Titles", "Ads 2025", "Share of the 163,000 ads of 2025"], rows, "",
                       widths=[52, 14, 14, 20])

    ads25 = np.concatenate([np.full(x["ads"][2025], x["pay"]) for x in titles if x["ads"][2025] and x["kind"] != "gone"])
    base = np.median(ads25)
    rows = []
    for label, test in [("All ads of 2025", lambda x: True), ("Titles that had ads in 2019", lambda x: x["kind"] == "cont"),
                        *[(f"New titles: {GROUPS[g][0].lower() + GROUPS[g][1:]}", lambda x, g=g: x.get("group") == g) for g in GROUPS]]:
        sel = [x for x in titles if test(x) and x["ads"][2025] and x["kind"] != "gone"]
        p = np.concatenate([np.full(x["ads"][2025], x["pay"]) for x in sel])
        shown = sum(x["ads"][2025] * x["pay_shown"] for x in sel) / sum(x["ads"][2025] for x in sel)
        rows.append([label, f"{100 * shown:.0f}%", f"{100 * np.median(p) / base:.0f}"])
    t["pay"] = table("Pay offered in the ads of 2025.", ["Ads", "Ads that state the pay", "Median pay offered (all ads of 2025 = 100)"], rows,
                     "Monthly pay before tax for full-time work, among the ads that state the pay.", widths=[46, 24, 30])

    # appendix: the 40 checked titles with the most ads in 2025
    big = sorted(check, key=lambda x: -x["ads"][2025])[:40]
    assert all(" title " not in x["name"] for x in big)
    rows = [[x["name"], GROUPS[x["group"]], str(x["first"]), f"{x['ads'][2025]}", x["verdict"]] for x in big]
    t["checklist"] = table("The 40 checked titles with the most ads in 2025, and the verdict of the hand check.",
                           ["Title", "Group", "First ad", "Ads 2025", "Verdict"], rows, "", small=True, widths=[34, 30, 10, 10, 16])
    s["checklist"] = (sum(x["verdict"] == "new work" for x in big),)
    ren = [x for x in big if x["verdict"] == "renamed"]
    rows = [[x["name"], OLD_TITLE[x["name"]], f"{x['ads'][2025]}"] for x in ren]
    t["renamed"] = table("The renamed titles among the 40 largest checked titles, and the title of 2019 under which the same work was advertised.",
                         ["Title of 2025", "Title of 2019 for the same work", "Ads 2025"], rows, "", widths=[40, 42, 18])

    rows = [[a, f"{b:,}" if b > 0 else f"–{-b:,}"] for a, b in CLEAN["ads"]]
    rows.append(["Ads kept, 2019 to 2025", f"{sum(b for _, b in CLEAN['ads']):,}"])
    assert sum(b for _, b in CLEAN["ads"]) == sum(TOTAL.values())
    rows += [[a, f"{b:,}"] for a, b in CLEAN["titles"]]
    t["clean"] = table("Cleaning the ads and the titles.", ["Step", "Number"], rows,
                       "The last step was done by hand for the 4,200 titles with the most ads; the others were merged by the same lists of words.",
                       widths=[75, 25])
    rows = []
    s["last"] = {}
    for y in YEARS[1:-1]:
        coh = [x for x in titles if x["ads"][2019] == 0 and x["ads"][y] >= 5 and all(x["ads"][z] < 5 for z in YEARS[1:] if z < y)]
        k5 = sum(x["ads"][2025] >= 5 for x in coh)
        k1 = sum(x["ads"][2025] >= 1 for x in coh)
        rows.append([str(y), len(coh), f"{k5} ({100 * k5 / len(coh):.0f}%)", f"{k1} ({100 * k1 / len(coh):.0f}%)", f"{len(coh) - k1}"])
        s["last"][y] = (len(coh), k5, k1)
    t["last"] = table("Do new titles last? Titles without an ad in 2019 that first reached five ads in a year, and what became of them by 2025.",
                      ["First year with five or more ads", "Titles", "Five or more ads in 2025", "Any ad in 2025", "No ad in 2025"], rows, "",
                      widths=[28, 12, 22, 20, 18])

    rows = []
    for d in DISTRICTS:
        a = sum(x["dist"][d] for x in titles)
        nw = sum(x["dist"][d] for x in titles if x["kind"] == "new")
        ai = sum(x["dist"][d] for x in titles if x.get("group") == "ai")
        rows.append([d, f"{a:,}", f"{nw:,}", f"{100 * nw / a:.1f}%", f"{100 * ai / a:.1f}%"])
    t["districts"] = table("Ads of 2025 with new titles, by district of the workplace.", ["District", "Ads 2025", "With new titles", "Share new",
                                                                                         "Share with titles that name AI, robots or data"], rows, "",
                           widths=[22, 15, 17, 15, 31])
    s["max_old"] = max(x["ads"][2025] for x in titles if x["kind"] == "cont")
    s["new_work_ads"] = round(new_ads * ads_share)
    s["ai_share_all"] = round(100 * s["group_ai"][1] / T25, 1)
    s["live"] = {y: sum(x["ads"][y] > 0 for x in titles) for y in YEARS}
    s["firstyear_ai"] = {y: sum(1 for x in new if x["group"] == "ai" and x["first"] == y) for y in YEARS[1:]}
    s["firstyear"] = {y: sum(1 for x in new if x["first"] == y) for y in YEARS[1:]}
    return t, s


def figures(titles, s):
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.bar(YEARS, [TOTAL[y] / 1000 for y in YEARS], color=SHADES[2], width=0.6)
    ax.set_ylabel("Ads (thousands)")
    ax2 = ax.twinx()
    share = [100 * sum(x["ads"][y] for x in titles if x["ads"][2019] == 0) / TOTAL[y] for y in YEARS]
    ax2.plot(YEARS, share, color=DARK, marker="o", lw=1.4)
    ax2.set_ylabel("Ads with a title that had\nno ad in 2019 (per cent)")
    ax2.set_ylim(0, 12)
    ax.set_xticks(YEARS)
    save_figure(fig, HERE, "fig1.png")

    new = [x for x in titles if x["kind"] == "new"]
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.3), sharey=True)
    names = list(GROUPS.values())
    axes[0].barh(range(5), [sum(x["group"] == g for x in new) for g in GROUPS], color=ACCENT, height=0.6)
    axes[1].barh(range(5), [sum(x["ads"][2025] for x in new if x["group"] == g) for g in GROUPS], color=SHADES[0], height=0.6)
    axes[0].set_yticks(range(5), names, fontsize=7.5)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("New titles")
    axes[1].set_xlabel("Ads in 2025")
    save_figure(fig, HERE, "fig2.png")

    check = [x for x in new if x.get("checked")]
    fig, ax = plt.subplots(figsize=(6.2, 2.3))
    for i, g in enumerate(GROUPS):
        a = sum(x["group"] == g and x["verdict"] == "new work" for x in check)
        b = sum(x["group"] == g and x["verdict"] == "renamed" for x in check)
        ax.barh(i, a, color=SHADES[0], height=0.6, label="New work" if i == 0 else None)
        ax.barh(i, b, left=a, color=SHADES[5], height=0.6, label="Renamed" if i == 0 else None)
    ax.set_yticks(range(5), names, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Checked titles")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    labels = ["1+ in 2025", "5+ (main)", "10+", "20+", "5+, none in\n2019 or 2020", "5+ in 2024\nand 2025"]
    vals = [r[3] for r in s["rules"]]
    ax.bar(range(len(vals)), vals, color=[SHADES[2] if i != 1 else DARK for i in range(len(vals))], width=0.6)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.2, f"{v:.1f}%", ha="center", fontsize=7.5)
    ax.set_xticks(range(len(vals)), labels, fontsize=7.5)
    ax.set_ylabel("Share of the ads of 2025\n(per cent)")
    ax.set_ylim(0, 12)
    save_figure(fig, HERE, "fig4.png")


def figure_last(s):
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    ys = list(s["last"])
    n = [s["last"][y][0] for y in ys]
    k5 = [s["last"][y][1] for y in ys]
    k1 = [s["last"][y][2] for y in ys]
    ax.bar(ys, k5, color=SHADES[0], width=0.6, label="Five or more ads in 2025")
    ax.bar(ys, [b - a for a, b in zip(k5, k1)], bottom=k5, color=SHADES[2], width=0.6, label="One to four ads in 2025")
    ax.bar(ys, [c - b for b, c in zip(k1, n)], bottom=k1, color=SHADES[5], width=0.6, label="No ad in 2025")
    ax.set_xticks(ys)
    ax.set_xlabel("First year with five or more ads")
    ax.set_ylabel("Titles")
    ax.legend(fontsize=7, frameon=False)
    save_figure(fig, HERE, "fig5.png")


def main():
    titles = make()
    t, s = tables(titles)
    save_tables(HERE, t)
    figures(titles, s)
    figure_last(s)
    return t, s


if __name__ == "__main__":
    t, s = main()
    for name, x in t.items():
        print(f"\n== {name}: {x['caption']}")
        print(" | ".join(x["header"]))
        for row in x["rows"]:
            print(" | ".join(str(c) for c in row))
        print("note:", x["note"])
    print({k: v for k, v in s.items() if not k.startswith("group_")})
