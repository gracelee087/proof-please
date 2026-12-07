"""Made-up data of the chest picture test (s-r14). Every picture, doctor and number is invented for the game Proof, Please!

12,000 chest pictures with known answers. Each picture was read once by the AI, once by a doctor alone and once by another
doctor with the AI's answer on the screen. Which doctor read a picture in which way was decided by lot.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
N_NORMAL = 8300
#            kind: (pictures, missed by the AI, missed by doctors alone, missed by doctors with the AI)
COMMON = {"Patchy shadow in the lung": (1300, 78, 91, 64), "Fluid around the lung": (820, 41, 52, 38),
          "Enlarged heart shadow": (760, 30, 49, 33), "Collapsed part of a lung": (520, 55, 46, 35)}
RARE = {"Small round spot behind the heart": (44, 14, 6, 4), "Air under the diaphragm": (38, 3, 2, 1),
        "Widened middle of the chest": (34, 5, 3, 2), "Broken rib at the back": (36, 11, 5, 3),
        "Small air pocket at the lung tip": (32, 6, 3, 2), "Tube in the wrong place": (30, 2, 1, 1),
        "Spot in a bone": (26, 12, 3, 2), "Swallowed object": (22, 1, 0, 0), "Air in the chest wall": (20, 4, 2, 1),
        "Thin line of fluid at the lung base": (18, 5, 2, 2)}
FALSE = {"ai": 712, "alone": 623, "with": 544}
ORDINARY = {"normal": 0.80, "Patchy shadow in the lung": 0.08, "Fluid around the lung": 0.05, "Enlarged heart shadow": 0.045,
            "Collapsed part of a lung": 0.02, "rare": 0.005}
OPINION = {"Use the AI as a second reader next to the doctor": 19, "Let the AI sort out normal pictures, with a doctor reading the rest": 2,
           "Do not use the AI": 4, "No opinion": 1}
FOLLOWED = 41
TIME = {"alone": 96.0, "with": 85.0}
EXPERIENCE = [("In training", 8, 1.45, 1.20), ("5 to 15 years", 11, 1.0, 1.0), ("More than 15 years", 7, 0.7, 0.88)]
YEARS = [2019, 2020, 2021, 2022]


def pick(rng, idx, k, w):
    idx = np.asarray(idx)
    w = np.asarray(w, dtype=float)
    return set(idx[rng.choice(len(idx), k, replace=False, p=w / w.sum())].tolist()) if k else set()


def make():
    rng = np.random.default_rng(2024 + 14)
    kinds = ["normal"] * N_NORMAL
    for k, v in {**COMMON, **RARE}.items():
        kinds += [k] * v[0]
    kinds = np.array(kinds)
    rng.shuffle(kinds)
    n = len(kinds)
    assert n == 12000
    diff = rng.lognormal(0, 0.7, n)
    year = rng.choice(YEARS, n, p=[.24, .25, .26, .25])
    age = np.clip(rng.normal(61, 17, n), 18, 98).astype(int)

    # doctors: 26, balanced by lot; each picture is read alone by one doctor and with the AI by another
    docs = []
    for label, k, weak, slow in EXPERIENCE:
        for _ in range(k):
            docs.append({"exp": label, "weak": weak * float(np.exp(rng.normal(0, 0.12))), "slow": slow * float(np.exp(rng.normal(0, 0.08)))})
    order = rng.permutation(n)
    alone_doc = np.empty(n, dtype=int)
    with_doc = np.empty(n, dtype=int)
    perm = rng.permutation(len(docs))
    for j, i in enumerate(order):
        alone_doc[i] = perm[j % len(docs)]
        with_doc[i] = perm[(j + 7) % len(docs)]
    weak = np.array([d["weak"] for d in docs])

    ai_wrong = np.zeros(n, bool)
    alone_wrong = np.zeros(n, bool)
    with_wrong = np.zeros(n, bool)
    for k, (cnt, m_ai, m_alone, m_with) in {**COMMON, **RARE}.items():
        idx = np.where(kinds == k)[0]
        a = pick(rng, idx, m_ai, diff[idx] ** 1.5)
        ai_wrong[list(a)] = True
        b = pick(rng, idx, m_alone, diff[idx] ** 1.5 * weak[alone_doc[idx]])
        alone_wrong[list(b)] = True
        c = pick(rng, idx, m_with, diff[idx] ** 1.2 * weak[with_doc[idx]] * (1 + 0.6 * ai_wrong[idx]) * (1 + 2 * alone_wrong[idx]))
        with_wrong[list(c)] = True
    followed_findings = int(np.sum(with_wrong & ai_wrong & ~alone_wrong))
    idx = np.where(kinds == "normal")[0]
    a = pick(rng, idx, FALSE["ai"], diff[idx])
    ai_wrong[list(a)] = True
    b = pick(rng, idx, FALSE["alone"], diff[idx] * weak[alone_doc[idx]])
    alone_wrong[list(b)] = True
    # false alarms with the AI: exactly enough of them follow a false alarm of the AI to make 41 followed mistakes in all
    f_fa = FOLLOWED - followed_findings
    pool = idx[ai_wrong[idx] & ~alone_wrong[idx]]
    c1 = pick(rng, pool, f_fa, diff[pool] * weak[with_doc[pool]])
    rest = np.setdiff1d(idx, pool)
    c2 = pick(rng, rest, FALSE["with"] - f_fa, diff[rest] * weak[with_doc[rest]] * (1 + 2 * alone_wrong[rest]))
    with_wrong[list(c1 | c2)] = True

    t_alone = np.array([docs[d]["slow"] for d in alone_doc]) * diff ** 0.25 * rng.lognormal(0, 0.35, n)
    t_with = np.array([docs[d]["slow"] for d in with_doc]) * diff ** 0.25 * rng.lognormal(0, 0.35, n)
    t_alone *= TIME["alone"] / t_alone.mean()
    t_with *= TIME["with"] / t_with.mean()
    pics = {"kind": kinds, "diff": diff, "year": year, "age": age, "alone_doc": alone_doc, "with_doc": with_doc, "ai_wrong": ai_wrong,
            "alone_wrong": alone_wrong, "with_wrong": with_wrong, "t_alone": t_alone, "t_with": t_with,
            "rank_alone": np.zeros(n, int), "rank_with": np.zeros(n, int)}
    # reading order of each doctor (both kinds of readings mixed in one list), to look at learning over time
    for d in range(len(docs)):
        mine = [(i, "alone") for i in np.where(alone_doc == d)[0]] + [(i, "with") for i in np.where(with_doc == d)[0]]
        for r, (i, how) in enumerate([mine[j] for j in rng.permutation(len(mine))]):
            pics[f"rank_{how}"][i] = r
    # the AI's score (0 to 100); the standard threshold is 50, so the score agrees with the AI's answers above
    score = np.zeros(n)
    finding = kinds != "normal"
    rare_m = np.isin(kinds, list(RARE))
    for i in range(n):
        if finding[i] and not ai_wrong[i]:
            score[i] = 50 + 49 * rng.beta(3, 1.5)
        elif finding[i]:
            score[i] = 49 * (rng.beta(1.2, 3.5) if rare_m[i] else rng.beta(2.5, 1.6))
        elif ai_wrong[i]:
            score[i] = 50 + 49 * rng.beta(1.2, 3)
        else:
            score[i] = 49 * rng.beta(1.1, 5)
    pics["score"] = score
    return pics, docs


def rate(wrong, sel):
    return 100 * np.sum(wrong & sel) / np.sum(sel)


def tables(p, docs):
    t, s = {}, {}
    n = len(p["kind"])
    normal = p["kind"] == "normal"
    common = np.isin(p["kind"], list(COMMON))
    rare = np.isin(p["kind"], list(RARE))

    rows = [["No finding (normal)", f"{normal.sum():,}", f"{100 * normal.mean():.1f}%", ""]]
    rows += [[k, f"{v[0]:,}", f"{100 * v[0] / n:.1f}%", "common"] for k, v in COMMON.items()]
    rows += [[k, f"{v[0]:,}", f"{100 * v[0] / n:.2f}%", "rare"] for k, v in RARE.items()]
    rows.append(["All pictures", f"{n:,}", "100%", ""])
    t["pictures"] = table("The 12,000 chest pictures by known answer.", ["Known answer", "Pictures", "Share", "Kind"], rows,
                          "Rare: seen in fewer than one in 500 chest pictures in the hospital's ordinary work. Rare findings were added to the test on purpose.",
                          widths=[50, 16, 16, 18])

    rows = []
    for label, k, _, _ in EXPERIENCE:
        ids = [i for i, d in enumerate(docs) if d["exp"] == label]
        ra = int(np.isin(p["alone_doc"], ids).sum())
        rw = int(np.isin(p["with_doc"], ids).sum())
        rows.append([label, k, f"{ra:,}", f"{rw:,}", f"{(ra + rw) / k:.0f}"])
    rows.append(["All doctors", len(docs), f"{n:,}", f"{n:,}", f"{2 * n / len(docs):.0f}"])
    t["doctors"] = table("The 26 doctors and their readings.", ["Experience in reading chest pictures", "Doctors", "Read alone", "Read with the AI",
                                                                 "Pictures per doctor"], rows, "", widths=[34, 12, 16, 20, 18])

    rows = []
    s["main"] = {}
    for label, sel in (("Common findings found", common), ("Rare findings found", rare)):
        r = [label, f"{sel.sum():,}"]
        for key in ("ai", "alone", "with"):
            w = p[f"{key}_wrong"] & sel
            r.append(f"{sel.sum() - w.sum():,} ({100 - rate(p[f'{key}_wrong'], sel):.0f}%)")
            s["main"][(label, key)] = int(w.sum())
        rows.append(r)
    r = ["False alarms in normal pictures", f"{normal.sum():,}"]
    for key in ("ai", "alone", "with"):
        r.append(f"{np.sum(p[f'{key}_wrong'] & normal):,} ({rate(p[f'{key}_wrong'], normal):.1f}%)")
    rows.append(r)
    mist = {key: 100 * p[f"{key}_wrong"].sum() / n for key in ("ai", "alone", "with")}
    rows.append(["Mistakes per 100 pictures", f"{n:,}", f"{mist['ai']:.1f}", f"{mist['alone']:.1f}", f"{mist['with']:.1f}"])
    rows.append(["Mean seconds per picture", "", "", f"{p['t_alone'].mean():.0f}", f"{p['t_with'].mean():.0f}"])
    t["main"] = table("Main results: the AI alone, doctors alone and doctors with the AI.", ["", "Pictures", "AI alone", "Doctors alone", "Doctors with the AI"],
                      rows, "Mistakes: findings missed plus false alarms. A finding counted as found if it was marked in the right place.",
                      widths=[32, 12, 18, 18, 20])
    s["mist"] = {k: round(v, 1) for k, v in mist.items()}
    s["fewer"] = round(100 * (1 - p["with_wrong"].sum() / p["alone_wrong"].sum()), 1)
    s["counts"] = {k: int(p[f"{k}_wrong"].sum()) for k in ("ai", "alone", "with")}
    brng = np.random.default_rng(14)
    red, dt, rare_gap = [], [], []
    lw_, ww_, aw_ = p["alone_wrong"].astype(int), p["with_wrong"].astype(int), p["ai_wrong"].astype(int)
    ridx = np.where(rare)[0]
    for _ in range(1000):
        b = brng.integers(0, n, n)
        red.append(100 * (1 - ww_[b].sum() / lw_[b].sum()))
        dt.append(p["t_alone"][b].mean() - p["t_with"][b].mean())
        rb = ridx[brng.integers(0, len(ridx), len(ridx))]
        rare_gap.append(100 * (aw_[rb].mean() - lw_[rb].mean()))
    s["ci_fewer"] = tuple(round(v) for v in np.percentile(red, [2.5, 97.5]))
    s["ci_time"] = tuple(round(v, 1) for v in np.percentile(dt, [2.5, 97.5]))
    s["ci_rare_gap"] = tuple(round(v) for v in np.percentile(rare_gap, [2.5, 97.5]))
    s["time_gap"] = round(p["t_alone"].mean() - p["t_with"].mean(), 1)

    rows = []
    for k, v in RARE.items():
        sel = p["kind"] == k
        rows.append([k, f"{v[0]}", *[f"{np.sum(p[f'{key}_wrong'] & sel)}" for key in ("ai", "alone", "with")]])
    rows.append(["All rare findings", f"{rare.sum()}", *[f"{np.sum(p[f'{key}_wrong'] & rare)} ({rate(p[f'{key}_wrong'], rare):.0f}%)" for key in ("ai", "alone", "with")]])
    t["rare"] = table("Rare findings missed, by kind.", ["Kind of rare finding", "Pictures", "Missed by the AI", "Missed by doctors alone",
                                                         "Missed by doctors with the AI"], rows, "", widths=[38, 12, 16, 17, 17])
    rows = []
    for k, v in COMMON.items():
        sel = p["kind"] == k
        rows.append([k, f"{v[0]:,}", *[f"{100 - rate(p[f'{key}_wrong'], sel):.1f}%" for key in ("ai", "alone", "with")]])
    t["common"] = table("Common findings found, by kind.", ["Kind of common finding", "Pictures", "AI alone", "Doctors alone", "Doctors with the AI"], rows, "",
                        widths=[36, 14, 16, 16, 18])

    # how doctors used the AI's answers
    aw, ww, lw = p["ai_wrong"], p["with_wrong"], p["alone_wrong"]
    rows = [["The AI was right", f"{np.sum(~aw):,}", f"{np.sum(~aw & ~ww):,}", f"{np.sum(~aw & ww):,}"],
            ["The AI was wrong", f"{np.sum(aw):,}", f"{np.sum(aw & ~ww):,}", f"{np.sum(aw & ww):,}"],
            ["  of these: the doctor alone had been right", f"{np.sum(aw & ~lw):,}", f"{np.sum(aw & ~lw & ~ww):,}", f"{np.sum(aw & ~lw & ww):,}"]]
    t["use"] = table("Readings with the AI: how often the doctor's answer was right when the AI was right or wrong.",
                     ["The AI's answer", "Pictures", "Doctor with the AI right", "Doctor with the AI wrong"], rows,
                     "The doctor alone is the other doctor who read the same picture without the AI.", widths=[44, 16, 20, 20])
    s["use"] = {"ai_right": int(np.sum(~aw)), "ai_right_doc_wrong": int(np.sum(~aw & ww)), "ai_wrong": int(np.sum(aw)),
                "ai_wrong_doc_right": int(np.sum(aw & ~ww)), "followed": int(np.sum(aw & ~lw & ww)), "pool": int(np.sum(aw & ~lw))}
    s["followed_by"] = {"rare": int(np.sum(aw & ~lw & ww & rare)), "common": int(np.sum(aw & ~lw & ww & common)),
                        "false alarm": int(np.sum(aw & ~lw & ww & normal))}
    s["saved"] = int(np.sum(lw & ~ww & ~aw))
    rows = []
    for label, sel in (("Common findings", common), ("Rare findings", rare), ("Normal pictures (false alarms)", normal)):
        rows.append([label, f"{np.sum(aw & lw & sel)}", f"{np.sum(aw & ~lw & sel)}", f"{np.sum(~aw & lw & sel)}", f"{np.sum((aw | lw) & sel):,}"])
    rows.append(["All pictures", f"{np.sum(aw & lw)}", f"{np.sum(aw & ~lw)}", f"{np.sum(~aw & lw)}", f"{np.sum(aw | lw):,}"])
    t["overlap"] = table("Did the AI and the doctors alone make the same mistakes?", ["Pictures", "Both wrong", "Only the AI wrong", "Only the doctor alone wrong",
                                                                                  "At least one wrong"], rows, "", widths=[32, 15, 17, 20, 16])
    s["overlap"] = (int(np.sum(aw & lw)), int(np.sum(aw & ~lw)), int(np.sum(~aw & lw)))

    rows, s["exp"] = [], []
    for label, k, _, _ in EXPERIENCE:
        ids = [i for i, d in enumerate(docs) if d["exp"] == label]
        sa, sw = np.isin(p["alone_doc"], ids), np.isin(p["with_doc"], ids)
        ma, mw = rate(lw, sa), rate(ww, sw)
        rows.append([label, f"{ma:.1f}", f"{mw:.1f}", f"{100 * (1 - mw / ma):.0f}%", f"{p['t_alone'][sa].mean():.0f}", f"{p['t_with'][sw].mean():.0f}"])
        s["exp"].append((label, round(ma, 1), round(mw, 1), round(100 * (1 - mw / ma)), round(p["t_alone"][sa].mean()), round(p["t_with"][sw].mean())))
    t["exp"] = table("Mistakes and time by the doctors' experience.", ["Experience", "Mistakes per 100, alone", "Mistakes per 100, with the AI",
                                                                       "Fewer mistakes", "Seconds alone", "Seconds with the AI"], rows, "",
                     widths=[24, 16, 18, 14, 14, 14])

    rows = []
    for half, lo, hi in (("First half of each doctor's readings", 0, 462), ("Second half of each doctor's readings", 462, 10 ** 6)):
        sa = (p["rank_alone"] >= lo) & (p["rank_alone"] < hi)
        sw = (p["rank_with"] >= lo) & (p["rank_with"] < hi)
        rows.append([half, f"{rate(lw, sa):.1f}", f"{rate(ww, sw):.1f}", f"{p['t_alone'][sa].mean():.0f}", f"{p['t_with'][sw].mean():.0f}"])
    for y in YEARS:
        sel = p["year"] == y
        rows.append([f"Pictures taken in {y}", f"{rate(lw, sel):.1f}", f"{rate(ww, sel):.1f}", f"{p['t_alone'][sel].mean():.0f}", f"{p['t_with'][sel].mean():.0f}"])
    old = p["age"] >= 70
    rows.append(["Patients aged 70 or more", f"{rate(lw, old):.1f}", f"{rate(ww, old):.1f}", f"{p['t_alone'][old].mean():.0f}", f"{p['t_with'][old].mean():.0f}"])
    rows.append(["Patients under 70", f"{rate(lw, ~old):.1f}", f"{rate(ww, ~old):.1f}", f"{p['t_alone'][~old].mean():.0f}", f"{p['t_with'][~old].mean():.0f}"])
    t["checks"] = table("Mistakes per 100 pictures and seconds per picture in parts of the test.",
                        ["Part", "Mistakes, alone", "Mistakes, with the AI", "Seconds, alone", "Seconds, with the AI"], rows, "",
                        widths=[40, 15, 17, 14, 14])
    s["old"] = int(old.sum())

    # ordinary work: the same rates of each kind, with the shares of ordinary work
    rows, s["ordinary"] = [], {}
    for key, name in (("ai", "AI alone"), ("alone", "Doctors alone"), ("with", "Doctors with the AI")):
        w = p[f"{key}_wrong"]
        mc = sum(ORDINARY[k] * rate(w, p["kind"] == k) * 10 for k in COMMON)
        mr = ORDINARY["rare"] * sum(RARE[k][0] * rate(w, p["kind"] == k) for k in RARE) / sum(v[0] for v in RARE.values()) * 10
        fa = ORDINARY["normal"] * rate(w, normal) * 10
        rows.append([name, f"{mc:.1f}", f"{mr:.2f}", f"{fa:.1f}", f"{mc + mr + fa:.1f}", f"{mr * 50:.0f}"])
        s["ordinary"][key] = (round(mc, 1), round(mr, 2), round(fa, 1), round(mc + mr + fa, 1))
    t["ordinary"] = table("Mistakes per 1,000 pictures that the test's rates would give in ordinary work.",
                          ["Reader", "Common findings missed", "Rare findings missed", "False alarms", "All mistakes",
                           "Rare findings missed per 50,000 pictures"], rows,
                          "Shares in ordinary work, from the hospital's reports of 2022: 80% normal, 19.5% with one of the four common findings, 0.5% with one of the ten rare findings.",
                          widths=[22, 16, 15, 14, 14, 19])

    rows, s["thr"] = [], []
    for thr in (50, 40, 30, 20):
        found = p["score"] >= thr
        mc = int(np.sum(common & ~found))
        mr = int(np.sum(rare & ~found))
        fa = int(np.sum(normal & found))
        rows.append([f"{thr}" + (" (standard)" if thr == 50 else ""), f"{mc}", f"{mr} ({100 * mr / rare.sum():.0f}%)", f"{fa:,}", f"{100 * (mc + mr + fa) / n:.1f}"])
        s["thr"].append((thr, mc, mr, fa, round(100 * (mc + mr + fa) / n, 1)))
    t["thr"] = table("The AI alone with lower thresholds for showing a finding.", ["Threshold", "Common findings missed", "Rare findings missed",
                                                                                 "False alarms", "Mistakes per 100"], rows,
                     "The AI shows a finding if its score is at or above the threshold.", widths=[20, 20, 22, 18, 20])

    rows = []
    for label, sel in (("Normal pictures", normal), ("Common findings", common), ("Rare findings", rare)):
        rows.append([label, f"{p['t_alone'][sel].mean():.0f}", f"{p['t_with'][sel].mean():.0f}", f"{p['t_alone'][sel].mean() - p['t_with'][sel].mean():.0f}"])
    t["times"] = table("Mean seconds per picture by known answer.", ["Known answer", "Alone", "With the AI", "Seconds saved"], rows, "", widths=[40, 20, 20, 20])

    rows = [[k, f"{v}"] for k, v in OPINION.items()]
    assert sum(OPINION.values()) == len(docs)
    t["opinion"] = table("What the 26 doctors said after the test about the use of the AI in ordinary work.", ["Answer", "Doctors"], rows,
                         "Asked in a short questionnaire after the last session, before the doctors saw any results.", widths=[80, 20])

    rows, s["docs"] = [], []
    better = 0
    for i, d in enumerate(docs):
        sa, sw = p["alone_doc"] == i, p["with_doc"] == i
        ma, mw = rate(lw, sa), rate(ww, sw)
        better += mw < ma
        rows.append([f"D{i + 1:02d}", d["exp"], f"{sa.sum() + sw.sum()}", f"{ma:.1f}", f"{mw:.1f}", f"{p['t_alone'][sa].mean():.0f}", f"{p['t_with'][sw].mean():.0f}"])
        s["docs"].append((ma, mw))
    t["perdoc"] = table("Results of each of the 26 doctors.", ["Doctor", "Experience", "Pictures", "Mistakes per 100, alone", "Mistakes per 100, with the AI",
                                                               "Seconds alone", "Seconds with the AI"], rows,
                        "Doctors are sorted by experience and numbered by lot within each group; the numbers do not follow any list of staff.", small=True, widths=[9, 20, 11, 16, 18, 13, 13])
    s["better"] = int(better)
    ma = [m[0] for m in s["docs"]]
    mw = [m[1] for m in s["docs"]]
    s["doc_range"] = (round(min(ma), 1), round(max(ma), 1), round(min(mw), 1), round(max(mw), 1))
    return t, s


def figures(p, s):
    common = np.isin(p["kind"], list(COMMON))
    rare = np.isin(p["kind"], list(RARE))
    normal = p["kind"] == "normal"
    fig, axes = plt.subplots(1, 3, figsize=(6.4, 2.4))
    labels = ["AI alone", "Doctors\nalone", "Doctors\nwith AI"]
    colors = [SHADES[5], SHADES[2], SHADES[0]]
    for ax, (title, sel, found) in zip(axes, (("Common findings found", common, True), ("Rare findings found", rare, True),
                                              ("False alarms per 100\nnormal pictures", normal, False))):
        vals = [100 - rate(p[f"{k}_wrong"], sel) if found else rate(p[f"{k}_wrong"], sel) for k in ("ai", "alone", "with")]
        ax.bar(range(3), vals, color=colors, width=0.6)
        for i, v in enumerate(vals):
            ax.text(i, v + (0.5 if not found else 0.6), f"{v:.0f}" if found else f"{v:.1f}", ha="center", fontsize=7.5)
        ax.set_xticks(range(3), labels, fontsize=7)
        ax.set_title(title, fontsize=8)
        if found:
            ax.set_ylim(70, 100)
        else:
            ax.set_ylim(0, 11)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    names = list(RARE)
    y = np.arange(len(names))
    for k, (key, label, color) in enumerate((("ai", "AI alone", SHADES[5]), ("alone", "Doctors alone", SHADES[2]), ("with", "Doctors with AI", SHADES[0]))):
        vals = [100 * np.sum(p[f"{key}_wrong"] & (p["kind"] == nm)) / RARE[nm][0] for nm in names]
        ax.barh(y + (k - 1) * 0.27, vals, height=0.27, color=color, label=label)
    ax.set_yticks(y, names, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("Rare findings missed (per cent of each kind)")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    ma = [m[0] for m in s["docs"]]
    mw = [m[1] for m in s["docs"]]
    ax.scatter(ma, mw, color=ACCENT, s=18)
    lim = (0, max(ma + mw) * 1.1)
    ax.plot(lim, lim, color=DARK, lw=0.8, ls="--")
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    ax.set_xlabel("Mistakes per 100 pictures, alone")
    ax.set_ylabel("Mistakes per 100 pictures,\nwith the AI")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.3))
    bins = np.arange(0, 300, 10)
    ax.hist(p["t_alone"], bins=bins, color=SHADES[2], alpha=0.9, label="Alone")
    ax.hist(p["t_with"], bins=bins, color=ACCENT, alpha=0.55, label="With the AI")
    ax.set_xlabel("Seconds per picture")
    ax.set_ylabel("Readings")
    ax.legend(fontsize=7.5, frameon=False)
    save_figure(fig, HERE, "fig4.png")


def figure_ordinary(s):
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    names = ["AI alone", "Doctors alone", "Doctors with the AI"]
    keys = ["ai", "alone", "with"]
    left = np.zeros(3)
    for j, (label, color) in enumerate((("Common findings missed", SHADES[0]), ("Rare findings missed", DARK), ("False alarms", SHADES[2]))):
        vals = np.array([s["ordinary"][k][j] for k in keys])
        ax.barh(range(3), vals, left=left, color=color, height=0.55, label=label)
        left += vals
    for i, v in enumerate(left):
        ax.text(v + 0.5, i, f"{v:.1f}", va="center", fontsize=7.5)
    ax.set_yticks(range(3), names)
    ax.invert_yaxis()
    ax.set_xlabel("Mistakes per 1,000 pictures in ordinary work (estimated)")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig5.png")


def main():
    p, docs = make()
    t, s = tables(p, docs)
    save_tables(HERE, t)
    figures(p, s)
    figure_ordinary(s)
    return t, s


if __name__ == "__main__":
    t, s = main()
    for name, x in t.items():
        print(f"\n== {name}: {x['caption']}")
        print(" | ".join(x["header"]))
        for row in x["rows"]:
            print(" | ".join(str(c) for c in row))
        print("note:", x["note"])
    print({k: v for k, v in s.items() if k != "docs"})
