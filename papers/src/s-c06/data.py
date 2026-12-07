"""Made-up data of the study of the order of work with an AI assistant (s-c06). Every number is invented for the game Proof, Please!

src/make_papers.py runs this file. It makes 240 students in four schools, half drawn by lot to think first and half to
ask first, their texts, their requests to the assistant and a surprise quiz one week later, and writes students.csv,
tables.json and the figures next to it.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
G = ("think", "ask")
NAMES = {"think": "Think first", "ask": "Ask first"}
QUIZ = {"think": 0.68, "ask": 0.49}
TEXT = {"think": 6.9, "ask": 7.0}
REQ = {"think": 4, "ask": 9}
WHOLE_FIRST = 71
# the twelve key ideas of the two pages of sources; F = a fact, R = a reason or link between facts
IDEAS = [("The harbor began as a fishing beach below Lantern Hill", "F"), ("A storm broke the wooden piers, so the first stone pier was built", "R"),
         ("The lantern on the hill guided boats and gave the hill its name", "R"), ("The salt trade made the harbor rich", "F"),
         ("The shopkeepers formed a guild to keep weights fair", "R"), ("Flood Street is named after the great flood", "F"),
         ("After the flood, the city built the sea wall", "R"), ("The arcades let traders sell in the rain", "R"),
         ("The old mill ground grain that came in by ship", "F"), ("Dock workers lived under cheap tin roofs", "F"),
         ("The river filled the old harbor with mud, so the harbor moved to deeper water", "R"),
         ("Today the harbor serves mainly ferries and small boats", "F")]
FIRST_KINDS = ["Write the whole text", "Write a part of the text", "Explain or summarise the sources", "Check or improve my text or plan",
               "Other"]


def hit(values, target, lo, hi):
    v = np.clip(np.round(values), lo, hi).astype(int)
    need = int(round(target * len(v))) - v.sum()
    order = np.argsort(v) if need > 0 else np.argsort(-v)
    i = 0
    while need != 0:
        j = order[i % len(v)]
        if lo <= v[j] + np.sign(need) <= hi:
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


def make(seed=2636):
    rng = np.random.default_rng(seed)
    students = []
    for school in range(1, 5):
        for cls in range(2):  # two classes of 30 in each school; lots within each class
            arms = ["think"] * 15 + ["ask"] * 15
            arms = [arms[i] for i in rng.permutation(30)]
            for a in arms:
                students.append({"student": f"H{len(students) + 1:03d}", "school": school, "class": f"{school}{'ab'[cls]}", "arm": a,
                                 "age": int(rng.choice([16, 17, 18], p=[0.36, 0.42, 0.22])), "girl": bool(rng.random() < 0.52),
                                 "grade": float(np.clip(np.round(rng.normal(6.8, 1.2) * 2) / 2, 3, 10)), "keen": rng.normal(0, 1),
                                 "school_eff": [0.03, -0.02, 0.0, -0.01][school - 1]})
    for s in students:
        s["quiz_taken"] = bool(rng.random() > 0.035)
    # requests and the first request
    ask = [s for s in students if s["arm"] == "ask"]
    whole = set(rng.choice(len(ask), WHOLE_FIRST, replace=False))
    for i, s in enumerate(ask):
        if i in whole:
            s["first"] = FIRST_KINDS[0]
        else:
            s["first"] = FIRST_KINDS[1 + rng.choice(4, p=[0.33, 0.37, 0.18, 0.12])]
    for s in students:
        if s["arm"] == "think":
            s["first"] = FIRST_KINDS[rng.choice(5, p=[0.08, 0.22, 0.12, 0.50, 0.08])]
    for a in G:
        mine = [s for s in students if s["arm"] == a]
        raw = np.array([REQ[a] + (1.5 if s["first"] == FIRST_KINDS[0] else 0) + rng.normal(0, 1.8 if a == "think" else 3.0) for s in mine])
        for s, x in zip(mine, hit(raw - raw.mean() + REQ[a], REQ[a], 1 if a == "ask" else 0, 30)):
            s["requests"] = int(x)
    # share of the text's words taken from the assistant
    for s in students:
        if s["arm"] == "ask":
            base = 0.80 if s["first"] == FIRST_KINDS[0] else 0.55
        else:
            base = 0.42 if s["first"] in FIRST_KINDS[:2] else 0.30
        s["taken"] = float(np.clip(base + rng.normal(0, 0.12), 0.0, 1.0))
    # ideas in the outline (think first only)
    for s in students:
        s["outline"] = int(np.clip(np.round(6.2 + 1.0 * (s["grade"] - 6.8) + 0.8 * s["keen"] + rng.normal(0, 1.4)), 1, 12)) if s["arm"] == "think" else None
    # quiz: twelve questions, right or wrong
    pq = {}
    for a in G:
        mine = [s for s in students if s["arm"] == a and s["quiz_taken"]]
        if a == "think":
            raw = np.array([12 * QUIZ[a] + 0.35 * (s["outline"] - 6.2) + 0.6 * (s["grade"] - 6.8) + 12 * s["school_eff"] + rng.normal(0, 1.4) for s in mine])
        else:
            raw = np.array([12 * QUIZ[a] - 1.0 * (s["first"] == FIRST_KINDS[0]) + 0.7 * (s["grade"] - 6.8) + 0.6 * s["keen"] + 12 * s["school_eff"]
                            + rng.normal(0, 1.6) for s in mine])
        n_right = hit(raw - raw.mean() + 12 * QUIZ[a], 12 * QUIZ[a], 0, 12)
        for s, k in zip(mine, n_right):
            s["quiz"] = int(k)
    # which questions: reasons favour the think-first group more than facts
    for s in students:
        if not s["quiz_taken"]:
            s["quiz"], s["answers"] = None, None
            continue
        w = np.array([1.0 if t == "F" else (0.78 if s["arm"] == "ask" else 0.98) for _, t in IDEAS]) * np.exp(rng.normal(0, 0.35, 12))
        right = np.zeros(12, int)
        right[np.argsort(-w)[:s["quiz"]]] = 1
        s["answers"] = right
    # text marks, mean of two markers in half points
    for a in G:
        mine = [s for s in students if s["arm"] == a]
        raw = np.array([2 * (TEXT[a] + 0.35 * (s["grade"] - 6.8) + 0.4 * (s["taken"] - 0.5) + rng.normal(0, 0.9)) for s in mine])
        for s, x in zip(mine, hit(raw - raw.mean() + 2 * TEXT[a], 2 * TEXT[a], 2, 20)):
            s["text"] = x / 2
    # the form right after the session (1 to 5)
    for s in students:
        s["hard"] = int(np.clip(np.round((3.5 if s["arm"] == "think" else 2.6) + rng.normal(0, 0.9)), 1, 5))
        s["learned"] = int(np.clip(np.round((3.3 if s["arm"] == "think" else 3.4) + rng.normal(0, 0.9)), 1, 5))
        s["own"] = int(np.clip(np.round((3.9 if s["arm"] == "think" else 2.8) - 1.2 * (s["taken"] - 0.5) + rng.normal(0, 0.8)), 1, 5))
    # minutes of each request during the 30 minutes
    for s in students:
        if s["arm"] == "think":
            s["minutes"] = np.sort(rng.uniform(10, 30, s["requests"]))
        else:
            first = rng.uniform(0, 2)
            s["minutes"] = np.sort(np.concatenate([[first], rng.uniform(first, 30, s["requests"] - 1)]))
    return students


def main():
    students = make()
    t, out = {}, {}
    took = [s for s in students if s["quiz"] is not None]

    def per(f):
        return [f(g) for g in G]
    t["baseline"] = table("The two groups before the study.", ["", *NAMES.values()], [
        ["Students"] + per(lambda g: str(sum(s["arm"] == g for s in students))),
        ["Girls"] + per(lambda g: f"{100 * np.mean([s['girl'] for s in students if s['arm'] == g]):.0f}%"),
        ["Age 16 / 17 / 18"] + per(lambda g: " / ".join(str(sum(s["arm"] == g and s["age"] == a for s in students)) for a in (16, 17, 18))),
        ["History grade of the last term, mean (SD)"] + per(lambda g: f"{np.mean([s['grade'] for s in students if s['arm'] == g]):.2f} "
                                                                   f"({np.std([s['grade'] for s in students if s['arm'] == g], ddof=1):.2f})")],
        "History grade: from the school reports, on the city's scale from 1 to 10.")
    out["grade"] = {g: np.mean([s["grade"] for s in students if s["arm"] == g]) for g in G}

    # main results
    tm = {g: [s["text"] for s in students if s["arm"] == g] for g in G}
    qz = {g: [100 * s["quiz"] / 12 for s in took if s["arm"] == g] for g in G}
    rq = {g: [s["requests"] for s in students if s["arm"] == g] for g in G}
    tk = {g: [100 * s["taken"] for s in students if s["arm"] == g] for g in G}
    d_text, d_quiz, d_req, d_taken = (diff_ci(x["think"], x["ask"]) for x in (tm, qz, rq, tk))
    out.update(text={g: np.mean(tm[g]) for g in G}, quiz={g: np.mean(qz[g]) for g in G}, quiz_n={g: len(qz[g]) for g in G},
               req={g: np.mean(rq[g]) for g in G}, req_median={g: np.median(rq[g]) for g in G}, taken={g: np.mean(tk[g]) for g in G},
               d_text=d_text, d_quiz=d_quiz, d_req=d_req, d_taken=d_taken)
    out["quiz_right"] = {g: np.mean([s["quiz"] for s in took if s["arm"] == g]) for g in G}
    y = np.array([100 * s["quiz"] / 12 for s in took])
    h = np.array([s["arm"] == "think" for s in took], float)
    gr = np.array([s["grade"] for s in took])
    S = [np.array([s["school"] == k for s in took], float) for k in (2, 3, 4)]
    b, se = regress(y, [h, gr] + S)
    out["adj"] = (b[1], b[1] - 1.96 * se[1], b[1] + 1.96 * se[1])
    t["results"] = table("The text, the requests and the quiz one week later.", ["", *NAMES.values(), "Difference (95% interval)"], [
        ["Text, mark from 1 to 10"] + [f"{np.mean(tm[g]):.1f}" for g in G] + [ci(*d_text, d=2)],
        ["Requests to the assistant, mean (median)"] + [f"{np.mean(rq[g]):.1f} ({np.median(rq[g]):.0f})" for g in G] + [ci(*d_req)],
        ["Words of the text taken from the assistant, mean"] + [f"{np.mean(tk[g]):.0f}%" for g in G] + [ci(*d_taken, d=0)],
        ["Students who took the quiz"] + [str(len(qz[g])) for g in G] + [""],
        ["Quiz one week later: key ideas remembered, mean"] + [f"{np.mean(qz[g]):.0f}% ({out['quiz_right'][g]:.1f} of 12)" for g in G] + [ci(*d_quiz)],
        ["Quiz, adjusted for the history grade and the school", "", "", ci(*out["adj"])]],
        "Difference: think first minus ask first. Text: mean of the marks of two teachers who did not know the groups. Quiz in percentage points.")

    # first requests
    rows = []
    out["first"] = {}
    for k in FIRST_KINDS:
        c = {g: sum(s["arm"] == g and s["first"] == k for s in students) for g in G}
        out["first"][k] = c
        rows.append([k] + [f"{c[g]} ({100 * c[g] / 120:.0f}%)" for g in G])
    t["first"] = table("The first request to the assistant.", ["First request", *NAMES.values()], rows,
                       "Sorted by two of the authors from the records of the assistant; think first: the first request after the ten minutes of thinking.")

    # quiz by kind of question and by question
    rows = []
    out["kind"] = {}
    for kind, name in (("F", "Facts (6 questions)"), ("R", "Reasons and links (6 questions)")):
        idx = [i for i, (_, k) in enumerate(IDEAS) if k == kind]
        v = {g: [100 * np.mean(s["answers"][idx]) for s in took if s["arm"] == g] for g in G}
        d = diff_ci(v["think"], v["ask"])
        out["kind"][kind] = ({g: np.mean(v[g]) for g in G}, d)
        rows.append([name] + [f"{np.mean(v[g]):.0f}%" for g in G] + [ci(*d)])
    out["per_q"] = {g: [100 * np.mean([s["answers"][i] for s in took if s["arm"] == g]) for i in range(12)] for g in G}
    out["q_think_higher"] = int(sum(out["per_q"]["think"][i] > out["per_q"]["ask"][i] for i in range(12)))
    # subgroups
    ask_t = [s for s in took if s["arm"] == "ask"]
    wh = [100 * s["quiz"] / 12 for s in ask_t if s["first"] == FIRST_KINDS[0]]
    nw = [100 * s["quiz"] / 12 for s in ask_t if s["first"] != FIRST_KINDS[0]]
    out["whole"] = (len(wh), np.mean(wh), len(nw), np.mean(nw), diff_ci(nw, wh))
    rows.append(["Ask first: first request for the whole text (" + str(len(wh)) + ") / other first request (" + str(len(nw)) + ")", f"{np.mean(nw):.0f}% (other)",
                 f"{np.mean(wh):.0f}% (whole text)", ci(*diff_ci(nw, wh))])
    th_t = [s for s in took if s["arm"] == "think"]
    cut = np.percentile([s["outline"] for s in th_t], [33.3, 66.7])
    lowo = [s for s in th_t if s["outline"] <= cut[0]]
    hio = [s for s in th_t if s["outline"] > cut[1]]
    out["outline"] = (np.mean([s["outline"] for s in students if s["arm"] == "think"]), cut, len(lowo), np.mean([100 * s["quiz"] / 12 for s in lowo]),
                      len(hio), np.mean([100 * s["quiz"] / 12 for s in hio]),
                      np.corrcoef([s["outline"] for s in th_t], [s["quiz"] for s in th_t])[0, 1])
    rows.append([f"Think first: outline with {int(cut[0])} key ideas or fewer ({len(lowo)}) / more than {int(cut[1])} ({len(hio)})",
                 f"{out['outline'][3]:.0f}% (fewer)", f"{out['outline'][5]:.0f}% (more)", ""])
    medg = np.median([s["grade"] for s in took])
    out["halves"] = {}
    for name, f in (("lower", lambda s: s["grade"] <= medg), ("upper", lambda s: s["grade"] > medg)):
        v = {g: [100 * s["quiz"] / 12 for s in took if s["arm"] == g and f(s)] for g in G}
        d = diff_ci(v["think"], v["ask"])
        out["halves"][name] = ({g: (len(v[g]), np.mean(v[g])) for g in G}, d)
        rows.append([f"History grade {'up to' if name == 'lower' else 'above'} {medg:g}"] + [f"{np.mean(v[g]):.0f}%" for g in G] + [ci(*d)])
    t["quiz"] = table("The quiz by kind of question, and for some groups of students (key ideas remembered).", ["", *NAMES.values(), "Difference (95% interval)"],
                      rows, "Facts: what, where and who. Reasons and links: why one thing led to another. The rows on the first request and on the outline compare students "
                            "within one group; the columns there say which students are meant. History grade: halves at the median grade.")

    # by school
    rows = []
    out["school"] = {}
    for k in range(1, 5):
        v = {g: [100 * s["quiz"] / 12 for s in took if s["arm"] == g and s["school"] == k] for g in G}
        tx = {g: [s["text"] for s in students if s["arm"] == g and s["school"] == k] for g in G}
        d = np.mean(v["think"]) - np.mean(v["ask"])
        out["school"][k] = d
        rows.append([f"School {k}"] + [f"{np.mean(tx[g]):.1f}" for g in G] + [f"{np.mean(v[g]):.0f}%" for g in G] + [f"{d:+.0f}"])
    t["schools"] = table("Results by school (60 students each).", ["School", "Text: think first", "Text: ask first", "Quiz: think first", "Quiz: ask first",
                                                                  "Quiz difference (points)"], rows, "Means.", small=True)

    # the form
    rows = []
    out["form"] = {}
    for key, q in (("hard", "The task was hard"), ("learned", "I learned a lot about the harbor"), ("own", "The text is my own work")):
        v = {g: [s[key] for s in students if s["arm"] == g] for g in G}
        d = diff_ci(v["think"], v["ask"])
        out["form"][key] = ({g: np.mean(v[g]) for g in G}, d)
        rows.append([q] + [f"{np.mean(v[g]):.2f}" for g in G] + [ci(*d, d=2)])
    t["form"] = table("The students' answers right after the session, from 1 (not at all) to 5 (very much).", ["Statement", *NAMES.values(),
                                                                                                             "Difference (95% interval)"], rows,
                      "All 240 students filled in the form.")

    # requests by minute
    mins = {g: np.concatenate([s["minutes"] for s in students if s["arm"] == g]) for g in G}
    out["req_first10"] = {g: 100 * np.mean(mins[g] < 10) for g in G}
    out["req_total"] = {g: len(mins[g]) for g in G}
    # what the texts contained: length and key ideas, coded by two of the authors
    rng7 = np.random.default_rng(68)
    for s in students:
        s["words"] = int(np.clip(np.round(rng7.normal(405 if s["arm"] == "think" else 436, 45)), 220, 600))
        k = int(np.clip(np.round(rng7.normal(7.4 if s["arm"] == "think" else 7.9, 1.5)), 2, 12))
        ideas = np.zeros(12, int)
        # ideas a student wrote about are more often the ones remembered, more so when the student wrote them alone
        w = np.ones(12) if s["answers"] is None else np.exp((1.1 if s["arm"] == "think" else 0.35) * s["answers"])
        ideas[rng7.choice(12, k, replace=False, p=w / w.sum())] = 1
        s["in_text"] = ideas
    rows = []
    out["texts"] = {}
    for g in G:
        mine = [s for s in students if s["arm"] == g]
        mt = [s for s in mine if s["quiz"] is not None]
        inside = sum(int(s["in_text"].sum()) for s in mt)
        rem_in = sum(int((s["in_text"] * s["answers"]).sum()) for s in mt)
        out_ = sum(int((1 - s["in_text"]).sum()) for s in mt)
        rem_out = sum(int(((1 - s["in_text"]) * s["answers"]).sum()) for s in mt)
        out["texts"][g] = (np.mean([s["words"] for s in mine]), np.mean([s["in_text"].sum() for s in mine]), 100 * rem_in / inside, 100 * rem_out / out_)
    t["texts"] = table("What the texts contained, and what the students remembered of it.", ["", *NAMES.values()], [
        ["Length of the text, words (mean)"] + [f"{out['texts'][g][0]:.0f}" for g in G],
        ["Key ideas in the text, of 12 (mean)"] + [f"{out['texts'][g][1]:.1f}" for g in G],
        ["Key ideas that were in the student's own text: remembered in the quiz"] + [f"{out['texts'][g][2]:.0f}%" for g in G],
        ["Key ideas that were not in the student's own text: remembered in the quiz"] + [f"{out['texts'][g][3]:.0f}%" for g in G]],
        "Key ideas in the text: counted by two of the authors with the list in Appendix A. The last two rows: students who took the quiz.")
    # double marking of the quiz answers
    n_ans = 12 * len(took)
    out["quiz_marking"] = (n_ans, int(rng7.binomial(n_ans, 0.021)))
    # the plan: expected spread of the quiz from a trial quiz with two classes the year before
    PLAN_SD = 18
    out["plan"] = (PLAN_SD, 1.96 * PLAN_SD * np.sqrt(2 / 120), (d_quiz[2] - d_quiz[1]) / 2,
                   np.std([100 * s["quiz"] / 12 for s in took], ddof=1))
    # markers
    rng = np.random.default_rng(66)
    tt = np.array([s["text"] for s in students])
    m1, m2 = tt + rng.normal(0, 0.45, len(tt)), tt + rng.normal(0, 0.45, len(tt))
    out["markers"] = (np.corrcoef(m1, m2)[0, 1], int(np.sum(np.abs(np.round(m1) - np.round(m2)) >= 2)))

    with (HERE / "students.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student", "school", "class", "group", "age", "girl", "history_grade", "first_request", "requests", "taken_share", "outline_ideas",
                    "text_mark", "quiz_right", "hard", "learned", "own"])
        for s in students:
            w.writerow([s["student"], s["school"], s["class"], s["arm"], s["age"], s["girl"], s["grade"], s["first"], s["requests"], round(s["taken"], 3),
                        "" if s["outline"] is None else s["outline"], s["text"], "" if s["quiz"] is None else s["quiz"], s["hard"], s["learned"], s["own"]])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    bins = np.arange(-0.5, 13, 1)
    for g, col, off in (("think", ACCENT, -0.2), ("ask", SHADES[4], 0.2)):
        c = np.histogram([s["quiz"] for s in took if s["arm"] == g], bins=bins)[0]
        ax.bar(np.arange(13) + off, c, width=0.4, color=col, label=f"{NAMES[g]}: mean {out['quiz'][g]:.0f}%")
    ax.set_xticks(range(13))
    ax.set_xlabel("Quiz one week later: key ideas remembered (of 12)")
    ax.set_ylabel("Students")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    order = list(range(12))
    x = np.arange(12)
    ax.bar(x - 0.2, [out["per_q"]["think"][i] for i in order], width=0.4, color=ACCENT, label="Think first")
    ax.bar(x + 0.2, [out["per_q"]["ask"][i] for i in order], width=0.4, color=SHADES[4], label="Ask first")
    ax.set_xticks(x, [f"Q{i + 1}\n{IDEAS[i][1]}" for i in order], fontsize=7.5)
    ax.set_ylabel("Students who answered right (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=7.5, ncol=2, loc="upper right")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    bins = np.arange(0, 31, 1)
    for g, col in (("ask", SHADES[4]), ("think", ACCENT)):
        c = np.histogram(mins[g], bins=bins)[0]
        ax.step(bins[:-1], c, where="post", color=col, lw=1.8, label=NAMES[g])
    ax.axvline(10, color=SHADES[3], lw=0.8, ls="--")
    ax.text(10.3, ax.get_ylim()[1] * 0.9, "end of the ten minutes of thinking", fontsize=7.5)
    ax.set_xlabel("Minute of the session")
    ax.set_ylabel("Requests (all students)")
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    jit = np.random.default_rng(67)
    ax.scatter([s["outline"] + jit.uniform(-0.2, 0.2) for s in th_t], [s["quiz"] + jit.uniform(-0.2, 0.2) for s in th_t], s=12, color=ACCENT, alpha=0.7)
    ax.axhline(out["quiz_right"]["ask"], color=SHADES[4], ls="--", lw=1)
    ax.text(11.8, out["quiz_right"]["ask"] - 0.8, "mean of the ask-first group", fontsize=7.5, ha="right")
    ax.set_xlabel("Key ideas in the handwritten outline (of 12)")
    ax.set_ylabel("Quiz: key ideas\nremembered (of 12)")
    ax.set_xlim(0, 12.5)
    ax.set_ylim(-0.5, 12.5)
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
