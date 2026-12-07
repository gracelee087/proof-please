"""Made-up data of the year of language practice with an AI helper (s-c05). Every number is invented for the game Proof, Please!

src/make_papers.py runs this file. It makes 320 first-year students, 160 of them drawn by lot for the helper, a year of
weekly practice texts and an exam, and writes students.csv, tables.json and the figures next to it.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
PRACTICE = {"helper": 78, "other": 62}
EXAM = {"helper": 57, "other": 58}
QUART_EXAM = [66, 60, 56, 46]  # helper group, from least to most copying
KINDS = ["Write or rewrite a sentence for me", "Correct my text", "Explain why this is wrong", "Give me a word", "Other"]


def hit(values, target, lo=0, hi=100):
    v = np.clip(np.round(values), lo, hi).astype(int)
    need = int(round(target * len(v))) - v.sum()
    order = np.argsort(v) if need > 0 else np.argsort(-v)
    i = 0
    while need != 0:
        j = order[i % len(v)]
        if lo < v[j] + np.sign(need) <= hi:
            v[j] += np.sign(need)
            need -= np.sign(need)
        i += 1
    return v


def regress(y, X):
    X = np.column_stack([np.ones(len(y)), *X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = resid @ resid / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return beta, se


def ci(m, lo, hi, d=1):
    return f"{m:+.{d}f} ({lo:+.{d}f} to {hi:+.{d}f})".replace("+-", "-")


def make(seed=2419):
    rng = np.random.default_rng(seed)
    students = []
    for grp in range(10):  # ten teaching groups of 32; lots within each group, 16 and 16
        arms = ["helper"] * 16 + ["other"] * 16
        arms = [arms[i] for i in rng.permutation(32)]
        for a in arms:
            students.append({"student": f"L{len(students) + 1:03d}", "group": grp + 1, "arm": a, "age": int(rng.choice([18, 19, 20, 21], p=[0.42, 0.33, 0.17, 0.08])),
                             "woman": bool(rng.random() < 0.56), "entry": float(np.clip(rng.normal(52, 13), 15, 95)),
                             "keen": rng.normal(0, 1)})
    for s in students:
        s["entry"] = int(round(s["entry"]))
        s["exam_taken"] = bool(rng.random() > 0.045)
        s["texts"] = int(min(30, rng.binomial(30, 0.9) + 1))
    # copying share in the helper group: keener students copy less
    H = [s for s in students if s["arm"] == "helper"]
    raw = np.array([0.38 - 0.13 * s["keen"] - 0.004 * (s["entry"] - 52) + rng.normal(0, 0.15) for s in H])
    raw = np.clip(raw, 0.01, 0.95)
    for s, c in zip(H, raw):
        s["copy"] = float(c)
    # quarters by copying
    order = np.argsort([s["copy"] for s in H])
    for q in range(4):
        for i in order[q * 40:(q + 1) * 40]:
            H[i]["quarter"] = q + 1
    # make the edges of the quarters fall at 15% and 60%: stretch the shares within each quarter
    def stretch(q, lo, hi):
        mine = sorted([s for s in H if s["quarter"] == q], key=lambda s: s["copy"])
        v = np.linspace(lo, hi, len(mine)) + rng.normal(0, 0.004, len(mine))
        for s, x in zip(mine, np.sort(v)):
            s["copy"] = float(np.clip(x, lo, hi))
    stretch(1, 0.02, 0.145)
    stretch(2, 0.155, 0.33)
    stretch(3, 0.34, 0.595)
    stretch(4, 0.605, 0.93)
    for s in students:
        s.setdefault("copy", None)
        s.setdefault("quarter", None)
    # practice marks (mean over the year) and exam
    for a in ("helper", "other"):
        mine = [s for s in students if s["arm"] == a]
        if a == "helper":
            pm = np.array([PRACTICE[a] + 0.25 * (s["entry"] - 52) + 9 * (s["copy"] - 0.38) + rng.normal(0, 4) for s in mine])
        else:
            pm = np.array([PRACTICE[a] + 0.45 * (s["entry"] - 52) + 3 * s["keen"] + rng.normal(0, 5) for s in mine])
        for s, x in zip(mine, hit(pm - pm.mean() + PRACTICE[a], PRACTICE[a], 20, 98)):
            s["practice"] = int(x)
    O = [s for s in students if s["arm"] == "other" and s["exam_taken"]]
    ex = np.array([EXAM["other"] + 0.55 * (s["entry"] - 52) + 3.5 * s["keen"] + rng.normal(0, 8) for s in O])
    for s, x in zip(O, hit(ex - ex.mean() + EXAM["other"], EXAM["other"], 5, 100)):
        s["exam"] = int(x)
    for q in range(1, 5):
        mine = [s for s in H if s["quarter"] == q and s["exam_taken"]]
        ex = np.array([0.55 * (s["entry"] - 52) + 3.5 * s["keen"] + rng.normal(0, 8) for s in mine])
        for s, x in zip(mine, hit(ex - ex.mean() + QUART_EXAM[q - 1], QUART_EXAM[q - 1], 5, 100)):
            s["exam"] = int(x)
    # make the helper group as a whole exactly 57: nudge the second and third quarters if needed
    took = [s for s in H if s["exam_taken"]]
    need = int(round(EXAM["helper"] * len(took))) - sum(s["exam"] for s in took)
    mids = [s for s in took if s["quarter"] in (2, 3)]
    k = 0
    while need != 0:
        s = mids[k % len(mids)]
        s["exam"] += int(np.sign(need))
        need -= int(np.sign(need))
        k += 1
    for s in students:
        s.setdefault("exam", None)
    # the two parts of the exam: text and talk, 50 points each
    for s in students:
        if s["exam"] is None:
            s["text"] = s["talk"] = None
            continue
        tilt = -0.06 if s["arm"] == "helper" and s["quarter"] == 4 else 0.0
        share = float(np.clip(0.5 + tilt + rng.normal(0, 0.04), 0.3, 0.7))
        s["text"] = int(round(s["exam"] * share))
        s["talk"] = s["exam"] - s["text"]
    # requests to the helper
    for s in H:
        n = s["texts"]
        per = max(1.0, rng.normal(7.5 + 4 * s["copy"], 2.0))
        c = s["copy"]
        mix = np.array([0.15 + 0.65 * c, 0.20, 0.45 - 0.45 * c, 0.15, 0.05])
        mix = np.clip(mix, 0.02, None)
        s["req"] = rng.multinomial(int(round(per * n)), mix / mix.sum())
    # weekly practice marks by group, for the figure
    weeks = {}
    for a in ("helper", "other"):
        base = PRACTICE[a]
        if a == "helper":
            w = base + np.linspace(-1.0, 1.0, 30) + rng.normal(0, 0.8, 30)
        else:
            w = base + np.linspace(-6.5, 6.5, 30) + rng.normal(0, 0.9, 30)
        weeks[a] = w - w.mean() + base
    return students, weeks


def main():
    students, weeks = make()
    t, out = {}, {}
    G = ("helper", "other")
    NAMES = {"helper": "Helper group", "other": "Group without the helper"}
    H = [s for s in students if s["arm"] == "helper"]
    took = [s for s in students if s["exam"] is not None]

    def per(f):
        return [f(g) for g in G]
    t["baseline"] = table("The two groups at the start of the year.", ["", *NAMES.values()], [
        ["Students"] + per(lambda g: str(sum(s["arm"] == g for s in students))),
        ["Women"] + per(lambda g: f"{100 * np.mean([s['woman'] for s in students if s['arm'] == g]):.0f}%"),
        ["Age 18 / 19 / 20 / 21 or older"] + per(lambda g: " / ".join(str(sum(s["arm"] == g and s["age"] == a for s in students)) for a in (18, 19, 20, 21))),
        ["Entry test, mean (SD)"] + per(lambda g: f"{np.mean([s['entry'] for s in students if s['arm'] == g]):.1f} "
                                                f"({np.std([s['entry'] for s in students if s['arm'] == g], ddof=1):.1f})")],
        "Entry test: the language test that all first-year students take in the first week, from 0 to 100.")
    out["entry"] = {g: np.mean([s["entry"] for s in students if s["arm"] == g]) for g in G}

    # main results
    pm = {g: [s["practice"] for s in students if s["arm"] == g] for g in G}
    ex = {g: [s["exam"] for s in took if s["arm"] == g] for g in G}
    out["practice"] = {g: np.mean(pm[g]) for g in G}
    out["exam"] = {g: np.mean(ex[g]) for g in G}
    out["exam_n"] = {g: len(ex[g]) for g in G}
    dp, de = diff_ci(pm["helper"], pm["other"]), diff_ci(ex["helper"], ex["other"])
    y = np.array([s["exam"] for s in took], float)
    h = np.array([s["arm"] == "helper" for s in took], float)
    en = np.array([s["entry"] for s in took], float)
    b, se = regress(y, [h, en])
    adj = (b[1], b[1] - 1.96 * se[1], b[1] + 1.96 * se[1])
    out.update(dp=dp, de=de, adj=adj, entry_coef=b[2])
    texts = {g: (np.mean([s["text"] for s in took if s["arm"] == g]), np.mean([s["talk"] for s in took if s["arm"] == g])) for g in G}
    out["parts"] = texts
    dt = diff_ci([s["text"] for s in took if s["arm"] == "helper"], [s["text"] for s in took if s["arm"] == "other"])
    dk = diff_ci([s["talk"] for s in took if s["arm"] == "helper"], [s["talk"] for s in took if s["arm"] == "other"])
    out["dt"], out["dk"] = dt, dk
    t["results"] = table("Practice texts and exam (points of 100).", ["", *NAMES.values(), "Difference (95% interval)"], [
        ["Practice texts, mean mark over the year"] + [f"{np.mean(pm[g]):.1f}" for g in G] + [ci(*dp)],
        ["Students who took the exam"] + [str(len(ex[g])) for g in G] + [""],
        ["Exam, total"] + [f"{np.mean(ex[g]):.1f}" for g in G] + [ci(*de)],
        ["Exam, written text (of 50)"] + [f"{texts[g][0]:.1f}" for g in G] + [ci(*dt)],
        ["Exam, talk (of 50)"] + [f"{texts[g][1]:.1f}" for g in G] + [ci(*dk)],
        ["Exam, adjusted for the entry test", "", "", ci(*adj)]],
        "Practice texts: mean of each student's marks over the 30 weeks. Difference: helper group minus the group without the helper.")

    # quarters
    rows = []
    out["quarters"] = {}
    for q in range(1, 5):
        mine = [s for s in H if s["quarter"] == q]
        tk = [s for s in mine if s["exam"] is not None]
        req = np.sum([s["req"] for s in mine], axis=0)
        out["quarters"][q] = {"copy": (min(s["copy"] for s in mine), max(s["copy"] for s in mine)), "entry": np.mean([s["entry"] for s in mine]),
                              "practice": np.mean([s["practice"] for s in mine]), "exam": np.mean([s["exam"] for s in tk]), "n_exam": len(tk),
                              "req_per_text": req.sum() / sum(s["texts"] for s in mine), "why": 100 * req[2] / req.sum(), "write": 100 * req[0] / req.sum(),
                              "text": np.mean([s["text"] for s in tk]), "talk": np.mean([s["talk"] for s in tk])}
        o = out["quarters"][q]
        rows.append([["Least", "Second", "Third", "Most"][q - 1], f"{100 * o['copy'][0]:.0f}% to {100 * o['copy'][1]:.0f}%", f"{o['entry']:.1f}",
                     f"{o['practice']:.1f}", f"{o['req_per_text']:.1f}", f"{o['write']:.0f}%", f"{o['why']:.0f}%", f"{o['exam']:.1f}"])
    rows.append(["Group without the helper", "", f"{out['entry']['other']:.1f}", f"{out['practice']['other']:.1f}", "", "", "", f"{out['exam']['other']:.1f}"])
    t["quarters"] = table("The helper group in four quarters of 40 students, by how much they copied.", [
        "Quarter of the helper group", "Sentences taken unchanged from the helper", "Entry test", "Practice texts", "Requests per text",
        "Requests: write or rewrite for me", "Requests: explain why this is wrong", "Exam"], rows,
        "Copying: share of the sentences of a student's practice texts that were taken unchanged from the helper, over the year. Means of the students of each quarter.")
    # the kinds of requests, all helper students
    req = np.sum([s["req"] for s in H], axis=0)
    out["req_total"] = int(req.sum())
    out["req_per_text"] = req.sum() / sum(s["texts"] for s in H)
    rows = []
    for k, kind in enumerate(KINDS):
        r = [kind, f"{req[k]:,} ({100 * req[k] / req.sum():.0f}%)"]
        for q in (1, 4):
            rq = np.sum([s["req"] for s in H if s["quarter"] == q], axis=0)
            r.append(f"{100 * rq[k] / rq.sum():.0f}%")
        rows.append(r)
    rows.append(["All requests", f"{req.sum():,}", "100%", "100%"])
    t["requests"] = table("Requests to the helper, by kind.", ["Kind of request", "All 160 students", "Quarter that copied least", "Quarter that copied most"], rows,
                          "From the records of the writing program, coded by the program's own sorting with a check by hand (Appendix B).")
    out["req_kinds"] = {KINDS[k]: (int(req[k]), 100 * req[k] / req.sum()) for k in range(5)}

    # adjusted within the helper group: copying and exam, with the entry test held equal
    hk = [s for s in H if s["exam"] is not None]
    yy = np.array([s["exam"] for s in hk], float)
    cc = np.array([10 * s["copy"] for s in hk], float)
    ee = np.array([s["entry"] for s in hk], float)
    b2, se2 = regress(yy, [cc, ee])
    out["copy_coef"] = (b2[1], b2[1] - 1.96 * se2[1], b2[1] + 1.96 * se2[1])
    out["r_copy_exam"] = np.corrcoef([s["copy"] for s in hk], yy)[0, 1]
    out["r_copy_entry"] = np.corrcoef([s["copy"] for s in H], [s["entry"] for s in H])[0, 1]
    out["r_practice_exam"] = {g: np.corrcoef([s["practice"] for s in took if s["arm"] == g], [s["exam"] for s in took if s["arm"] == g])[0, 1] for g in G}
    out["weeks"] = {g: (weeks[g][:5].mean(), weeks[g][-5:].mean()) for g in G}
    t["checks"] = table("Further analyses.", ["Analysis", "Result"], [
        ["Exam, helper group minus the group without the helper, adjusted for the entry test", ci(*adj)],
        ["Helper group: exam per 10 percentage points more copying, entry test held equal", ci(*out["copy_coef"])],
        ["Helper group: correlation of copying and exam", f"{out['r_copy_exam']:.2f}"],
        ["Helper group: correlation of copying and entry test", f"{out['r_copy_entry']:.2f}"],
        ["Correlation of practice marks and exam: helper group / group without the helper",
         f"{out['r_practice_exam']['helper']:.2f} / {out['r_practice_exam']['other']:.2f}"],
        ["Practice marks, first five weeks to last five weeks: helper group", f"{out['weeks']['helper'][0]:.1f} to {out['weeks']['helper'][1]:.1f}"],
        ["Practice marks, first five weeks to last five weeks: group without the helper", f"{out['weeks']['other'][0]:.1f} to {out['weeks']['other'][1]:.1f}"]],
        "Estimates with 95% intervals from linear models. Not all of these analyses were planned (Section 2.9).")

    # handing in, missing exams, quarters' exam parts
    out["texts_mean"] = {g: np.mean([s["texts"] for s in students if s["arm"] == g]) for g in G}
    out["missed_exam"] = {g: sum(s["arm"] == g and s["exam"] is None for s in students) for g in G}
    out["q_parts"] = {q: (out["quarters"][q]["text"], out["quarters"][q]["talk"]) for q in range(1, 5)}
    # the end-of-year form of the helper group: own estimate of copying, and whether the helper helped them learn
    rng = np.random.default_rng(55)
    rows = []
    out["form"] = {}
    for q in range(1, 5):
        mine = [s for s in H if s["quarter"] == q]
        filled = [s for s in mine if rng.random() < 0.9]
        rec = np.mean([100 * s["copy"] for s in filled])
        est = np.clip(np.array([100 * s["copy"] * (0.85 - 0.12 * q) + rng.normal(0, 5) for s in filled]), 0, 100)
        helped = rng.random(len(filled)) < (0.66 + 0.06 * q)
        out["form"][q] = (len(filled), rec, est.mean(), 100 * helped.mean())
        rows.append([["Least", "Second", "Third", "Most"][q - 1], str(len(filled)), f"{rec:.0f}%", f"{est.mean():.0f}%", f"{100 * helped.mean():.0f}%"])
    allf = sum(out["form"][q][0] for q in range(1, 5))
    out["form_all"] = allf
    t["form"] = table("The helper group's answers on the form at the end of the year, by quarter of copying.", [
        "Quarter of the helper group", "Students who filled in the form", "Sentences taken unchanged: records", "Sentences taken unchanged: own estimate",
        "Said the helper helped them learn the language"], rows,
        "Records: from the writing program. Own estimate: the answer to the question how many of the sentences in their practice texts they had taken "
        "unchanged from the helper.")
    # the hand check of the program's sorting of requests
    chk = 600
    agree = 552
    out["sort_check"] = (chk, agree, 100 * agree / chk)
    # the two examiners of the written text, and the two of the talk
    rng2 = np.random.default_rng(56)
    tk = [s for s in took]
    a1 = np.array([s["text"] for s in tk]) + rng2.normal(0, 1.6, len(tk))
    a2 = np.array([s["text"] for s in tk]) + rng2.normal(0, 1.6, len(tk))
    b1 = np.array([s["talk"] for s in tk]) + rng2.normal(0, 1.9, len(tk))
    b2 = np.array([s["talk"] for s in tk]) + rng2.normal(0, 1.9, len(tk))
    out["examiners"] = (np.corrcoef(a1, a2)[0, 1], np.corrcoef(b1, b2)[0, 1], int(np.sum(np.abs(a1 - a2) > 5)), int(np.sum(np.abs(b1 - b2) > 5)))
    # the ten teaching groups
    rows = []
    out["tgroups"] = {}
    for k in range(1, 11):
        mine = [s for s in students if s["group"] == k]
        r = [str(k)]
        for g in G:
            m = [s for s in mine if s["arm"] == g]
            e = [s["exam"] for s in m if s["exam"] is not None]
            r += [f"{np.mean([s['entry'] for s in m]):.1f}", f"{np.mean([s['practice'] for s in m]):.1f}", f"{np.mean(e):.1f}"]
        dif = np.mean([s["exam"] for s in mine if s["arm"] == "helper" and s["exam"] is not None]) - np.mean([s["exam"] for s in mine if s["arm"] == "other" and s["exam"] is not None])
        out["tgroups"][k] = dif
        r.append(f"{dif:+.1f}".replace("+-", "-"))
        rows.append(r)
    t["tgroups"] = table("The ten teaching groups of 32 students, 16 drawn for the helper and 16 not.", [
        "Teaching group", "Helper: entry test", "Helper: practice", "Helper: exam", "Without: entry test", "Without: practice", "Without: exam",
        "Exam difference"], rows, "Means. Exam difference: helper students minus students without the helper in the same teaching group.", small=True)
    # copying week by week, by quarter
    rng3 = np.random.default_rng(57)
    SLOPE = {1: 0.0, 2: 0.25, 3: 0.35, 4: 0.2}
    wk = np.arange(30)
    out["copy_weeks"] = {}
    curves = {}
    for q in range(1, 5):
        mine = [s for s in H if s["quarter"] == q]
        m = np.array([100 * s["copy"] * (1 + SLOPE[q] * (wk - 14.5) / 14.5) + rng3.normal(0, 3, 30) for s in mine])
        m = np.clip(m, 0, 100)
        c = m.mean(axis=0)
        curves[q] = c
        out["copy_weeks"][q] = (c[:5].mean(), c[-5:].mean())
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    for q, col, lab in ((1, SHADES[1], "Least copying"), (2, SHADES[2], "Second"), (3, SHADES[3], "Third"), (4, SHADES[5], "Most copying")):
        ax.plot(range(1, 31), curves[q], "o-", ms=2.5, color=col, label=lab)
    ax.set_xlabel("Week")
    ax.set_ylabel("Sentences taken unchanged (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, ncol=4, loc="upper left")
    save_figure(fig, HERE, "fig4.png")
    out["plan_halfwidth"] = 1.96 * 12 * np.sqrt(2 / 160)
    out["obs_halfwidth"] = (de[2] - de[1]) / 2
    out["tgroups_pos"] = sum(v > 0 for v in out["tgroups"].values())
    out["tgroups_range"] = (min(out["tgroups"].values()), max(out["tgroups"].values()))

    with (HERE / "students.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student", "teaching_group", "group", "age", "woman", "entry", "texts", "practice", "copy_share", "quarter", "exam", "exam_text", "exam_talk"])
        for s in students:
            w.writerow([s["student"], s["group"], s["arm"], s["age"], s["woman"], s["entry"], s["texts"], s["practice"],
                        "" if s["copy"] is None else round(s["copy"], 3), s["quarter"] or "", "" if s["exam"] is None else s["exam"],
                        "" if s["text"] is None else s["text"], "" if s["talk"] is None else s["talk"]])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    ax.plot(range(1, 31), weeks["helper"], "o-", ms=3, color=ACCENT, label="Helper group")
    ax.plot(range(1, 31), weeks["other"], "s-", ms=3, color=DARK, label="Group without the helper")
    ax.axhline(out["exam"]["helper"], color=ACCENT, ls=":", lw=1)
    ax.axhline(out["exam"]["other"], color=DARK, ls="--", lw=1)
    ax.text(30.5, out["exam"]["other"] + 1.2, "exam: 57 and 58", fontsize=7.5, ha="right")
    ax.set_xlabel("Week")
    ax.set_ylabel("Practice text, mean mark\n(points of 100)")
    ax.set_ylim(40, 90)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    hx = [s for s in H if s["exam"] is not None]
    ax.scatter([100 * s["copy"] for s in hx], [s["exam"] for s in hx], s=10, color=SHADES[1], alpha=0.7)
    for q in range(1, 5):
        o = out["quarters"][q]
        x0, x1 = 100 * o["copy"][0], 100 * o["copy"][1]
        ax.plot([x0, x1], [o["exam"]] * 2, color=SHADES[5], lw=2.2)
    ax.axhline(out["exam"]["other"], color=DARK, ls="--", lw=1)
    ax.text(97, out["exam"]["other"] + 1.5, "group without the helper", fontsize=7.5, ha="right")
    for xv in (15, 60):
        ax.axvline(xv, color=SHADES[3], lw=0.8)
    ax.set_xlabel("Sentences taken unchanged from the helper (per cent of the year's practice texts)")
    ax.set_ylabel("Exam (points of 100)")
    ax.set_xlim(0, 100)
    ax.set_ylim(10, 100)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    labels = ["Least copying", "Second", "Third", "Most copying", "Without the helper"]
    vals = [out["quarters"][q]["exam"] for q in range(1, 5)] + [out["exam"]["other"]]
    pv = [out["quarters"][q]["practice"] for q in range(1, 5)] + [out["practice"]["other"]]
    x = np.arange(5)
    ax.bar(x - 0.18, pv, width=0.34, color=SHADES[2], label="Practice texts")
    ax.bar(x + 0.18, vals, width=0.34, color=[SHADES[0]] * 4 + [DARK], label="Exam")
    for i in range(5):
        ax.text(i + 0.18, vals[i] + 1, f"{vals[i]:.0f}", ha="center", fontsize=7.5)
        ax.text(i - 0.18, pv[i] + 1, f"{pv[i]:.0f}", ha="center", fontsize=7.5)
    ax.set_xticks(x, labels, fontsize=7.5)
    ax.set_ylabel("Points of 100")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right", ncol=2)
    save_figure(fig, HERE, "fig3.png")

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
