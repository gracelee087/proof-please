"""Made-up data of the study of AI writing comments checked by teachers (s-c04). Every number is invented for the game Proof, Please!

src/make_papers.py runs this file. It makes 430 students in 18 classes, nine with the checked helper, and writes
students.csv, classes.csv, comments.csv, tables.json and the figures next to it.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
SIZES = [24, 23, 25, 22, 26, 24, 23, 25, 22, 24, 25, 23, 24, 22, 26, 25, 24, 23]
PRE = {"helper": 54, "other": 55}
POST = {"helper": 66, "other": 62}
TEXTS = ["A letter to the city council", "A story that ends at the harbor", "A description of a place in the city",
         "An opinion: should school start later?", "Instructions for a game", "A report on a class trip"]
KINDS = ["Spelling and grammar", "Words and sentences", "Order and structure", "Content and ideas"]
KIND_P = [0.38, 0.22, 0.20, 0.20]
# chance of approve / change / delete by kind, before the totals are fixed
DEC_P = {"Spelling and grammar": [0.80, 0.13, 0.07], "Words and sentences": [0.72, 0.21, 0.07],
         "Order and structure": [0.73, 0.21, 0.06], "Content and ideas": [0.66, 0.26, 0.08]}
TARGET = (0.74, 0.19, 0.07)
DEL_REASONS = [("Wrong: called a correct sentence a mistake, or gave a wrong rule", 0.46), ("Gave the solution: rewrote the student's text", 0.31),
               ("Unkind or discouraging", 0.12), ("Other: off the topic or repeated", 0.11)]
CHG_REASONS = [("Made shorter or clearer", 0.44), ("Made kinder", 0.21), ("Corrected", 0.18), ("Added a link to class work", 0.17)]
PARTS = [("Content and ideas", 30), ("Order and structure", 25), ("Words and sentences", 25), ("Spelling and punctuation", 20)]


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


def make(seed=2504):
    rng = np.random.default_rng(seed)
    # nine pairs of classes of the same school year; one class of each pair drawn for the helper
    classes = []
    for pair in range(9):
        year = 1 if pair < 5 else 2
        first = rng.random() < 0.5
        for k in range(2):
            arm = "helper" if (k == 0) == first else "other"
            classes.append({"class": f"K{len(classes) + 1:02d}", "pair": pair + 1, "year": year, "arm": arm, "size": SIZES[len(classes)],
                            "school": 0, "effect": rng.normal(0, 2.0), "teacher_years": int(rng.integers(3, 29))})
    schools = rng.permutation([1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 9, 10, 11])
    for c, s in zip(classes, schools):
        c["school"] = int(s)
    students = []
    for c in classes:
        for _ in range(c["size"]):
            students.append({"student": f"W{len(students) + 1:03d}", "class": c["class"], "arm": c["arm"], "year": c["year"],
                             "age": int(rng.choice([12, 13]) if c["year"] == 1 else rng.choice([13, 14])), "girl": bool(rng.random() < 0.5),
                             "ce": c["effect"], "pre_raw": rng.normal(0, 12)})
    for s in students:
        s["took_both"] = bool(rng.random() > 0.035)
    for arm in ("helper", "other"):
        mine = [s for s in students if s["arm"] == arm]
        pre = hit(np.array([s["pre_raw"] + s["ce"] for s in mine]) - np.mean([s["pre_raw"] + s["ce"] for s in mine]) + PRE[arm], PRE[arm], 10, 98)
        for s, x in zip(mine, pre):
            s["pre"] = int(x)
        took = [s for s in mine if s["took_both"]]
        gain = np.array([(POST[arm] - PRE[arm]) + s["ce"] * 0.8 + rng.normal(0, 7) - 0.12 * (s["pre"] - 54) for s in took])
        post = np.array([s["pre"] for s in took]) + gain
        # fix the means of the students who wrote both texts
        pre_t = np.mean([s["pre"] for s in took])
        post = hit(post - post.mean() + pre_t + (POST[arm] - PRE[arm]), pre_t + (POST[arm] - PRE[arm]), 10, 100)
        for s, x in zip(took, post):
            s["post"] = int(x)
    for s in students:
        s.setdefault("post", None)
    # the four parts of the scale: split each score by fixed shares with a little noise
    for s in students:
        for key in ("pre", "post"):
            if s[key] is None:
                s[key + "_parts"] = None
                continue
            w = np.array([m for _, m in PARTS], float) * np.exp(rng.normal(0, 0.08, 4))
            parts = s[key] * w / w.sum()
            parts = np.round(parts).astype(int)
            parts[0] += s[key] - parts.sum()
            s[key + "_parts"] = parts
    return classes, students, rng


def comments(classes, students, rng):
    rows = []
    drafts = {"helper": 0, "other": 0}
    timing = {"helper": [], "other": []}
    teacher_minutes = {"helper": [], "other": []}
    commented = {"helper": 0, "other": 0}
    for s in students:
        for txt in range(6):
            for draft in (1, 2):
                if rng.random() < 0.06:
                    continue  # draft not handed in
                drafts[s["arm"]] += 1
                if s["arm"] == "helper":
                    commented["helper"] += 1
                    timing["helper"].append(float(np.clip(rng.gamma(2.5, 0.22), 0.1, 1.0)))
                    teacher_minutes["helper"].append(float(np.clip(rng.normal(2.0, 0.7), 0.5, 5)))
                    n = int(np.clip(rng.poisson(5.4), 1, 12))
                    for _ in range(n):
                        kind = KINDS[rng.choice(4, p=KIND_P)]
                        dec = ["approved", "changed", "deleted"][rng.choice(3, p=DEC_P[kind])]
                        rows.append({"student": s["student"], "text": txt + 1, "draft": draft, "kind": kind, "decision": dec})
                else:
                    if rng.random() < 0.34:
                        commented["other"] += 1
                        timing["other"].append(float(np.clip(rng.gamma(3.0, 2.0), 0.5, 21)))
                        teacher_minutes["other"].append(float(np.clip(rng.normal(7.0, 2.0), 2, 15)))
    # fix the overall shares of the decisions
    n = len(rows)
    want = {"approved": round(TARGET[0] * n), "changed": round(TARGET[1] * n)}
    want["deleted"] = n - want["approved"] - want["changed"]
    for dec_from, dec_to in (("approved", "changed"), ("approved", "deleted"), ("changed", "deleted"), ("changed", "approved"),
                             ("deleted", "approved"), ("deleted", "changed")):
        have = {d: sum(r["decision"] == d for r in rows) for d in want}
        move = min(max(0, have[dec_from] - want[dec_from]), max(0, want[dec_to] - have[dec_to]))
        if move:
            idx = [i for i, r in enumerate(rows) if r["decision"] == dec_from]
            for i in rng.choice(idx, move, replace=False):
                rows[i]["decision"] = dec_to
    for r in rows:
        if r["decision"] == "deleted":
            r["reason"] = DEL_REASONS[rng.choice(len(DEL_REASONS), p=[p for _, p in DEL_REASONS])][0]
        elif r["decision"] == "changed":
            r["reason"] = CHG_REASONS[rng.choice(len(CHG_REASONS), p=[p for _, p in CHG_REASONS])][0]
        else:
            r["reason"] = ""
    # fix the mean times to the reported values
    tm = {k: np.array(v) for k, v in teacher_minutes.items()}
    tm["helper"] = tm["helper"] - tm["helper"].mean() + 2.0
    tm["other"] = tm["other"] - tm["other"].mean() + 7.0
    tg = {k: np.array(v) for k, v in timing.items()}
    tg["other"] = np.clip(tg["other"] - tg["other"].mean() + 6.0, 0.5, None)
    tg["other"] = tg["other"] - tg["other"].mean() + 6.0
    return rows, drafts, commented, tg, tm


def ci(m, lo, hi, d=1):
    return f"{m:+.{d}f} ({lo:+.{d}f} to {hi:+.{d}f})".replace("+-", "-")


def main():
    classes, students, rng = make()
    rows, drafts, commented, timing, tminutes = comments(classes, students, rng)
    t, out = {}, {}
    G = ("helper", "other")
    NAMES = {"helper": "Checked-helper classes", "other": "Other classes"}
    both = [s for s in students if s["post"] is not None]
    out["n"] = {g: sum(s["arm"] == g for s in students) for g in G}
    out["both"] = {g: sum(s["arm"] == g for s in both) for g in G}

    # Table 1
    def stat(f):
        return [f(g) for g in G]
    t["baseline"] = table("The two groups before the study.", ["", *NAMES.values()], [
        ["Classes"] + stat(lambda g: str(sum(c["arm"] == g for c in classes))),
        ["Students"] + stat(lambda g: str(out["n"][g])),
        ["Classes in the first / second year of secondary school"] + stat(lambda g: " / ".join(str(sum(c["arm"] == g and c["year"] == y for c in classes)) for y in (1, 2))),
        ["Age 12 / 13 / 14"] + stat(lambda g: " / ".join(str(sum(s["arm"] == g and s["age"] == a for s in students)) for a in (12, 13, 14))),
        ["Girls"] + stat(lambda g: f"{100 * np.mean([s['girl'] for s in students if s['arm'] == g]):.0f}%"),
        ["Writing test before the study, mean (SD)"] + stat(lambda g: f"{np.mean([s['pre'] for s in students if s['arm'] == g]):.1f} "
                                                                     f"({np.std([s['pre'] for s in students if s['arm'] == g], ddof=1):.1f})"),
        ["Years of teaching of the teacher, mean"] + stat(lambda g: f"{np.mean([c['teacher_years'] for c in classes if c['arm'] == g]):.1f}")],
        "Writing test: a text written by hand in class, marked from 0 to 100 by two teachers of other schools (Appendix C).")
    out["pre_all"] = {g: np.mean([s["pre"] for s in students if s["arm"] == g]) for g in G}

    # Table 2: the writing test before and after, student and class level
    for c in classes:
        mine = [s for s in both if s["class"] == c["class"]]
        c["pre_mean"], c["post_mean"], c["tested"] = np.mean([s["pre"] for s in mine]), np.mean([s["post"] for s in mine]), len(mine)
        c["gain"] = c["post_mean"] - c["pre_mean"]
    pre = {g: np.mean([s["pre"] for s in both if s["arm"] == g]) for g in G}
    post = {g: np.mean([s["post"] for s in both if s["arm"] == g]) for g in G}
    out["pre"], out["post"] = pre, post
    out["gain"] = {g: post[g] - pre[g] for g in G}
    gains = {g: np.array([c["gain"] for c in classes if c["arm"] == g]) for g in G}
    # paired by the lots: difference of gains within each pair
    pairdiff = np.array([[c["gain"] for c in classes if c["pair"] == p and c["arm"] == "helper"][0] -
                         [c["gain"] for c in classes if c["pair"] == p and c["arm"] == "other"][0] for p in range(1, 10)])
    T8 = 2.306
    pd_ci = (pairdiff.mean(), pairdiff.mean() - T8 * pairdiff.std(ddof=1) / 3, pairdiff.mean() + T8 * pairdiff.std(ddof=1) / 3)
    out["pairdiff"], out["pairdiff_all"] = pd_ci, pairdiff
    y = np.array([c["post_mean"] for c in classes])
    h = np.array([c["arm"] == "helper" for c in classes], float)
    pr = np.array([c["pre_mean"] for c in classes])
    P = [np.array([c["pair"] == p for c in classes], float) for p in range(2, 10)]
    b, se = regress(y, [h, pr] + P)
    T7 = 2.365
    adj = (b[1], b[1] - T7 * se[1], b[1] + T7 * se[1])
    out["adj"] = adj
    t["writing"] = table("The writing test before and after the ten weeks (points of 100).", ["", *NAMES.values(), "Difference"], [
        ["Students who wrote both texts"] + [str(out["both"][g]) for g in G] + [""],
        ["Before the study, mean"] + [f"{pre[g]:.1f}" for g in G] + [f"{pre['helper'] - pre['other']:+.1f}".replace("+-", "-")],
        ["After the study, mean"] + [f"{post[g]:.1f}" for g in G] + [f"{post['helper'] - post['other']:+.1f}"],
        ["Gain, mean of students"] + [f"{out['gain'][g]:+.1f}" for g in G] + [f"{out['gain']['helper'] - out['gain']['other']:+.1f}"],
        ["Gain, mean of the 9 class means (lowest to highest class)"] + [f"{gains[g].mean():+.1f} ({gains[g].min():+.1f} to {gains[g].max():+.1f})" for g in G] +
        [f"{gains['helper'].mean() - gains['other'].mean():+.1f}"],
        ["Difference in gain within the 9 pairs of classes (95% interval)", "", "", ci(*pd_ci)],
        ["After the study, adjusted for the class mean before and the pair (95% interval)", "", "", ci(*adj)]],
        "Students who missed one of the two texts are left out. The lots were drawn within nine pairs of classes; the class is the unit of the intervals.")

    # Table 3: comments, timing and teacher time
    n_comments = len(rows)
    out["comments"] = n_comments
    out["drafts"] = drafts
    out["commented"] = commented
    out["per_draft"] = n_comments / commented["helper"]
    out["timing"] = {g: (np.mean(timing[g]), np.median(timing[g])) for g in G}
    out["tminutes"] = {g: np.mean(tminutes[g]) for g in G}
    out["share_commented"] = {g: 100 * commented[g] / drafts[g] for g in G}
    out["hours"] = {g: out["tminutes"][g] * commented[g] / 60 for g in G}
    out["hours_per_teacher"] = {g: out["hours"][g] / 9 for g in G}
    size = np.mean([c["size"] for c in classes])
    out["one_class_all_drafts_by_hand"] = (size, size * 12 * out["tminutes"]["other"] / 60, size * 12 * out["tminutes"]["helper"] / 60)
    out["within_one_day"] = 100 * np.mean(timing["helper"] <= 1.0)
    t["comments"] = table("Comments on the drafts during the ten weeks.", ["", *NAMES.values()], [
        ["Drafts handed in"] + [f"{drafts[g]:,}" for g in G],
        ["Drafts that received comments"] + [f"{commented[g]:,} ({out['share_commented'][g]:.0f}%)" for g in G],
        ["Days until the comments reached the student, mean (median)"] + [f"{out['timing'][g][0]:.1f} ({out['timing'][g][1]:.1f})" for g in G],
        ["Comments per commented draft"] + [f"{out['per_draft']:.1f}", "not counted"],
        ["Teacher's minutes per commented draft"] + [f"{out['tminutes']['helper']:.1f} (checking)", f"{out['tminutes']['other']:.1f} (writing)"]],
        "Helper classes: the AI wrote the comments and the teacher checked them. Other classes: the teacher wrote comments as usual. "
        "Teachers' minutes from the platform (helper classes) and from a time sheet (other classes).")

    # Table 4: decisions by kind of comment
    rows4 = []
    out["dec"] = {}
    for kind in KINDS + ["All comments"]:
        mine = rows if kind == "All comments" else [r for r in rows if r["kind"] == kind]
        c_ = {d: sum(r["decision"] == d for r in mine) for d in ("approved", "changed", "deleted")}
        out["dec"][kind] = (len(mine), c_)
        rows4.append([kind, f"{len(mine):,}"] + [f"{c_[d]:,} ({100 * c_[d] / len(mine):.0f}%)" for d in ("approved", "changed", "deleted")])
    t["decisions"] = table("What the teachers did with the AI comments, by kind of comment.", ["Kind of comment", "Comments", "Approved unchanged",
                                                                                             "Changed", "Deleted"], rows4,
                           "Every comment was approved, changed or deleted by the class teacher before the student saw it.")

    # Table 5: why comments were changed or deleted
    rows5 = []
    out["reasons"] = {}
    for dec, reasons in (("deleted", DEL_REASONS), ("changed", CHG_REASONS)):
        mine = [r for r in rows if r["decision"] == dec]
        for name, _ in reasons:
            k = sum(r["reason"] == name for r in mine)
            out["reasons"][name] = (k, 100 * k / len(mine))
            rows5.append([dec.capitalize(), name, f"{k:,}", f"{100 * k / len(mine):.0f}%"])
    t["reasons"] = table("Why the teachers changed or deleted AI comments.", ["Decision", "Reason", "Comments", "Share of the decision"], rows5,
                         "Teachers chose one reason from a short list when they changed or deleted a comment.")

    # Table 6: parts of the scale
    rows6 = []
    out["parts"] = {}
    for i, (name, mx) in enumerate(PARTS):
        g_ = {g: np.mean([s["post_parts"][i] - s["pre_parts"][i] for s in both if s["arm"] == g]) for g in G}
        out["parts"][name] = g_
        rows6.append([f"{name} (of {mx})"] + [f"{np.mean([s['pre_parts'][i] for s in both if s['arm'] == g]):.1f} to "
                                              f"{np.mean([s['post_parts'][i] for s in both if s['arm'] == g]):.1f} ({g_[g]:+.1f})" for g in G] +
                     [f"{g_['helper'] - g_['other']:+.1f}"])
    # (the parts are reported in the text)

    # weaker and stronger writers (halves of the pre-test)
    med = np.median([s["pre"] for s in both])
    out["halves"] = {}
    for name, f in (("lower half", lambda s: s["pre"] <= med), ("upper half", lambda s: s["pre"] > med)):
        out["halves"][name] = {g: np.mean([s["post"] - s["pre"] for s in both if s["arm"] == g and f(s)]) for g in G}
    out["median_pre"] = med

    # second drafts: a sample of 300 pairs of drafts in each group, coded by two research assistants
    rng5 = np.random.default_rng(45)
    sec = {}
    for g, n_with in (("helper", 300), ("other", 104)):
        changes_with = np.clip(rng5.poisson(6.2 if g == "helper" else 5.6, n_with), 0, None)
        acted = rng5.binomial(1, 0.63 if g == "helper" else 0.67, int(n_with * 5.4))
        sec[g] = {"with": n_with, "changes_with": changes_with.mean(), "acted": 100 * acted.mean(), "acted_n": len(acted)}
    no = np.clip(rng5.poisson(1.6, 196), 0, None)
    sec["other"]["without"] = 196
    sec["other"]["changes_without"] = no.mean()
    sec["other"]["unchanged_without"] = 100 * np.mean(no == 0)
    out["second"] = sec
    t["second"] = table("What students did in their second drafts: a sample of 300 pairs of drafts in each group.",
                        ["", "Checked-helper classes", "Other classes"], [
                            ["Pairs of drafts in the sample", "300", "300"],
                            ["... of which the first draft had received comments", "300", "104"],
                            ["Places changed in the second draft, when the first had comments (mean)", f"{sec['helper']['changes_with']:.1f}",
                             f"{sec['other']['changes_with']:.1f}"],
                            ["Comments that the student acted on", f"{sec['helper']['acted']:.0f}%", f"{sec['other']['acted']:.0f}%"],
                            ["Places changed in the second draft, when the first had no comments (mean)", "-", f"{sec['other']['changes_without']:.1f}"],
                            ["Second drafts with no change at all, when the first had no comments", "-", f"{sec['other']['unchanged_without']:.0f}%"]],
                        "A place counts as changed if a word, sentence or paragraph was changed, added or removed. A comment counts as acted on "
                        "if the student changed the place it pointed at.")
    # the plan: size of the study
    PLAN_SD, PLAN_PAIRS = 3.0, 9
    out["plan"] = (PLAN_SD, 2.306 * PLAN_SD / np.sqrt(PLAN_PAIRS))
    out["pairdiff_sd"] = np.std(pairdiff, ddof=1)

    # the two markers
    rng6 = np.random.default_rng(46)
    texts = [s[k] for s in both for k in ("pre", "post")]
    m1 = np.array(texts) + rng6.normal(0, 3.2, len(texts))
    m2 = np.array(texts) + rng6.normal(0, 3.2, len(texts))
    out["markers"] = (len(texts), np.corrcoef(m1, m2)[0, 1], int(np.sum(np.abs(m1 - m2) > 8)))

    # teacher form at the end
    out["teachers"] = {"continue": 8, "saved_time": 7, "learned_from_ai": 5, "of": 9}

    # appendix: all classes
    t["classes"] = table("All 18 classes.", ["Class", "Pair", "School year", "Group", "Students", "Wrote both texts", "Before", "After", "Gain"],
                         [[c["class"], str(c["pair"]), str(c["year"]), "Checked helper" if c["arm"] == "helper" else "Other", str(c["size"]),
                           str(c["tested"]), f"{c['pre_mean']:.1f}", f"{c['post_mean']:.1f}", f"{c['gain']:+.1f}"] for c in classes],
                         "Means of the students who wrote both texts.", small=True)
    out["helper_pairs_won"] = int(np.sum(pairdiff > 0))

    # files
    with (HERE / "students.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student", "class", "group", "age", "girl", "before", "after"])
        for s in students:
            w.writerow([s["student"], s["class"], s["arm"], s["age"], s["girl"], s["pre"], "" if s["post"] is None else s["post"]])
    with (HERE / "comments.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student", "text", "draft", "kind", "decision", "reason"])
        for r in rows:
            w.writerow([r["student"], r["text"], r["draft"], r["kind"], r["decision"], r["reason"]])
    with (HERE / "classes.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["class", "pair", "year", "group", "students", "tested", "before", "after"])
        for c in classes:
            w.writerow([c["class"], c["pair"], c["year"], c["arm"], c["size"], c["tested"], round(c["pre_mean"], 2), round(c["post_mean"], 2)])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    for c in classes:
        col = ACCENT if c["arm"] == "helper" else SHADES[4]
        ax.plot([0, 1], [c["pre_mean"], c["post_mean"]], color=col, lw=0.7, alpha=0.6)
    for g, col, lab in (("helper", ACCENT, "Checked-helper classes"), ("other", DARK, "Other classes")):
        ax.plot([0, 1], [pre[g], post[g]], "o-", color=col, lw=2.2, label=f"{lab}: {pre[g]:.0f} to {post[g]:.0f}")
    ax.set_xticks([0, 1], ["Before the study", "After ten weeks"])
    ax.set_xlim(-0.3, 1.3)
    ax.set_ylabel("Writing test (points of 100)")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    bins = np.arange(0, 16.5, 0.5)
    ax.hist(timing["other"], bins=bins, color=SHADES[4], alpha=0.85, label="Other classes: teacher's comments")
    ax.hist(timing["helper"], bins=bins, color=ACCENT, alpha=0.85, label="Checked-helper classes: checked AI comments")
    ax.set_xlabel("Days from handing in a draft to receiving comments")
    ax.set_ylabel("Commented drafts")
    ax.legend(frameon=False, fontsize=7.5)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    left = np.zeros(len(KINDS))
    for d, col in (("approved", SHADES[1]), ("changed", SHADES[2]), ("deleted", SHADES[5])):
        v = np.array([100 * out["dec"][k][1][d] / out["dec"][k][0] for k in KINDS])
        ax.barh(range(len(KINDS)), v, left=left, color=col, height=0.6, label=d.capitalize())
        left += v
    ax.set_yticks(range(len(KINDS)), KINDS)
    ax.invert_yaxis()
    ax.set_xlabel("Share of the AI comments of this kind (per cent)")
    ax.set_xlim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for p_ in range(1, 10):
        gh = [c["gain"] for c in classes if c["pair"] == p_ and c["arm"] == "helper"][0]
        go = [c["gain"] for c in classes if c["pair"] == p_ and c["arm"] == "other"][0]
        ax.plot([go, gh], [p_, p_], color=SHADES[3], lw=2, zorder=1)
        ax.scatter([go], [p_], color=SHADES[4], s=26, zorder=2, label="Other class" if p_ == 1 else None)
        ax.scatter([gh], [p_], color=ACCENT, s=26, zorder=2, label="Checked-helper class" if p_ == 1 else None)
    ax.set_yticks(range(1, 10), [f"Pair {p_}" for p_ in range(1, 10)])
    ax.invert_yaxis()
    ax.set_xlabel("Gain in the writing test (points of 100), class mean")
    ax.set_xlim(0, 18)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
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
