"""Made-up data of the survey of how students use AI for schoolwork (s-c07). Every number is invented for the game Proof, Please!

src/make_papers.py runs this file. It makes the forms of 1,010 students in 62 classes of 31 schools drawn by lot, 900 of
them usable, and writes forms.csv, tables.json and the figures next to it.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
SCHOOLS_IN_CITY, SCHOOLS, CLASSES_PER_SCHOOL = 64, 31, 2
PRESENT, USABLE = 1010, 900
OLDER, USERS = 386, 648
USERS_OLDER = 324  # 84% of 386; the other 324 users are younger, 63% of 514
WEEKLY = 342  # 38% of 900
DISTRICTS = ["Neon School", "Arcade Harbor", "Flood Street", "Lantern Hill", "Old Mill", "Tin Roof"]
# among the 648 users: (label, count, weight on: older, weekly, writes)
USES = [("To explain something I did not understand", 395, (0.1, 0.5, 0.0)), ("To get ideas for a project or a text", 301, (0.2, 0.5, 0.6)),
        ("To check my answers", 311, (0.2, 0.6, 0.2)), ("To summarise something I had to read", 259, (0.5, 0.6, 0.8)),
        ("To solve mathematics or science problems", 220, (0.0, 0.7, 0.7)), ("To write texts or parts of texts that I handed in", 188, (0.6, 0.9, 0.0)),
        ("To translate", 143, (0.1, 0.3, 0.4)), ("To quiz me before a test", 110, (0.1, 0.5, -0.3))]
CHECKS = [("I check answers of the AI with another source, such as the textbook", 337, (0.4, 0.1, -0.5)),
          ("I have noticed at least once that the AI gave a wrong answer", 168, (0.6, 0.6, 0.0)),
          ("I have handed in work from the AI without reading it through", 117, (0.2, 0.7, 1.4))]
VIEWS = [("I think less about my homework since I use AI", 240, (0.1, 0.9, 1.1)), ("AI explains things better than my textbook", 285, (0.2, 0.6, 0.1)),
         ("I learn more with AI than without it", 252, (0.0, 0.6, 0.2)), ("AI makes too many mistakes to trust it", 214, (0.5, -0.2, -0.3)),
         ("I would not want my teacher to know how I use AI", 201, (0.1, 0.6, 1.2))]
FREQ = ["Never", "Less than once a month", "At least once a month, not every week", "Every week, not every day", "Every day or almost"]


def choose(pool, k, weights, rng):
    w = np.exp(np.array(weights, float))
    idx = rng.choice(len(pool), k, replace=False, p=w / w.sum())
    return {pool[i]["form"] for i in idx}


def make(seed=2505):
    rng = np.random.default_rng(seed)
    schools = rng.choice(SCHOOLS_IN_CITY, SCHOOLS, replace=False) + 1
    district = {int(s): DISTRICTS[int(s) % 6] for s in schools}
    forms = []
    # 62 classes, sizes on the list from 14 to 22; who is present is drawn so that 1,010 are present
    classes = []
    for s in schools:
        for c in range(CLASSES_PER_SCHOOL):
            older = bool(rng.random() < OLDER / USABLE)
            classes.append({"school": int(s), "class": f"S{int(s):02d}{'ab'[c]}", "older": older, "listed": int(rng.integers(14, 23))})
    listed = sum(c["listed"] for c in classes)
    present_flags = np.zeros(listed, bool)
    present_flags[rng.choice(listed, PRESENT, replace=False)] = True
    k = 0
    for c in classes:
        for _ in range(c["listed"]):
            if present_flags[k]:
                age = int(rng.choice([16, 17, 18], p=[0.38, 0.38, 0.24]) if c["older"] else rng.choice([13, 14, 15], p=[0.32, 0.35, 0.33]))
                forms.append({"form": len(forms) + 1, "school": c["school"], "district": district[c["school"]], "class": c["class"], "age": age,
                              "girl": bool(rng.random() < 0.5)})
            k += 1
    out = {"listed": listed}
    # usable forms: 900 of 1,010, drawn so that 386 older students remain
    older_idx = [f for f in forms if f["age"] >= 16]
    younger_idx = [f for f in forms if f["age"] < 16]
    keep = set(rng.choice([f["form"] for f in older_idx], OLDER, replace=False)) | set(rng.choice([f["form"] for f in younger_idx], USABLE - OLDER, replace=False))
    for f in forms:
        f["usable"] = f["form"] in keep
    U = [f for f in forms if f["usable"]]
    # who uses AI: exactly 324 older and 324 younger, older ages more likely within each band
    users = choose([f for f in U if f["age"] >= 16], USERS_OLDER, [0.3 * (f["age"] - 16) for f in U if f["age"] >= 16], rng)
    users |= choose([f for f in U if f["age"] < 16], USERS - USERS_OLDER, [0.4 * (f["age"] - 13) for f in U if f["age"] < 16], rng)
    for f in U:
        f["user"] = f["form"] in users
    us = [f for f in U if f["user"]]
    weekly = choose(us, WEEKLY, [0.5 * (f["age"] >= 16) + 0.15 * (f["age"] - 13) for f in us], rng)
    for f in U:
        if not f["user"]:
            f["freq"] = FREQ[0] if rng.random() < 0.62 else FREQ[1]
        elif f["form"] in weekly:
            f["freq"] = FREQ[4] if rng.random() < 0.27 else FREQ[3]
        else:
            f["freq"] = FREQ[2]
        f["weekly"] = f["form"] in weekly
    # uses: the write item first, since other items lean on it
    write_label = USES[5][0]
    w = USES[5][2]
    writes = choose(us, USES[5][1], [w[0] * (f["age"] >= 16) + w[1] * f["weekly"] for f in us], rng)
    for f in us:
        f[write_label] = f["form"] in writes
    for label, n, (wo, ww, wr) in USES + CHECKS + VIEWS:
        if label == write_label:
            continue
        chosen = choose(us, n, [wo * (f["age"] >= 16) + ww * f["weekly"] + wr * f[write_label] for f in us], rng)
        for f in us:
            f[label] = f["form"] in chosen
    # school rules, everyone
    for f in U:
        f["rules"] = rng.choice(["Yes", "No", "I do not know"], p=[0.38, 0.29, 0.33])
    # reasons of the non-users (more than one possible)
    non = [f for f in U if not f["user"]]
    for f in non:
        f["why_not"] = [r for r, p in (("I do not need it", 0.48), ("It is not allowed at my school or by my parents", 0.27),
                                       ("I do not trust it", 0.22), ("I do not know how", 0.12), ("I have no device of my own", 0.08)) if rng.random() < p]
    return forms, U, out


def cluster_ci(U, key):
    """Share with a 95% interval that allows for the classes."""
    y = np.array([f[key] for f in U], float)
    p = y.mean()
    cls = sorted({f["class"] for f in U})
    C = len(cls)
    tot = np.array([sum(f[key] for f in U if f["class"] == c) for c in cls], float)
    n_c = np.array([sum(1 for f in U if f["class"] == c) for c in cls], float)
    var = C / (C - 1) * np.sum((tot - p * n_c) ** 2) / len(y) ** 2
    se = np.sqrt(var)
    deff = var / (p * (1 - p) / len(y))
    return 100 * p, 100 * (p - 1.96 * se), 100 * (p + 1.96 * se), deff


def main():
    forms, U, out = make()
    t = {}
    us = [f for f in U if f["user"]]
    yo = {"younger": [f for f in U if f["age"] < 16], "older": [f for f in U if f["age"] >= 16]}
    out["present"], out["usable"], out["users"] = len(forms), len(U), len(us)
    out["unusable"] = len(forms) - len(U)
    out["older"], out["younger"] = len(yo["older"]), len(yo["younger"])
    out["schools"], out["classes"] = len({f["school"] for f in forms}), len({f["class"] for f in forms})

    # Table 1: who answered
    rows = [["Schools / classes", f"{out['schools']} / {out['classes']}", ""],
            ["Students on the class lists", f"{out['listed']:,}", ""],
            ["Students present on the day", f"{out['present']:,}", ""],
            ["Usable forms", f"{out['usable']}", ""]]
    for a in range(13, 19):
        n = sum(f["age"] == a for f in U)
        rows.append([f"Age {a}", str(n), f"{100 * n / len(U):.0f}%"])
    rows.append(["Girls", str(sum(f["girl"] for f in U)), f"{100 * np.mean([f['girl'] for f in U]):.0f}%"])
    for d in DISTRICTS:
        n = sum(f["district"] == d for f in U)
        rows.append([f"District of the school: {d}", str(n), f"{100 * n / len(U):.0f}%"])
    t["sample"] = table("Who answered.", ["", "Number", "Share of usable forms"], rows,
                        "Usable forms: all forms except those left empty, with fewer than half of the questions answered, or with joke answers (Section 2.4).")
    out["girls"] = np.mean([f["girl"] for f in U])

    # Table 2: how often
    rows = []
    out["freq"] = {}
    for fr in FREQ:
        r = [fr]
        for grp in ("younger", "older"):
            n = sum(f["freq"] == fr for f in yo[grp])
            r.append(f"{n} ({100 * n / len(yo[grp]):.0f}%)")
        n = sum(f["freq"] == fr for f in U)
        out["freq"][fr] = n
        r.append(f"{n} ({100 * n / len(U):.0f}%)")
        rows.append(r)
    for label, key in (("At least once a month", "user"), ("At least every week", "weekly")):
        r = [label]
        for grp in ("younger", "older"):
            n = sum(f[key] for f in yo[grp])
            r.append(f"{n} ({100 * n / len(yo[grp]):.0f}%)")
        n = sum(f[key] for f in U)
        r.append(f"{n} ({100 * n / len(U):.0f}%)")
        rows.append(r)
    t["freq"] = table("How often students use AI for schoolwork.", ["", f"Age 13 to 15 ({out['younger']})", f"Age 16 to 18 ({out['older']})",
                                                                   f"All ({out['usable']})"], rows,
                      "Question: How often have you used an AI (for example a chat assistant) for schoolwork since the start of this school year?")
    out["user_ci"] = cluster_ci(U, "user")
    out["weekly_ci"] = cluster_ci(U, "weekly")
    out["user_age"] = {a: 100 * np.mean([f["user"] for f in U if f["age"] == a]) for a in range(13, 19)}
    out["user_grp"] = {g: 100 * np.mean([f["user"] for f in yo[g]]) for g in yo}
    out["user_girls"] = (100 * np.mean([f["user"] for f in U if f["girl"]]), 100 * np.mean([f["user"] for f in U if not f["girl"]]))
    out["user_district"] = {d: 100 * np.mean([f["user"] for f in U if f["district"] == d]) for d in DISTRICTS}
    sch = {}
    for f in U:
        sch.setdefault(f["school"], []).append(f["user"])
    out["user_school_range"] = (100 * min(np.mean(v) for v in sch.values()), 100 * max(np.mean(v) for v in sch.values()))

    # Table 3: what for (users)
    usg = {"younger": [f for f in us if f["age"] < 16], "older": [f for f in us if f["age"] >= 16]}
    rows = []
    out["uses"] = {}
    for label, n, _ in USES:
        r = [label]
        for grp in ("younger", "older"):
            k = sum(f[label] for f in usg[grp])
            r.append(f"{100 * k / len(usg[grp]):.0f}%")
        k = sum(f[label] for f in us)
        out["uses"][label] = (k, 100 * k / len(us))
        r.append(f"{k} ({100 * k / len(us):.0f}%)")
        rows.append(r)
    t["uses"] = table("What students use AI for: students who use it at least once a month.", ["Use", f"Age 13 to 15 ({len(usg['younger'])})",
                                                                                              f"Age 16 to 18 ({len(usg['older'])})", f"All ({len(us)})"], rows,
                      "Students could tick any number of uses.")

    # Table 4: checking and trust
    rows = []
    out["checks"] = {}
    for label, n, _ in CHECKS:
        r = [label]
        for grp in ("younger", "older"):
            k = sum(f[label] for f in usg[grp])
            r.append(f"{100 * k / len(usg[grp]):.0f}%")
        k = sum(f[label] for f in us)
        out["checks"][label] = (k, 100 * k / len(us))
        r.append(f"{k} ({100 * k / len(us):.0f}%)")
        rows.append(r)
    t["checks"] = table("Checking the AI: students who use it at least once a month.", ["Statement", f"Age 13 to 15", f"Age 16 to 18", f"All ({len(us)})"], rows,
                        "Share of the students who answered yes.")

    # Table 5: views, by how often and whether AI writes their texts
    rows = []
    out["views"] = {}
    wl = USES[5][0]
    for label, n, _ in VIEWS:
        k = sum(f[label] for f in us)
        wk = [f for f in us if f["weekly"]]
        mo = [f for f in us if not f["weekly"]]
        wr = [f for f in us if f[wl]]
        nw = [f for f in us if not f[wl]]
        v = (k, 100 * k / len(us), 100 * np.mean([f[label] for f in mo]), 100 * np.mean([f[label] for f in wk]), 100 * np.mean([f[label] for f in nw]),
             100 * np.mean([f[label] for f in wr]))
        out["views"][label] = v
        rows.append([label, f"{k} ({v[1]:.0f}%)", f"{v[2]:.0f}%", f"{v[3]:.0f}%", f"{v[4]:.0f}%", f"{v[5]:.0f}%"])
    out["n_weekly_users"], out["n_writers"] = sum(f["weekly"] for f in us), sum(f[wl] for f in us)
    t["views"] = table("What students who use AI think about it: share who agree.", [
        "Statement", f"All users ({len(us)})", f"Monthly, not weekly ({len(us) - out['n_weekly_users']})", f"Weekly ({out['n_weekly_users']})",
        f"AI does not write their texts ({len(us) - out['n_writers']})", f"AI writes their texts ({out['n_writers']})"], rows,
        "Agree: the answers 'agree' and 'strongly agree' on a scale of five. AI writes their texts: students who ticked the use "
        "'to write texts or parts of texts that I handed in'.", small=True)
    out["unread_writers"] = (100 * np.mean([f[CHECKS[2][0]] for f in us if f[wl]]), 100 * np.mean([f[CHECKS[2][0]] for f in us if not f[wl]]))
    out["less_and_better"] = sum(f[VIEWS[0][0]] and f[VIEWS[1][0]] for f in us)

    # views by age band and sex
    rows = []
    out["views_by"] = {}
    for label, n, _ in VIEWS:
        r = [label]
        vals = []
        for name, f_ in (("younger", lambda f: f["age"] < 16), ("older", lambda f: f["age"] >= 16), ("girls", lambda f: f["girl"]), ("boys", lambda f: not f["girl"])):
            v = 100 * np.mean([f[label] for f in us if f_(f)])
            vals.append(v)
            r.append(f"{v:.0f}%")
        out["views_by"][label] = vals
        rows.append(r)
    ng = sum(f["girl"] for f in us)
    t["views_by"] = table("What students who use AI think about it, by age and sex: share who agree.", [
        "Statement", f"Age 13 to 15 ({len(usg['younger'])})", f"Age 16 to 18 ({len(usg['older'])})", f"Girls ({ng})", f"Boys ({len(us) - ng})"], rows,
        "Students who use AI at least once a month. Boys: all students who did not tick 'girl', including the few who did not want to say.")
    # daily users
    daily = [f for f in us if f["freq"] == FREQ[4]]
    out["daily"] = (len(daily), 100 * np.mean([f[wl] for f in daily]), 100 * np.mean([f[VIEWS[0][0]] for f in daily]),
                    100 * np.mean([f[VIEWS[1][0]] for f in daily]), 100 * np.mean([f[CHECKS[2][0]] for f in daily]), 100 * np.mean([f["age"] >= 16 for f in daily]))
    # views by frequency, for the figure
    out["views_freq"] = {}
    for fr in FREQ[2:]:
        mine = [f for f in us if f["freq"] == fr]
        out["views_freq"][fr] = (len(mine), [100 * np.mean([f[lab] for f in mine]) for lab, _, _ in VIEWS])
    # uses by how often
    out["uses_freq"] = {lab: (100 * np.mean([f[lab] for f in us if not f["weekly"]]), 100 * np.mean([f[lab] for f in us if f["weekly"]])) for lab, _, _ in USES}
    # precision: half-width of a 95% interval for a share of 50% among 900 students drawn alone
    out["halfwidth_50"] = 100 * 1.96 * np.sqrt(0.25 / len(U))

    # rules and non-users
    out["rules"] = {r: sum(f["rules"] == r for f in U) for r in ("Yes", "No", "I do not know")}
    non = [f for f in U if not f["user"]]
    out["non_users"] = len(non)
    reasons = {}
    for f in non:
        for r in f["why_not"]:
            reasons[r] = reasons.get(r, 0) + 1
    out["why_not"] = {r: (k, 100 * k / len(non)) for r, k in sorted(reasons.items(), key=lambda x: -x[1])}
    t["rules"] = table("School rules, and why some students do not use AI.", ["Question and answer", "Students", "Share"],
        [[f"My school has clear rules on AI for schoolwork: {r.lower() if r != 'I do not know' else r}", str(k), f"{100 * k / len(U):.0f}% of {len(U)}"]
         for r, k in out["rules"].items()] +
        [[f"Why do you not use AI? {r}", str(k), f"{p:.0f}% of {len(non)}"] for r, (k, p) in out["why_not"].items()],
        f"The question on rules was answered by all {len(U)} students; the question why not by the {len(non)} students who use AI less than once "
        "a month or never, who could tick any number of reasons.")

    # weighting by school size: schools were drawn with equal chances, so students of small schools count more than their share
    rng = np.random.default_rng(77)
    size = {s: int(rng.integers(280, 1150)) for s in {f["school"] for f in U}}
    wts = np.array([size[f["school"]] / sum(1 for g in U if g["school"] == f["school"]) for f in U])
    out["weighted"] = {key: 100 * np.sum(wts * np.array([f[key] for f in U], float)) / wts.sum() for key in ("user", "weekly")}
    out["weighted_views"] = {}
    wu = np.array([size[f["school"]] / sum(1 for g in U if g["school"] == f["school"]) for f in us])
    for lab, _, _ in VIEWS[:2]:
        out["weighted_views"][lab] = 100 * np.sum(wu * np.array([f[lab] for f in us], float)) / wu.sum()
    out["school_size"] = (min(size.values()), max(size.values()))
    # the open question at the end of the form, coded by both authors
    answered = int(rng.binomial(len(U), 0.46))
    themes = [("AI helps me when no one else can, for example late in the evening", 0.31), ("Teachers should explain what is allowed", 0.24),
              ("Everyone uses it, also the students who say they do not", 0.17), ("I worry that I learn less", 0.14),
              ("AI is sometimes wrong and teachers should know that", 0.11), ("Other", 0.15)]
    out["open"] = (answered, {name: int(rng.binomial(answered, q)) for name, q in themes})
    out["open_agree"] = (answered, int(round(answered * 0.88)))

    # design effects
    out["deff_views"] = {lab: cluster_ci(us, lab)[3] for lab, _, _ in VIEWS[:2]}
    out["ci_views"] = {lab: cluster_ci(us, lab)[:3] for lab, _, _ in VIEWS[:2]}
    out["ci_write"] = cluster_ci(us, wl)[:3]

    with (HERE / "forms.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        cols = ["form", "school", "district", "class", "age", "girl", "freq"] + [lab for lab, _, _ in USES + CHECKS + VIEWS] + ["rules"]
        w.writerow(cols)
        for f in U:
            w.writerow([f.get(c, "") if not isinstance(f.get(c, ""), (bool, np.bool_)) else int(f[c]) for c in cols])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ages = list(range(13, 19))
    mon = [100 * np.mean([f["user"] for f in U if f["age"] == a]) for a in ages]
    wkl = [100 * np.mean([f["weekly"] for f in U if f["age"] == a]) for a in ages]
    ax.bar(ages, mon, color=SHADES[2], width=0.6, label="At least once a month")
    ax.bar(ages, wkl, color=ACCENT, width=0.6, label="At least every week")
    for a, m in zip(ages, mon):
        ax.text(a, m + 1.5, f"{m:.0f}%", ha="center", fontsize=7.5)
    ax.set_xlabel("Age")
    ax.set_ylabel("Students (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    labs = [lab for lab, _, _ in USES]
    vals = [out["uses"][lab][1] for lab in labs]
    order = np.argsort(vals)
    ax.barh(range(len(labs)), [vals[i] for i in order], color=[SHADES[5] if labs[i] == wl else ACCENT for i in order], height=0.6)
    ax.set_yticks(range(len(labs)), [labs[i].replace("To ", "").capitalize() for i in order], fontsize=7.5)
    for j, i in enumerate(order):
        ax.text(vals[i] + 1, j, f"{vals[i]:.0f}%", va="center", fontsize=7.5)
    ax.set_xlabel(f"Students who use AI at least once a month ({len(us)}) who tick the use (%)")
    ax.set_xlim(0, 80)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    vl = [lab for lab, _, _ in VIEWS]
    x = np.arange(len(vl))
    ax.bar(x - 0.2, [out["views"][lab][4] for lab in vl], width=0.4, color=SHADES[2], label="AI does not write their texts")
    ax.bar(x + 0.2, [out["views"][lab][5] for lab in vl], width=0.4, color=SHADES[5], label="AI writes their texts")
    short = ["Think less", "Explains better\nthan textbook", "Learn more", "Too many\nmistakes", "Would not want\nteacher to know"]
    ax.set_xticks(x, short, fontsize=7.5)
    ax.set_ylabel("Agree (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    x = np.arange(len(VIEWS))
    cols = [SHADES[1], SHADES[3], SHADES[5]]
    labs = ["Monthly, not weekly", "Weekly, not daily", "Daily or almost"]
    for j, fr in enumerate(FREQ[2:]):
        n_, v = out["views_freq"][fr]
        ax.bar(x + (j - 1) * 0.26, v, width=0.26, color=cols[j], label=f"{labs[j]} ({n_})")
    ax.set_xticks(x, short, fontsize=7.5)
    ax.set_ylabel("Agree (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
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
