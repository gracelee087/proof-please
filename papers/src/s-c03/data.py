"""Made-up data of the study of two kinds of AI helper in science classes (s-c03). Every number is invented for the game Proof, Please!

src/make_papers.py runs this file. It makes 600 students in 24 classes of six schools, draws the classes into three groups,
and writes students.csv, classes.csv, tables.json and the figures next to it.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
ARMS = ["none", "question", "answer"]
NAME = {"none": "No helper", "question": "Question helper", "answer": "Answer helper"}
FINAL = {"none": 61, "question": 69, "answer": 56}
RIGHT = {"none": 68, "question": 81, "answer": 93}
MINUTES = {"none": 26, "question": 31, "answer": 9}
TOPICS = ["Forces and motion", "Speed and time", "Simple circuits", "Current and voltage", "Cells and tissues", "Food and digestion",
          "Breathing and blood", "Light and shadows", "Sound", "Heat and temperature", "Particles and states", "Mixtures and solutions"]
T14, T20 = 2.145, 2.086  # t quantiles (97.5%) for 14 and 20 degrees of freedom


def hit(values, target, lo=0, hi=100):
    """Round to whole points and nudge single values by one point until the mean, rounded to one decimal, is the target."""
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


def scale(values, target):
    v = np.asarray(values, float)
    return v - v.mean() + target


def make(seed=2662):
    rng = np.random.default_rng(seed)
    sizes = [25, 26, 24, 27, 23, 25, 26, 24, 25, 27, 24, 25, 26, 23, 25, 24, 27, 25, 24, 26, 25, 23, 25, 26]
    assert sum(sizes) == 600
    # in each school one group gets two classes; each group gets two classes in exactly two schools
    doubles = ["question", "question", "answer", "answer", "none", "none"]
    doubles = [doubles[i] for i in rng.permutation(6)]
    classes = []
    for s in range(6):
        arms = ARMS + [doubles[s]]
        arms = [arms[i] for i in rng.permutation(4)]
        for k in range(4):
            classes.append({"class": f"C{len(classes) + 1:02d}", "school": s + 1, "arm": arms[k], "size": sizes[len(classes)],
                            "teacher_years": int(rng.integers(2, 26)), "effect": rng.normal(0, 3.0)})
    students = []
    for c in classes:
        for _ in range(c["size"]):
            pre = float(np.clip(rng.normal(48, 14), 8, 92))
            students.append({"student": f"P{len(students) + 1:03d}", "class": c["class"], "school": c["school"], "arm": c["arm"],
                             "age": int(rng.choice([13, 14, 15], p=[0.36, 0.42, 0.22])), "girl": bool(rng.random() < 0.5),
                             "pre": int(round(pre)), "ceffect": c["effect"]})
    # who missed the final test
    for s in students:
        s["final_taken"] = bool(rng.random() > 0.03)
    # worksheets done (of 12)
    for s in students:
        s["sheets"] = int(min(12, rng.binomial(12, {"none": 0.86, "question": 0.88, "answer": 0.93}[s["arm"]]) + (rng.random() < 0.4)))
    # pushers: in the question group, one student in five kept asking for the full answer
    qs = [s for s in students if s["arm"] == "question"]
    push = set(rng.choice([s["student"] for s in qs], round(len(qs) / 5), replace=False))
    for s in students:
        s["pusher"] = s["student"] in push
    # final test
    for arm in ARMS:
        mine = [s for s in students if s["arm"] == arm and s["final_taken"]]
        raw = np.array([0.62 * (s["pre"] - 48) + s["ceffect"] + rng.normal(0, 10) + 0.35 * (s["sheets"] - 11) for s in mine])
        if arm == "question":
            p = np.array([s["pusher"] for s in mine])
            raw = raw - 9.0 * p
        v = hit(scale(raw, FINAL[arm]), FINAL[arm], 5, 100)
        if arm == "question":  # the pushers' mean is fixed at 60, the others take the rest
            pi = [i for i, s in enumerate(mine) if s["pusher"]]
            oi = [i for i, s in enumerate(mine) if not s["pusher"]]
            vp = hit(scale(v[pi], 60), 60, 5, 100)
            vo = hit(scale(v[oi], (FINAL[arm] * len(mine) - 60 * len(pi)) / len(oi)), (FINAL[arm] * len(mine) - 60 * len(pi)) / len(oi), 5, 100)
            v = np.empty(len(mine), int)
            v[pi], v[oi] = vp, vo
        for s, x in zip(mine, v):
            s["final"] = int(x)
    for s in students:
        s.setdefault("final", None)
    # worksheets: share of tasks right and minutes per worksheet
    for arm in ARMS:
        mine = [s for s in students if s["arm"] == arm]
        r = np.array([RIGHT[arm] + 0.25 * (s["pre"] - 48) + rng.normal(0, 6) + (6 if s["pusher"] else 0) for s in mine])
        r = np.clip(scale(r, RIGHT[arm]), 20, 100)
        r = scale(r, RIGHT[arm])
        m = np.clip(scale([MINUTES[arm] + rng.normal(0, MINUTES[arm] * 0.25) - (8 if s["pusher"] else 0) for s in mine], MINUTES[arm]), 3, 70)
        m = scale(m, MINUTES[arm])
        for s, a, b in zip(mine, r, m):
            s["right"], s["minutes"] = float(a), float(b)
    # requests to the helper per worksheet, by kind
    for s in students:
        n = s["sheets"]
        if s["arm"] == "answer":
            per = max(1.0, rng.normal(4.2, 1.2))
            mix = [0.78, 0.0, 0.06, 0.12, 0.04]
        elif s["arm"] == "question":
            per = max(2.0, rng.normal(10.6 + (3.5 if s["pusher"] else 0), 2.5))
            mix = [0.36, 0.30, 0.16, 0.14, 0.04] if s["pusher"] else [0.08, 0.50, 0.25, 0.13, 0.04]
        else:
            per, mix = 0.0, [0, 0, 0, 0, 0]
        total = int(round(per * n))
        s["req"] = rng.multinomial(total, mix) if total else np.zeros(5, int)
    return classes, students


def class_table(classes, students):
    for c in classes:
        mine = [s for s in students if s["class"] == c["class"]]
        took = [s for s in mine if s["final"] is not None]
        c["pre_mean"] = np.mean([s["pre"] for s in mine])
        c["final_mean"] = np.mean([s["final"] for s in took])
        c["took"] = len(took)
        c["right_mean"] = np.mean([s["right"] for s in mine])
        c["minutes_mean"] = np.mean([s["minutes"] for s in mine])
    return classes


def regress(y, X):
    X = np.column_stack([np.ones(len(y)), *X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = resid @ resid / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return beta, se


def ci(m, lo, hi, d=1, sign=True):
    f = f"{{:{'+' if sign else ''}.{d}f}}"
    return f"{f.format(m)} ({f.format(lo)} to {f.format(hi)})".replace("+-", "-")


def main():
    classes, students = make()
    classes = class_table(classes, students)
    t, out = {}, {}
    took = [s for s in students if s["final"] is not None]
    out["took"] = len(took)
    out["missed"] = {a: sum(s["final"] is None for s in students if s["arm"] == a) for a in ARMS}

    # Table 1: groups before the study
    rows = []
    def per(f):
        return [f(a) for a in ARMS]
    rows.append(["Classes"] + per(lambda a: str(sum(c["arm"] == a for c in classes))))
    rows.append(["Students"] + per(lambda a: str(sum(s["arm"] == a for s in students))))
    rows.append(["Students per class, mean (smallest to largest)"] + per(
        lambda a: f"{np.mean([c['size'] for c in classes if c['arm'] == a]):.1f} ({min(c['size'] for c in classes if c['arm'] == a)} to "
                  f"{max(c['size'] for c in classes if c['arm'] == a)})"))
    rows.append(["Age 13 / 14 / 15"] + per(lambda a: " / ".join(str(sum(s["arm"] == a and s["age"] == k for s in students)) for k in (13, 14, 15))))
    rows.append(["Girls"] + per(lambda a: f"{100 * np.mean([s['girl'] for s in students if s['arm'] == a]):.0f}%"))
    rows.append(["Science pre-test, mean (SD)"] + per(lambda a: f"{np.mean([s['pre'] for s in students if s['arm'] == a]):.1f} "
                                                              f"({np.std([s['pre'] for s in students if s['arm'] == a], ddof=1):.1f})"))
    rows.append(["Years of teaching of the class teacher, mean"] + per(lambda a: f"{np.mean([c['teacher_years'] for c in classes if c['arm'] == a]):.1f}"))
    t["baseline"] = table("The three groups before the study.", ["", NAME["none"], NAME["question"], NAME["answer"]], rows,
                          "Pre-test: science test of 100 points in the week before the first worksheet. SD: standard deviation.")
    out["pre"] = {a: np.mean([s["pre"] for s in students if s["arm"] == a]) for a in ARMS}
    out["n"] = {a: sum(s["arm"] == a for s in students) for a in ARMS}

    # Table 2: final test
    fm = {a: [s["final"] for s in took if s["arm"] == a] for a in ARMS}
    cm = {a: np.array([c["final_mean"] for c in classes if c["arm"] == a]) for a in ARMS}
    cp = {a: np.array([c["pre_mean"] for c in classes if c["arm"] == a]) for a in ARMS}
    out["final"] = {a: np.mean(fm[a]) for a in ARMS}
    out["final_n"] = {a: len(fm[a]) for a in ARMS}
    out["final_sd"] = {a: np.std(fm[a], ddof=1) for a in ARMS}
    rows = []
    for a in ARMS:
        m = np.mean(fm[a])
        rows.append([NAME[a], str(len(fm[a])), f"{m:.1f}", f"{np.std(fm[a], ddof=1):.1f}", f"{cm[a].mean():.1f} ({cm[a].min():.1f} to {cm[a].max():.1f})"])
    t["final"] = table("Final test without a helper (points of 100), one week after the last worksheet.",
                       ["Group", "Students tested", "Mean", "SD", "Mean of the 8 class means (lowest to highest class)"], rows,
                       "SD: standard deviation between students.")
    # differences at class level, plain and adjusted for the pre-test
    y = np.concatenate([cm[a] for a in ARMS])
    q = np.concatenate([np.full(8, a == "question", float) for a in ARMS])
    an = np.concatenate([np.full(8, a == "answer", float) for a in ARMS])
    pre = np.concatenate([cp[a] for a in ARMS])
    sch = np.array([c["school"] for a in ARMS for c in classes if c["arm"] == a])
    b0, se0 = regress(y, [q, an])
    b1, se1 = regress(y, [q, an, pre])
    S = [(sch == k).astype(float) for k in range(2, 7)]
    b2, se2 = regress(y, [q, an, pre] + S)
    t_school = 2.160  # 97.5% t quantile for 13 degrees of freedom
    rows = []
    out["diff"] = {}
    for j, a in ((1, "question"), (2, "answer")):
        stu = np.mean(fm[a]) - np.mean(fm["none"])
        plain = (b0[j], b0[j] - T14 * se0[j] * 1.0, b0[j] + T14 * se0[j])
        adj = (b1[j], b1[j] - T20 * se1[j], b1[j] + T20 * se1[j])
        adj2 = (b2[j], b2[j] - t_school * se2[j], b2[j] + t_school * se2[j])
        out["diff"][a] = {"students": stu, "plain": plain, "adj": adj, "adj_school": adj2}
        rows.append([f"{NAME[a]} minus no helper", f"{stu:+.1f}", ci(*plain), ci(*adj), ci(*adj2)])
    t["diffs"] = table("Differences in the final test, against the classes without a helper (points of 100).",
                       ["Comparison", "Difference of student means", "Difference of class means (95% interval)",
                        "Adjusted for the class pre-test (95% interval)", "Adjusted for the pre-test and school (95% interval)"], rows,
                       "The intervals treat the class as the unit, as the plan said: 24 classes, 8 in each group. "
                       "Adjusted differences come from a linear model of the class means.")

    # Table 3: worksheets
    rows = []
    out["sheets"] = {}
    for a in ARMS:
        mine = [s for s in students if s["arm"] == a]
        out["sheets"][a] = (np.mean([s["sheets"] for s in mine]), np.mean([s["right"] for s in mine]), np.mean([s["minutes"] for s in mine]))
        rows.append([NAME[a], f"{np.mean([s['sheets'] for s in mine]):.1f}", f"{np.mean([s['right'] for s in mine]):.0f}%",
                     f"{np.mean([s['minutes'] for s in mine]):.0f}", f"{np.mean(fm[a]):.0f}"])
    t["sheets"] = table("The weekly worksheets and the final test.", ["Group", "Worksheets handed in (of 12)", "Worksheet tasks right",
                                                                   "Minutes per worksheet", "Final test (points)"], rows,
                        "Minutes: from the helper's records for the two helper groups, and from a short note on each worksheet for the group without a helper.")

    # Table 4: how the helpers were used
    kinds = ["Asked for the full solution", "Asked for a hint or the next step", "Asked to check an answer", "Asked for an explanation", "Other"]
    grp = {"Answer helper": [s for s in students if s["arm"] == "answer"],
           "Question helper: one in five who pushed for answers": [s for s in students if s["arm"] == "question" and s["pusher"]],
           "Question helper: the other students": [s for s in students if s["arm"] == "question" and not s["pusher"]]}
    rows = []
    out["req"] = {}
    for k, kind in enumerate(kinds):
        r = [kind]
        for gname, mine in grp.items():
            tot = sum(s["req"].sum() for s in mine)
            x = sum(s["req"][k] for s in mine)
            r.append(f"{x} ({100 * x / tot:.0f}%)")
        rows.append(r)
    r1, r2 = ["All requests"], ["Requests per student and worksheet"]
    for gname, mine in grp.items():
        tot = sum(s["req"].sum() for s in mine)
        r1.append(str(tot))
        r2.append(f"{tot / sum(s['sheets'] for s in mine):.1f}")
        out["req"][gname] = (tot, tot / sum(s["sheets"] for s in mine), len(mine),
                             np.mean([s["final"] for s in mine if s["final"] is not None]))
    rows += [r1, r2]
    rows.append(["Students"] + [str(len(m)) for m in grp.values()])
    rows.append(["Final test (points)"] + [f"{np.mean([s['final'] for s in m if s['final'] is not None]):.0f}" for m in grp.values()])
    t["requests"] = table("Requests to the helpers, by kind.", ["", *grp.keys()], rows,
                          "Coded from the helpers' records. The question helper was told never to give the full solution; requests for it were answered with a question.")

    # Table 5: by pre-test third
    cut = np.percentile([s["pre"] for s in students], [100 / 3, 200 / 3])
    rows = []
    out["thirds"] = {}
    for k, (lo, hi, name) in enumerate(((-1, cut[0], "Lowest third"), (cut[0], cut[1], "Middle third"), (cut[1], 101, "Highest third"))):
        f = {a: [s["final"] for s in took if s["arm"] == a and lo < s["pre"] <= hi] for a in ARMS}
        rows.append([name, f"{np.mean(f['none']):.1f}", f"{np.mean(f['question']):.1f}", f"{np.mean(f['answer']):.1f}",
                     f"{np.mean(f['question']) - np.mean(f['none']):+.1f}", f"{np.mean(f['answer']) - np.mean(f['none']):+.1f}".replace("+-", "-")])
        out["thirds"][name] = (np.mean(f["question"]) - np.mean(f["none"]), np.mean(f["answer"]) - np.mean(f["none"]))
    t["thirds"] = table("Final test by thirds of the pre-test.", ["Students", NAME["none"], NAME["question"], NAME["answer"],
                                                                 "Question helper minus none", "Answer helper minus none"], rows,
                        f"Thirds of all 600 students by pre-test: up to {cut[0]:.0f} points, up to {cut[1]:.0f} points, and above. Student means; not planned in advance.")
    out["cut"] = cut

    # Table 6: by school
    rows = []
    out["schools"] = {}
    for k in range(1, 7):
        f = {a: [s["final"] for s in took if s["arm"] == a and s["school"] == k] for a in ARMS}
        dq, da = np.mean(f["question"]) - np.mean(f["none"]), np.mean(f["answer"]) - np.mean(f["none"])
        out["schools"][k] = (dq, da)
        rows.append([f"School {k}", f"{np.mean(f['none']):.1f}", f"{np.mean(f['question']):.1f}", f"{np.mean(f['answer']):.1f}", f"{dq:+.1f}",
                     f"{da:+.1f}".replace("+-", "-")])
    t["schools"] = table("Final test by school (student means).", ["School", NAME["none"], NAME["question"], NAME["answer"],
                                                                  "Question helper minus none", "Answer helper minus none"], rows,
                         "Each school had four classes: one class in each group and a second class in one of them.")

    # Appendix: all 24 classes
    t["classes"] = table("All 24 classes.", ["Class", "School", "Group", "Students", "Tested", "Pre-test", "Worksheet tasks right", "Minutes per worksheet",
                                             "Final test"],
                         [[c["class"], str(c["school"]), NAME[c["arm"]], str(c["size"]), str(c["took"]), f"{c['pre_mean']:.1f}",
                           f"{c['right_mean']:.0f}%", f"{c['minutes_mean']:.0f}", f"{c['final_mean']:.1f}"] for c in classes],
                         "Means of the students of each class.", small=True)
    # correlations at class level: worksheets right vs final
    allc_r = np.array([c["right_mean"] for c in classes])
    allc_f = np.array([c["final_mean"] for c in classes])
    out["r_right_final_classes"] = np.corrcoef(allc_r, allc_f)[0, 1]
    within = {a: np.corrcoef([s["right"] for s in took if s["arm"] == a], [s["final"] for s in took if s["arm"] == a])[0, 1] for a in ARMS}
    out["r_right_final_within"] = within
    out["pushers_right_minutes"] = (np.mean([s["right"] for s in students if s["pusher"]]), np.mean([s["minutes"] for s in students if s["pusher"]]),
                                    np.mean([s["right"] for s in students if s["arm"] == "question" and not s["pusher"]]),
                                    np.mean([s["minutes"] for s in students if s["arm"] == "question" and not s["pusher"]]),
                                    np.mean([s["pre"] for s in students if s["pusher"]]),
                                    np.mean([s["pre"] for s in students if s["arm"] == "question" and not s["pusher"]]))

    # end-of-study form: did the student use another chat assistant for the worksheets at least once?
    rng2 = np.random.default_rng(91)
    out["other_ai"] = {}
    for a, p_ in (("none", 0.31), ("question", 0.24), ("answer", 0.08)):
        mine = [s for s in took if s["arm"] == a]
        k = int(rng2.binomial(len(mine), p_))
        out["other_ai"][a] = (k, len(mine), 100 * k / len(mine))
    # which students said so, and the final test without them
    rng3 = np.random.default_rng(92)
    keep = []
    for a in ARMS:
        mine = [s for s in took if s["arm"] == a]
        k = out["other_ai"][a][0]
        drop = set(rng3.choice(len(mine), k, replace=False, p=None))
        for i, s in enumerate(mine):
            s["other_ai"] = i in drop
        keep += [s for i, s in enumerate(mine) if i not in drop]
    out["without_other_ai"] = {a: np.mean([s["final"] for s in keep if s["arm"] == a]) for a in ARMS}

    # checks used in the text
    low_none = min(cm["none"])
    out["answer_below_lowest_none"] = int(sum(cm["answer"] < low_none))
    out["question_above_highest_none"] = int(sum(cm["question"] > max(cm["none"])))
    out["teacher_years_range"] = (min(c["teacher_years"] for c in classes), max(c["teacher_years"] for c in classes))
    # two markers: a sample of 60 papers marked by both
    rng4 = np.random.default_rng(93)
    dm = np.round(rng4.normal(0, 1.1, 60))
    out["markers"] = (60, int(np.sum(np.abs(dm) <= 2)), int(np.max(np.abs(dm))))
    # size of the study: the plan assumed a standard deviation of 4 points between class means
    PLAN_SD = 4.0
    out["plan"] = (PLAN_SD, T14 * PLAN_SD * np.sqrt(2 / 8))
    out["class_sd_observed"] = np.sqrt(np.mean([np.var(cm[a], ddof=1) for a in ARMS]))
    # coding of the requests: a sample of 500 coded by hand by two coders
    agree = int(rng4.binomial(500, 0.93))
    out["req_coding"] = (500, agree, 100 * agree / 500)

    # files
    with (HERE / "students.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student", "class", "school", "group", "age", "girl", "pre", "worksheets", "right", "minutes", "pushed_for_answers", "final"])
        for s in students:
            w.writerow([s["student"], s["class"], s["school"], s["arm"], s["age"], s["girl"], s["pre"], s["sheets"], round(s["right"], 1),
                        round(s["minutes"], 1), s["pusher"], "" if s["final"] is None else s["final"]])
    with (HERE / "classes.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["class", "school", "group", "students", "tested", "pre_mean", "final_mean"])
        for c in classes:
            w.writerow([c["class"], c["school"], c["arm"], c["size"], c["took"], round(c["pre_mean"], 2), round(c["final_mean"], 2)])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    ax.axis("off")
    boxes = [(0.02, 0.38, "6 schools\n24 classes\n600 students"), (0.30, 0.38, "Lots drawn\nby class")]
    for x, y0, txt in boxes:
        ax.add_patch(plt.Rectangle((x, y0), 0.2, 0.3, fill=False, lw=0.8))
        ax.text(x + 0.1, y0 + 0.15, txt, ha="center", va="center", fontsize=8)
    for k, a in enumerate(ARMS):
        y0 = 0.72 - k * 0.33
        ax.add_patch(plt.Rectangle((0.58, y0), 0.38, 0.24, fill=False, lw=0.8))
        ax.text(0.77, y0 + 0.12, f"{NAME[a]}: 8 classes, {out['n'][a]} students\nfinal test taken by {out['final_n'][a]}", ha="center", va="center", fontsize=8)
        ax.annotate("", (0.58, y0 + 0.12), (0.50, 0.53), arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("", (0.30, 0.53), (0.22, 0.53), arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for k, a in enumerate(ARMS):
        ax.scatter(np.full(8, k) + (np.arange(8) - 3.5) * 0.04, cm[a], color=[DARK, ACCENT, SHADES[5]][k], s=22, zorder=3)
        ax.plot([k - 0.25, k + 0.25], [np.mean(fm[a])] * 2, color=DARK, lw=1)
    ax.set_xticks(range(3), [NAME[a] for a in ARMS])
    ax.set_ylabel("Final test, class mean\n(points of 100)")
    ax.set_ylim(40, 85)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    x = np.arange(3)
    ax.bar(x - 0.18, [out["sheets"][a][1] for a in ARMS], width=0.34, color=SHADES[2], label="Worksheet tasks right (per cent)")
    ax.bar(x + 0.18, [np.mean(fm[a]) for a in ARMS], width=0.34, color=ACCENT, label="Final test without a helper (points)")
    for k, a in enumerate(ARMS):
        ax.text(k - 0.18, out["sheets"][a][1] + 1, f"{out['sheets'][a][1]:.0f}", ha="center", fontsize=8)
        ax.text(k + 0.18, np.mean(fm[a]) + 1, f"{np.mean(fm[a]):.0f}", ha="center", fontsize=8)
    ax.set_xticks(x, [NAME[a] for a in ARMS])
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    rngf = np.random.default_rng(7)
    for k, a in enumerate(ARMS):
        base = out["sheets"][a][2]
        weekly = base + np.linspace(1.5, -1.5, 12) * (base / 20) + rngf.normal(0, base * 0.03, 12)
        weekly = weekly - weekly.mean() + base
        ax.plot(range(1, 13), weekly, "o-", ms=3, color=[DARK, ACCENT, SHADES[5]][k], label=NAME[a])
        out[f"weekly_minutes_{a}"] = (weekly[0], weekly[-1])
    ax.set_xlabel("Week")
    ax.set_ylabel("Minutes per worksheet")
    ax.set_ylim(0, 40)
    ax.set_xticks(range(1, 13))
    ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="upper center")
    save_figure(fig, HERE, "fig4.png")

    save_tables(HERE, t)
    return t, out


if __name__ == "__main__":
    t, out = main()
    for name, tab in t.items():
        if name == "classes":
            continue
        print(f"\n== {name}: {tab['caption']}")
        print(" | ".join(tab["header"]))
        for r in tab["rows"]:
            print(" | ".join(r))
    for k, v in out.items():
        print(k, v)
