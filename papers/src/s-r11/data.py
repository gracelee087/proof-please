"""Made-up data of the survey of 800 employers (s-r11). Every firm and number is invented for the game Proof, Please!"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
SIZES = {"small": "20 to 49 workers", "medium": "50 to 250 workers", "large": "more than 250 workers"}
DRAWN = {"small": 1240, "medium": 760, "large": 350}
ANSWERED = {"small": 380, "medium": 270, "large": 150}
CUT = {"small": 99, "medium": 83, "large": 66}
NEW = {"small": 186, "medium": 170, "large": 108}
USE = {"small": 0.49, "medium": 0.66, "large": 0.83}
SECTORS = ["Manufacturing", "Building", "Shops and wholesale", "Transport and harbor", "Finance and insurance", "Business services",
           "Health and care", "Education", "Public offices", "Hotels and food", "Media and communication"]
SECTOR_P = [.13, .10, .15, .09, .06, .13, .10, .06, .06, .08, .04]
SECTOR_CUT = [0.8, 0.5, 1.0, 1.0, 1.9, 1.6, 0.7, 0.6, 1.2, 0.6, 1.8]
CUT_ROLES = {"Data entry": 114, "First replies to customers": 96, "Simple translation": 61, "Bookkeeping entries": 48,
             "Scheduling and bookings": 37, "Writing standard reports": 29, "Other roles": 22}
NEW_ROLES = {"Checking the output of AI tools": 187, "Looking after the firm's data": 142, "Training colleagues to work with AI": 120,
             "Managing the firm's AI tools": 88, "Data protection": 54, "Other new roles": 40}
FIELD = {"after the first letter": 412, "after the first reminder": 246, "after the second reminder": 142}
TRIAL = 25
DONT_KNOW = {"Q5": 48, "Q7": 40}
NO_Q9 = 23
WROTE = 311
OLD_ASKED = 640
OLD_LOST = {"closed": 41, "merged with another firm": 33, "no staff report of 2026 yet": 54}
LIMITS = {"Cost of the tools": 0.41, "Mistakes made by the tools": 0.47, "Rules on customers' data": 0.38, "Staff lack the skills": 0.33,
          "Customers do not want it": 0.17, "Unions or staff councils": 0.09, "Nothing holds us back": 0.14}


def pick(rng, items, k, weight=lambda x: 1.0):
    w = np.array([weight(x) for x in items], dtype=float)
    return [items[i] for i in rng.choice(len(items), k, replace=False, p=w / w.sum())]


def make():
    rng = np.random.default_rng(2026 + 11)
    firms = []
    for size in SIZES:
        lo, hi = {"small": (20, 49), "medium": (50, 250), "large": (251, 12000)}[size]
        for _ in range(ANSWERED[size]):
            n = int(min(hi, lo * np.exp(rng.exponential({"small": 0.35, "medium": 0.6, "large": 0.8}[size]))))
            firms.append({"size": size, "workers": n, "sector": int(rng.choice(len(SECTORS), p=SECTOR_P))})
    for f in firms:
        f["cut"] = f["new"] = False
        f["use"] = False
    for size in SIZES:
        mine = [f for f in firms if f["size"] == size]
        for f in pick(rng, mine, CUT[size], lambda f: SECTOR_CUT[f["sector"]]):
            f["cut"] = True
        for f in pick(rng, mine, NEW[size], lambda f: 1.0 + f["cut"]):
            f["new"] = True
        for f in pick(rng, mine, round(USE[size] * len(mine)), lambda f: 0.4 + f["cut"] + f["new"]):
            f["use"] = True
    cutters, makers = [f for f in firms if f["cut"]], [f for f in firms if f["new"]]
    for f in firms:
        f["cut_roles"], f["new_roles"] = [], []
    for role, k in CUT_ROLES.items():
        for f in pick(rng, cutters, k, lambda f: 1 + (f["size"] == "large")):
            f["cut_roles"].append(role)
    for f in cutters:
        if not f["cut_roles"]:
            f["cut_roles"].append(str(rng.choice(["Bookkeeping entries", "Scheduling and bookings", "Writing standard reports", "Other roles"])))
    for role, k in NEW_ROLES.items():
        for f in pick(rng, makers, k, lambda f: 1 + (f["size"] == "large")):
            f["new_roles"].append(role)
    for f in makers:
        if not f["new_roles"]:
            f["new_roles"].append(str(rng.choice(["Managing the firm's AI tools", "Data protection", "Other new roles"], p=[.45, .25, .30])))
    for f in firms:
        scale = f["workers"] / 60
        f["cut_posts"] = int(max(1, round(scale * rng.uniform(0.6, 2.2) * len(f["cut_roles"])))) if f["cut"] else 0
        f["new_posts"] = int(max(1, round(scale * rng.uniform(0.3, 1.0) * len(f["new_roles"])))) if f["new"] else 0
        f["growth"] = float(rng.normal(0.03, 0.06))
    # expected workers in 2029: 3.0% more than in 2026 in all 800 firms together
    total = sum(f["workers"] for f in firms)
    raw = [f["workers"] * (1 + f["growth"]) - f["cut_posts"] + f["new_posts"] for f in firms]
    target = round(total * 1.03)
    adj = (target - sum(raw)) / total
    for f, r in zip(firms, raw):
        f["expect_2029"] = int(round(r + adj * f["workers"]))
    firms[int(np.argmax([f["workers"] for f in firms]))]["expect_2029"] += target - sum(f["expect_2029"] for f in firms)
    for f in firms:
        f["limits"] = [k for k, q in LIMITS.items() if k != "Nothing holds us back" and rng.random() < q]
        if not f["limits"] and rng.random() < 0.7:
            f["limits"] = ["Nothing holds us back"]
    return firms


def old_plans():
    """512 firms that we asked in 2023 how many workers they expected in 2026, and their staff reports of 2026."""
    rng = np.random.default_rng(2023 + 11)
    firms = []
    for size, n in (("small", 230), ("medium", 180), ("large", 102)):
        lo, hi = {"small": (20, 49), "medium": (50, 250), "large": (251, 12000)}[size]
        for _ in range(n):
            w = int(min(hi, lo * np.exp(rng.exponential({"small": 0.35, "medium": 0.6, "large": 0.8}[size]))))
            firms.append({"size": size, "w2023": w, "plan": float(rng.normal(0.065, 0.07)), "real": float(rng.normal(0.012, 0.08))})
    t23 = sum(f["w2023"] for f in firms)
    for key, goal in (("plan", 0.06), ("real", 0.01)):
        shift = (goal * t23 - sum(f[key] * f["w2023"] for f in firms)) / t23
        for f in firms:
            f[key] += shift
    # six in ten firms expected more growth than they had: 309 of 512
    def more(f):
        return round(f["w2023"] * (1 + f["plan"])) > round(f["w2023"] * (1 + f["real"]))

    def less(f):
        return round(f["w2023"] * (1 + f["plan"])) < round(f["w2023"] * (1 + f["real"]))

    over = sum(more(f) for f in firms)
    for f in sorted(firms, key=lambda f: abs(f["plan"] - f["real"])):
        if over == 309:
            break
        if over < 309 and less(f):
            f["plan"], f["real"] = f["real"], f["plan"]
            over += 1
        elif over > 309 and more(f):
            f["plan"], f["real"] = f["real"], f["plan"]
            over -= 1
    for f in firms:
        f["e2026"] = int(round(f["w2023"] * (1 + f["plan"])))
        f["r2026"] = int(round(f["w2023"] * (1 + f["real"])))
    return firms


def tables(firms, old):
    t, s = {}, {}
    rows = [[SIZES[k], DRAWN[k], ANSWERED[k], f"{100 * ANSWERED[k] / DRAWN[k]:.0f}%"] for k in SIZES]
    rows.append(["All firms", sum(DRAWN.values()), sum(ANSWERED.values()), f"{100 * sum(ANSWERED.values()) / sum(DRAWN.values()):.0f}%"])
    t["response"] = table("Firms drawn and firms that answered, by size.", ["Size of firm", "Drawn", "Answered", "Share answered"], rows, "", widths=[40, 20, 20, 20])

    rows = []
    for k in [*SIZES, "all"]:
        mine = [f for f in firms if k == "all" or f["size"] == k]
        n = len(mine)
        c, w = sum(f["cut"] for f in mine), sum(f["new"] for f in mine)
        both = sum(f["cut"] and f["new"] for f in mine)
        neither = sum(not f["cut"] and not f["new"] for f in mine)
        rows.append([SIZES.get(k, "All firms"), n, f"{sum(f['use'] for f in mine)} ({100 * sum(f['use'] for f in mine) / n:.0f}%)",
                     f"{c} ({100 * c / n:.0f}%)", f"{w} ({100 * w / n:.0f}%)", f"{both} ({100 * both / n:.0f}%)", f"{neither} ({100 * neither / n:.0f}%)"])
        s[f"plans_{k}"] = rows[-1]
    t["plans"] = table("Use of AI tools today and plans for the next three years, by size of firm.",
                       ["Size of firm", "Firms", "Use AI tools today", "Plan to cut a role", "Plan a new role", "Both", "Neither"], rows,
                       "Cut a role: at least one role, because AI tools can do its work. New role: at least one role that does not exist in the firm today.",
                       widths=[24, 9, 15, 15, 14, 11, 12])

    cutters = [f for f in firms if f["cut"]]
    rows = [[r, sum(r in f["cut_roles"] for f in cutters), f"{100 * sum(r in f['cut_roles'] for f in cutters) / len(firms):.0f}%"] for r in CUT_ROLES]
    t["cutroles"] = table(f"Roles that the {len(cutters)} firms with plans to cut named.", ["Role", "Firms", "Share of all 800 firms"], rows,
                          "More than one role could be named.", widths=[50, 20, 30])
    makers = [f for f in firms if f["new"]]
    rows = [[r, sum(r in f["new_roles"] for f in makers), f"{100 * sum(r in f['new_roles'] for f in makers) / len(firms):.0f}%"] for r in NEW_ROLES]
    t["newroles"] = table(f"New roles that the {len(makers)} firms with plans for new roles named.", ["New role", "Firms", "Share of all 800 firms"], rows,
                          "More than one role could be named.", widths=[50, 20, 30])

    tot26 = sum(f["workers"] for f in firms)
    tot29 = sum(f["expect_2029"] for f in firms)
    cp, np_ = sum(f["cut_posts"] for f in firms), sum(f["new_posts"] for f in firms)
    rows = [["Workers in the 800 firms, early 2026", f"{tot26:,}"], ["Posts that firms plan to cut because of AI", f"{cp:,}"],
            ["Posts in new roles that firms plan", f"{np_:,}"], ["Workers that firms expect in 2029", f"{tot29:,}"],
            ["Expected change, 2026 to 2029", f"{tot29 - tot26:+,} ({100 * (tot29 - tot26) / tot26:+.1f}%)"]]
    t["posts"] = table("Posts and workers in the 800 firms.", ["", "Number"], rows,
                       "The expected change includes all reasons for growth or decline, not only AI.", widths=[70, 30])
    s["posts"] = (tot26, cp, np_, tot29, round(100 * (tot29 - tot26) / tot26, 1))

    rows = []
    for i, name in enumerate(SECTORS):
        mine = [f for f in firms if f["sector"] == i]
        a, b = sum(f["workers"] for f in mine), sum(f["expect_2029"] for f in mine)
        rows.append([name, len(mine), f"{100 * np.mean([f['cut'] for f in mine]):.0f}%", f"{100 * np.mean([f['new'] for f in mine]):.0f}%",
                     f"{100 * (b - a) / a:+.1f}%"])
    t["sectors"] = table("Plans by sector.", ["Sector", "Firms", "Plan to cut a role", "Plan a new role", "Expected change in workers"], rows, "",
                         widths=[32, 10, 19, 19, 20])

    rows = []
    for k in [*SIZES, "all"]:
        mine = [f for f in old if k == "all" or f["size"] == k]
        a = sum(f["w2023"] for f in mine)
        e = sum(f["e2026"] for f in mine)
        r = sum(f["r2026"] for f in mine)
        over = sum(f["e2026"] > f["r2026"] for f in mine)
        rows.append([SIZES.get(k, "All firms"), len(mine), f"{a:,}", f"{e:,} ({100 * (e - a) / a:+.0f}%)", f"{r:,} ({100 * (r - a) / a:+.0f}%)",
                     f"{over} ({100 * over / len(mine):.0f}%)"])
        s[f"old_{k}"] = rows[-1]
    t["old"] = table("The check of old plans: what 512 firms expected in 2023 for 2026, and what their staff reports of 2026 show.",
                     ["Size of firm", "Firms", "Workers 2023", "Expected for 2026", "Staff reports 2026", "Expected more than they had"], rows,
                     "Firms that we asked in spring 2023 and whose staff reports of 2026 we could find.", widths=[24, 8, 14, 18, 18, 18])

    rows = [[k, f"{sum(k in f['limits'] for f in firms)}", f"{100 * np.mean([k in f['limits'] for f in firms]):.0f}%"] for k in LIMITS]
    t["limits"] = table("What holds firms back from using AI tools more.", ["Answer", "Firms", "Share"], rows, "More than one answer was possible.",
                        widths=[56, 20, 24])

    rows = []
    for label, test in (("Use AI tools today", lambda f: f["use"]), ("Do not use AI tools yet", lambda f: not f["use"])):
        mine = [f for f in firms if test(f)]
        n = len(mine)
        rows.append([label, n, f"{sum(f['cut'] for f in mine)} ({100 * np.mean([f['cut'] for f in mine]):.0f}%)",
                     f"{sum(f['new'] for f in mine)} ({100 * np.mean([f['new'] for f in mine]):.0f}%)",
                     f"{sum(f['cut'] and f['new'] for f in mine)} ({100 * np.mean([f['cut'] and f['new'] for f in mine]):.0f}%)"])
    t["byuse"] = table("Plans of firms that use AI tools today and of firms that do not.", ["Firms", "n", "Plan to cut a role", "Plan a new role", "Both"], rows,
                       "", widths=[34, 10, 19, 19, 18])

    rows = []
    for k in [*SIZES, "all"]:
        mine = [f for f in firms if k == "all" or f["size"] == k]
        a, b = sum(f["workers"] for f in mine), sum(f["expect_2029"] for f in mine)
        c, d = sum(f["cut_posts"] for f in mine), sum(f["new_posts"] for f in mine)
        rows.append([SIZES.get(k, "All firms"), f"{a:,}", f"{c:,} ({100 * c / a:.1f}%)", f"{d:,} ({100 * d / a:.1f}%)", f"{b:,}", f"{100 * (b - a) / a:+.1f}%"])
    t["sizeposts"] = table("Workers, planned posts and expected workers, by size of firm.",
                           ["Size of firm", "Workers 2026", "Posts to cut", "New posts", "Expected 2029", "Change"], rows,
                           "Per cent of the workers of 2026 in brackets.", widths=[24, 15, 16, 16, 15, 14])

    pick_rng = np.random.default_rng(800)
    chosen = sorted(pick_rng.choice(len(firms), 60, replace=False))
    short = {"Data entry": "data entry", "First replies to customers": "first replies", "Simple translation": "translation",
             "Bookkeeping entries": "bookkeeping", "Scheduling and bookings": "scheduling", "Writing standard reports": "standard reports",
             "Other roles": "other", "Checking the output of AI tools": "checking AI output", "Looking after the firm's data": "data care",
             "Training colleagues to work with AI": "training colleagues", "Managing the firm's AI tools": "managing AI tools",
             "Data protection": "data protection", "Other new roles": "other"}
    rows = []
    for i, k in enumerate(chosen, 1):
        f = firms[k]
        rows.append([f"F{i:02d}", SECTORS[f["sector"]], f"{f['workers']:,}", "yes" if f["use"] else "no",
                     ", ".join(short[r] for r in f["cut_roles"]) or "none", ", ".join(short[r] for r in f["new_roles"]) or "none",
                     f"{100 * (f['expect_2029'] - f['workers']) / f['workers']:+.0f}%"])
    t["firmlist"] = table("Sixty of the 800 firms, drawn by lot: their answers in short.",
                          ["No.", "Sector", "Workers", "AI today", "Roles to cut", "New roles", "Expected change"], rows,
                          "Expected change: workers that the firm expects in 2029 compared with early 2026.", small=True,
                          widths=[6, 21, 9, 8, 22, 24, 10])
    s["firmlist_cut"] = sum(firms[k]["cut"] for k in chosen)
    s["firmlist_new"] = sum(firms[k]["new"] for k in chosen)

    assert sum(FIELD.values()) == len(firms) and OLD_ASKED - sum(OLD_LOST.values()) == len(old)
    rows = [["Firms drawn from the trade register, December 2025", f"{sum(DRAWN.values()):,}"]]
    rows += [[f"Firms that answered {k}", f"{v}"] for k, v in FIELD.items()]
    rows += [["Firms that answered in all", f"{len(firms)}"],
             ["Firms that tried the questionnaire in November 2025 (not in the sample)", f"{TRIAL}"],
             ["Firms that answered \"do not know\" to Q5", f"{DONT_KNOW['Q5']} ({100 * DONT_KNOW['Q5'] / len(firms):.0f}%)"],
             ["Firms that answered \"do not know\" to Q7", f"{DONT_KNOW['Q7']} ({100 * DONT_KNOW['Q7'] / len(firms):.0f}%)"],
             ["Firms that did not answer Q9 (workers expected in three years)", f"{NO_Q9}"],
             ["Firms that wrote something in Q10", f"{WROTE}"],
             ["Firms asked in spring 2023 about their workers in 2026", f"{OLD_ASKED}"]]
    rows += [[f"  of these: {k}", f"{v}"] for k, v in OLD_LOST.items()]
    rows += [["  of these: staff report of 2026 found (the check of old plans)", f"{len(old)}"]]
    t["fieldwork"] = table("The survey in numbers: answers, missing answers and the firms of the check.", ["", "Firms"], rows,
                           "\"Do not know\" was counted as no. For firms that did not answer Q9, the number of workers today was used.",
                           widths=[78, 22])

    w = {k: DRAWN[k] / ANSWERED[k] for k in SIZES}
    rows = []
    for label, key in (("Use AI tools today", "use"), ("Plan to cut at least one role", "cut"), ("Plan at least one new role", "new")):
        unw = 100 * np.mean([f[key] for f in firms])
        wtd = 100 * np.average([f[key] for f in firms], weights=[w[f["size"]] for f in firms])
        rows.append([label, f"{unw:.1f}%", f"{wtd:.1f}%"])
    t["weighted"] = table("Main results without and with weights.", ["Answer", "Unweighted", "Weighted"], rows,
                          "Weights: the number of firms drawn in each size class divided by the number that answered, so that the sizes match the trade register.",
                          widths=[56, 22, 22])
    s["weighted"] = rows
    return t, s


def figures(firms, old):
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    x = np.arange(len(SIZES))
    for k, (key, label, color) in enumerate((("use", "Use AI tools today", SHADES[2]), ("cut", "Plan to cut a role", SHADES[5]), ("new", "Plan a new role", SHADES[0]))):
        ys = [100 * np.mean([f[key] for f in firms if f["size"] == s]) for s in SIZES]
        ax.bar(x + (k - 1) * 0.26, ys, width=0.26, color=color, label=label)
        for xi, y in zip(x, ys):
            ax.text(xi + (k - 1) * 0.26, y + 1, f"{y:.0f}%", ha="center", fontsize=7)
    ax.set_xticks(x, list(SIZES.values()))
    ax.set_ylabel("Share of firms (per cent)")
    ax.set_ylim(0, 100)
    ax.legend(fontsize=7.5, frameon=False, ncol=3, loc="upper left")
    save_figure(fig, HERE, "fig1.png")

    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.6))
    for ax, roles, firms_with, color, title in ((axes[0], CUT_ROLES, [f for f in firms if f["cut"]], SHADES[5], "Roles to cut"),
                                                (axes[1], NEW_ROLES, [f for f in firms if f["new"]], SHADES[0], "New roles")):
        names = list(roles)
        ys = [sum(r in f["cut_roles" if roles is CUT_ROLES else "new_roles"] for f in firms_with) for r in names]
        ax.barh(range(len(names)), ys, color=color, height=0.6)
        ax.set_yticks(range(len(names)), names, fontsize=7)
        ax.invert_yaxis()
        ax.set_title(title, fontsize=8.5)
        ax.set_xlabel("Firms", fontsize=8)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    pe = [100 * (f["e2026"] - f["w2023"]) / f["w2023"] for f in old]
    pr = [100 * (f["r2026"] - f["w2023"]) / f["w2023"] for f in old]
    ax.scatter(pe, pr, s=7, color=ACCENT, alpha=0.5)
    ax.plot([-30, 40], [-30, 40], color=DARK, lw=0.8, ls="--")
    ax.set_xlim(-30, 40)
    ax.set_ylim(-30, 40)
    ax.set_xlabel("Change in workers that the firm expected\nin 2023 for 2026 (per cent)")
    ax.set_ylabel("Change in the staff\nreports of 2026 (per cent)")
    ax.text(18, -24, "below the line: expected more\nthan the firm had", fontsize=7)
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    vals = []
    for i, name in enumerate(SECTORS):
        mine = [f for f in firms if f["sector"] == i]
        a, b = sum(f["workers"] for f in mine), sum(f["expect_2029"] for f in mine)
        vals.append((name, 100 * (b - a) / a))
    vals.sort(key=lambda v: v[1])
    ax.barh(range(len(vals)), [v[1] for v in vals], color=[SHADES[5] if v[1] < 0 else ACCENT for v in vals], height=0.6)
    ax.set_yticks(range(len(vals)), [v[0] for v in vals], fontsize=7.5)
    ax.axvline(0, color=DARK, lw=0.8)
    ax.set_xlabel("Change in workers that firms expect from 2026 to 2029 (per cent)")
    save_figure(fig, HERE, "fig4.png")


def main():
    firms = make()
    old = old_plans()
    t, s = tables(firms, old)
    save_tables(HERE, t)
    figures(firms, old)
    return t, s


if __name__ == "__main__":
    t, s = main()
    for name, x in t.items():
        print(f"\n== {name}: {x['caption']}")
        print(" | ".join(x["header"]))
        for row in x["rows"]:
            print(" | ".join(row))
        print("note:", x["note"])
    print(s["posts"], s["firmlist_cut"], s["firmlist_new"])
