"""Made-up data of the breath-holding study (s-b01). Every patient, worker and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes patients.csv, staff.csv, tables.json and the figures next to this file,
so that every table and figure in the paper comes from the same made-up data.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ACCENT, DARK, SHADES, pct, plt, save_figure, save_tables, table, wilson  # noqa: E402

CUTS = [10, 15, 20, 25, 30, 35, 40, 45, 50]
VERSIONS = [("Version 1 and 2: 10 seconds", 10), ("Version 3: 12 seconds", 12), ("Version 4: 20 seconds", 20)]


def sorted_times(rng, parts):
    out = []
    for p in parts:
        out += list(p) if isinstance(p, list) else sorted(int(v) for v in rng.integers(p[0], p[1] + 1, p[2]))
    return out


def make():
    rng = np.random.default_rng(2021)
    # best breath-holding times, in whole seconds, from shortest to longest
    pt = sorted_times(rng, [[6, 7, 8, 9, 9], (11, 17, 9), (18, 30, 16), [31, 31], (32, 70, 29), [74]])
    st = sorted_times(rng, [[17], (20, 43, 18), [44, 44], (45, 88, 19)])
    assert len(pt) == 62 and len(st) == 40 and pt == sorted(pt) and st == sorted(st)

    n = 62
    ill = rng.normal(0, 1, n)
    age = np.clip(np.round(rng.normal(53, 15, n)), 19, 81).astype(int)
    women = np.zeros(n, bool)
    women[rng.choice(n, 29, replace=False)] = True
    smoker = np.zeros(n, bool)
    smoker[rng.choice(n, 9, replace=False)] = True
    lung = np.zeros(n, bool)
    lung[rng.choice(n, 7, replace=False)] = True
    days = np.clip(np.round(rng.normal(4.6, 1.9, n)), 1, 9).astype(int)
    most_ill = list(np.argsort(-ill)[:5])
    oxygen = np.clip(np.round(97.4 - 1.0 * ill + rng.normal(0, 0.8, n)), 95, 99).astype(int)
    oxygen[most_ill] = 94
    breath_rate = np.clip(np.round(17 + 2.4 * ill + rng.normal(0, 1.5, n)), 12, 28).astype(int)
    for k, i in enumerate(sorted(most_ill, key=lambda i: -ill[i])):
        breath_rate[i] = [27, 25, 24, 24, 22][k]
    temp = np.round(37.6 + 0.5 * ill + rng.normal(0, 0.3, n), 1)
    score = np.clip(np.round(4.6 + 1.7 * ill + rng.normal(0, 1.0, n)), 0, 10).astype(int)

    best = np.zeros(n, int)
    for rank, i in enumerate(sorted(most_ill, key=lambda i: -ill[i])):
        best[i] = pt[rank]
    rest = [i for i in range(n) if i not in most_ill]
    hold = {i: -0.7 * ill[i] - 0.025 * (age[i] - 53) - 0.45 * smoker[i] - 0.45 * lung[i] + rng.normal(0, 0.75) for i in rest}
    for t, i in zip(pt[5:], sorted(rest, key=lambda i: hold[i])):
        best[i] = t

    def tries(b):
        drop = 0 if rng.random() < 0.15 else int(abs(round(rng.normal(3.5, 3))))
        other = max(3, b - drop)
        return (other, b) if rng.random() < 0.6 else (b, other)

    t1, t2 = zip(*[tries(b) for b in best])
    stop_reason = [""] * n
    for k, i in enumerate(sorted(most_ill, key=lambda i: -ill[i])):
        stop_reason[i] = "cough" if k in (1, 3) else "needed to breathe"
    long_ = [i for i in rest]
    p_cough = np.array([1 / (1 + np.exp(-(ill[i] * 1.1 - 1.3))) for i in long_])
    cough_after = np.zeros(n, bool)
    cough_after[rng.choice(long_, 13, replace=False, p=p_cough / p_cough.sum())] = True
    later_o2 = np.zeros(n, bool)
    later_o2[sorted(most_ill, key=lambda i: -ill[i])[:3]] = True
    p_o2 = np.array([np.exp(1.6 * ill[i]) for i in rest])
    later_o2[rng.choice(rest, 6, replace=False, p=p_o2 / p_o2.sum())] = True
    stay = np.clip(np.round(5.5 + 2.2 * ill + 3.5 * later_o2 + rng.normal(0, 1.4, n)), 2, 21).astype(int)
    heard = np.zeros(n, bool)
    heard[rng.choice(n, 41, replace=False)] = True
    tried_home = np.zeros(n, bool)
    tried_home[rng.choice(np.flatnonzero(heard), 11, replace=False)] = True
    waited = np.zeros(n, bool)
    waited[rng.choice(np.flatnonzero(tried_home), 4, replace=False)] = True
    order = rng.permutation(n)
    patients = []
    for k, i in enumerate(order, 1):
        patients.append({"id": f"P{k:02d}", "age": int(age[i]), "sex": "F" if women[i] else "M", "days": int(days[i]), "oxygen": int(oxygen[i]),
                         "breath_rate": int(breath_rate[i]), "temp": float(temp[i]), "score": int(score[i]), "smoker": bool(smoker[i]),
                         "lung": bool(lung[i]), "try1": int(t1[i]), "try2": int(t2[i]), "best": int(best[i]), "stop": stop_reason[i] or "needed to breathe",
                         "cough_before_10": stop_reason[i] == "cough", "cough_after": bool(cough_after[i]), "later_oxygen": bool(later_o2[i]),
                         "stay": int(stay[i]), "heard": bool(heard[i]), "tried_home": bool(tried_home[i]), "waited": bool(waited[i])})

    m = 40
    s_age = np.clip(np.round(rng.normal(40, 10, m)), 22, 63).astype(int)
    s_women = np.zeros(m, bool)
    s_women[rng.choice(m, 26, replace=False)] = True
    s_smoker = np.zeros(m, bool)
    s_smoker[rng.choice(m, 5, replace=False)] = True
    s_lung = np.zeros(m, bool)
    s_lung[rng.choice(m, 2, replace=False)] = True
    s_hold = -0.03 * (s_age - 40) - 0.5 * s_smoker - 0.5 * s_lung + rng.normal(0, 0.8, m)
    s_best = np.zeros(m, int)
    for t, i in zip(st, np.argsort(s_hold)):
        s_best[i] = t
    s_t = [tries(b) for b in s_best]
    s_cough = np.zeros(m, bool)
    s_cough[rng.choice(m, 1)] = True
    s_jobs = rng.choice(["nurse", "doctor", "cleaner", "porter", "office worker", "kitchen worker", "lab worker"], m,
                        p=[0.35, 0.15, 0.1, 0.1, 0.12, 0.08, 0.1])
    staff = []
    for k in range(m):
        staff.append({"id": f"S{k + 1:02d}", "age": int(s_age[k]), "sex": "F" if s_women[k] else "M", "job": str(s_jobs[k]),
                      "oxygen": int(np.clip(round(98 + rng.normal(0, 0.7)), 96, 99)), "breath_rate": int(np.clip(round(14 + rng.normal(0, 1.5)), 11, 18)),
                      "smoker": bool(s_smoker[k]), "lung": bool(s_lung[k]), "try1": int(s_t[k][0]), "try2": int(s_t[k][1]), "best": int(s_best[k]),
                      "cough_after": bool(s_cough[k])})
    return patients, staff


def med(v):
    return float(np.median(v))


def iqr(v):
    q1, q3 = np.percentile(v, [25, 75])
    return f"{np.median(v):.0f} ({q1:.0f} to {q3:.0f})"


def ols(y, cols):
    x = np.column_stack([np.ones(len(y))] + cols)
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    resid = y - x @ beta
    s2 = resid @ resid / (len(y) - x.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(x.T @ x)))
    return beta, se


def passed(p):
    return p["best"] > 10 and not p["cough_before_10"]


def tables(P, S):
    t = {}
    t["flow"] = table("From screening to analysis.", ["Step", "Patients", "Hospital workers"], [
        ["Screened", "214 adults on the harbor flu ward", "47 volunteers"],
        ["Not eligible", "143: needed extra oxygen (88), lab test older than five days (26), could not sit for ten minutes (21), could not give consent (8)",
         "7: no negative lab test in the last two days (5), symptoms of a cold (2)"],
        ["Eligible and asked", "71", "40"], ["Declined", "9: too tired (5), did not want to (3), moved to another ward before the test (1)", "0"],
        ["Took part and analysed", "62", "40"]],
        "Patients were screened every weekday from 2 November 2020 to 29 January 2021.", widths=[22, 48, 30])

    def row(label, fp, fs):
        return [label, fp(P), fs(S)]
    share = lambda xs, key: f"{sum(x[key] for x in xs)} ({100 * sum(x[key] for x in xs) / len(xs):.0f}%)"
    t["people"] = table("The people in the study.", ["", "Patients (n = 62)", "Hospital workers (n = 40)"], [
        row("Age in years, median (middle half)", lambda x: iqr([p["age"] for p in x]), lambda x: iqr([p["age"] for p in x])),
        row("Age range in years", lambda x: f"{min(p['age'] for p in x)} to {max(p['age'] for p in x)}", lambda x: f"{min(p['age'] for p in x)} to {max(p['age'] for p in x)}"),
        row("Women", lambda x: f"{sum(p['sex'] == 'F' for p in x)} ({100 * sum(p['sex'] == 'F' for p in x) / len(x):.0f}%)",
            lambda x: f"{sum(p['sex'] == 'F' for p in x)} ({100 * sum(p['sex'] == 'F' for p in x) / len(x):.0f}%)"),
        row("Smoke now", lambda x: share(x, "smoker"), lambda x: share(x, "smoker")),
        row("Long-term lung illness", lambda x: share(x, "lung"), lambda x: share(x, "lung")),
        row("Oxygen in the blood (%), median (range)", lambda x: f"{med([p['oxygen'] for p in x]):.0f} ({min(p['oxygen'] for p in x)} to {max(p['oxygen'] for p in x)})",
            lambda x: f"{med([p['oxygen'] for p in x]):.0f} ({min(p['oxygen'] for p in x)} to {max(p['oxygen'] for p in x)})"),
        row("Breaths per minute, median (middle half)", lambda x: iqr([p["breath_rate"] for p in x]), lambda x: iqr([p["breath_rate"] for p in x])),
        ["Days since first symptoms, median (range)", f"{med([p['days'] for p in P]):.0f} ({min(p['days'] for p in P)} to {max(p['days'] for p in P)})", "not ill"],
        ["Body temperature (degrees), median", f"{med([p['temp'] for p in P]):.1f}", "not measured"],
        ["Symptom score (0 to 10), median (middle half)", iqr([p["score"] for p in P]), "not ill"],
        ["Had heard of the breath message", share(P, "heard"), "not asked"],
        ["Had tried the breath message at home", share(P, "tried_home"), "not asked"]],
        "Middle half: the range from the 25th to the 75th percentile. Oxygen in the blood was read from a finger clip while seated, without extra oxygen.",
        widths=[44, 28, 28])

    k = sum(passed(p) for p in P)
    t["main"] = table("How many people would have been told that they are free of the virus.",
                      ["Group", "Held longer than 10 seconds without coughing", "Per cent (95% interval)"],
                      [["Patients with a positive lab test", f"{k} of 62", pct(k, 62)],
                       ["Hospital workers with a negative lab test", f"{sum(s['best'] > 10 for s in S)} of 40", pct(sum(s['best'] > 10 for s in S), 40)]],
                      "For the patients, every pass is a wrong answer of the message: all of them had the virus. Intervals: Wilson score method.")

    def summ(v):
        v = np.asarray(v)
        q1, q3 = np.percentile(v, [25, 75])
        return [f"{np.median(v):.0f}", f"{q1:.0f} to {q3:.0f}", f"{v.mean():.1f}", f"{v.min()} to {v.max()}"]
    t["times"] = table("Breath-holding times in seconds.", ["Group and try", "Median", "Middle half", "Mean", "Range"], [
        ["Patients, better try", *summ([p["best"] for p in P])], ["Patients, first try", *summ([p["try1"] for p in P])],
        ["Patients, second try", *summ([p["try2"] for p in P])], ["Workers, better try", *summ([s["best"] for s in S])],
        ["Workers, first try", *summ([s["try1"] for s in S])], ["Workers, second try", *summ([s["try2"] for s in S])]],
        "The main analysis uses the better of the two tries, as the study plan said.")

    short = sorted([p for p in P if p["best"] <= 10], key=lambda p: p["best"])
    t["short"] = table("The five patients who held their breath for less than 10 seconds.",
                       ["Patient", "Age", "Days ill", "Oxygen (%)", "Breaths per minute", "Better try (s)", "Why the try ended", "Later needed oxygen"],
                       [[p["id"], p["age"], p["days"], p["oxygen"], p["breath_rate"], p["best"], p["stop"], "yes" if p["later_oxygen"] else "no"] for p in short],
                       "All five had an oxygen level of 94%, the lowest in the study and the lowest allowed for taking part.")

    groups = [("All patients", P), ("Age under 40", [p for p in P if p["age"] < 40]), ("Age 40 to 59", [p for p in P if 40 <= p["age"] < 60]),
              ("Age 60 and over", [p for p in P if p["age"] >= 60]), ("Women", [p for p in P if p["sex"] == "F"]), ("Men", [p for p in P if p["sex"] == "M"]),
              ("Smoke now", [p for p in P if p["smoker"]]), ("Do not smoke", [p for p in P if not p["smoker"]]),
              ("Long-term lung illness", [p for p in P if p["lung"]]), ("No long-term lung illness", [p for p in P if not p["lung"]]),
              ("Ill for 1 to 3 days", [p for p in P if p["days"] <= 3]), ("Ill for 4 to 6 days", [p for p in P if 4 <= p["days"] <= 6]),
              ("Ill for 7 days or more", [p for p in P if p["days"] >= 7]), ("Oxygen 94%", [p for p in P if p["oxygen"] == 94]),
              ("Oxygen 95 to 96%", [p for p in P if 95 <= p["oxygen"] <= 96]), ("Oxygen 97 to 99%", [p for p in P if p["oxygen"] >= 97]),
              ("Symptom score 0 to 3", [p for p in P if p["score"] <= 3]), ("Symptom score 4 to 6", [p for p in P if 4 <= p["score"] <= 6]),
              ("Symptom score 7 to 10", [p for p in P if p["score"] >= 7])]
    t["groups"] = table("Breath-holding time and the message's verdict in groups of patients.",
                        ["Group", "Patients", "Median time (s)", "Held longer than 10 s", "Per cent"],
                        [[g, len(x), f"{med([p['best'] for p in x]):.0f}", sum(passed(p) for p in x), f"{100 * sum(passed(p) for p in x) / len(x):.0f}%"]
                         for g, x in groups if x], "Groups are small; the per cents are given to show the pattern, not as firm estimates.")

    rows = []
    for c in CUTS:
        mp = sum(p["best"] > c for p in P)
        fa = sum(s["best"] <= c for s in S)
        rows.append([f"{c} seconds", f"{mp} of 62 ({100 * mp / 62:.0f}%)", f"{fa} of 40 ({100 * fa / 40:.0f}%)"])
    t["cuts"] = table("What would happen with other time limits.",
                      ["Rule: 'if you hold longer than ..., you are free of the virus'", "Patients told they are free of the virus", "Healthy workers told they may have it"],
                      rows, "A good test would put few people in both columns at the same time. No time limit does.", widths=[40, 30, 30])

    y = np.array([p["best"] for p in P] + [s["best"] for s in S], float)
    grp = np.array([1] * 62 + [0] * 40, float)
    ag = np.array([p["age"] for p in P] + [s["age"] for s in S], float)
    fem = np.array([p["sex"] == "F" for p in P] + [s["sex"] == "F" for s in S], float)
    smk = np.array([p["smoker"] for p in P] + [s["smoker"] for s in S], float)
    lng = np.array([p["lung"] for p in P] + [s["lung"] for s in S], float)
    b0, s0 = ols(y, [grp])
    b1, s1 = ols(y, [grp, (ag - 45) / 10, fem, smk, lng])
    ci = lambda b, s: f"{b:+.1f} ({b - 1.96 * s:+.1f} to {b + 1.96 * s:+.1f})"
    t["model"] = table("Difference in breath-holding time between patients and workers, in seconds.",
                       ["Term", "Simple comparison", "Taking age, sex, smoking and lung illness into account"],
                       [["Patient (compared with worker)", ci(b0[1], s0[1]), ci(b1[1], s1[1])], ["Each 10 years of age", "", ci(b1[2], s1[2])],
                        ["Woman (compared with man)", "", ci(b1[3], s1[3])], ["Smokes now", "", ci(b1[4], s1[4])], ["Long-term lung illness", "", ci(b1[5], s1[5])]],
                       "Linear regression of the better try on the terms shown, 102 people. Brackets: 95% interval. Plus: longer time; minus: shorter time.",
                       widths=[34, 28, 38])

    def frac(xs):
        return f"{sum(xs)} of {len(xs)}", pct(sum(xs), len(xs))
    non_smk = [p for p in P if not p["smoker"]]
    no_lung = [p for p in P if not p["lung"]]
    strict = [passed(p) and not p["cough_after"] for p in P]
    rows = [["Main analysis: better try, longer than 10 s, no cough in the first 10 s", *frac([passed(p) for p in P])],
            ["First try only", *frac([p["try1"] > 10 for p in P])], ["Second try only", *frac([p["try2"] > 10 for p in P])],
            ["Without patients who smoke", *frac([passed(p) for p in non_smk])], ["Without patients with long-term lung illness", *frac([passed(p) for p in no_lung])],
            ["Strict: also no cough in the 30 s after the try", *frac(strict)]]
    rows += [[f"Message {v.lower()}", *frac([p["best"] > s for p in P])] for v, s in VERSIONS[1:]]
    t["sens"] = table("The main result under other choices.", ["Analysis", "Patients told they are free of the virus", "Per cent (95% interval)"], rows,
                      "Every line counts patients who all had a positive lab test.", widths=[48, 24, 28])

    bands = [("10 s or less", lambda p: p["best"] <= 10), ("11 to 30 s", lambda p: 11 <= p["best"] <= 30), ("more than 30 s", lambda p: p["best"] > 30)]
    rows = []
    for name, f in bands:
        x = [p for p in P if f(p)]
        rows.append([name, len(x), f"{sum(p['later_oxygen'] for p in x)}", f"{med([p['stay'] for p in x]):.0f}"])
    rows.append(["All patients", 62, f"{sum(p['later_oxygen'] for p in P)}", f"{med([p['stay'] for p in P]):.0f}"])
    t["course"] = table("What happened to the patients later, by breath-holding time.", ["Better try", "Patients", "Later needed extra oxygen", "Median days in hospital"],
                        rows, "Extra oxygen and days in hospital up to discharge. This table describes the patients; it is not a test of whether breath-holding predicts the course.")

    d = np.array([p["try2"] - p["try1"] for p in P])
    ds = np.array([s["try2"] - s["try1"] for s in S])
    flips = sum((p["try1"] > 10) != (p["try2"] > 10) for p in P)
    r_p = np.corrcoef([p["try1"] for p in P], [p["try2"] for p in P])[0, 1]
    r_s = np.corrcoef([s["try1"] for s in S], [s["try2"] for s in S])[0, 1]
    t["repeat"] = table("How much the two tries of the same person differed.", ["", "Patients", "Hospital workers"], [
        ["Correlation between first and second try", f"{r_p:.2f}", f"{r_s:.2f}"],
        ["Second try minus first try, mean (s)", f"{d.mean():+.1f}", f"{ds.mean():+.1f}"],
        ["Absolute difference, median (s)", f"{np.median(np.abs(d)):.0f}", f"{np.median(np.abs(ds)):.0f}"],
        ["Absolute difference, largest (s)", f"{np.abs(d).max()}", f"{np.abs(ds).max()}"],
        ["Both tries exactly the same", f"{sum(d == 0)}", f"{sum(ds == 0)}"],
        ["Second try was the better one", f"{sum(d > 0)}", f"{sum(ds > 0)}"],
        ["Verdict at 10 s differs between the tries", f"{flips}", f"{sum((s['try1'] > 10) != (s['try2'] > 10) for s in S)}"]], "")

    yesno = lambda b: "yes" if b else "no"
    t["patients"] = table("Every patient in the study.", ["Patient", "Age", "Sex", "Days ill", "Oxygen %", "Breaths /min", "Try 1 (s)", "Try 2 (s)",
                                                          "Better (s)", "Passed message", "Cough after", "Later oxygen"],
                          [[p["id"], p["age"], p["sex"], p["days"], p["oxygen"], p["breath_rate"], p["try1"], p["try2"], p["best"],
                            yesno(passed(p)), yesno(p["cough_after"]), yesno(p["later_oxygen"])] for p in P],
                          "Passed message: held longer than 10 seconds without coughing in the first 10 seconds. Cough after: coughed in the 30 seconds after a try. "
                          "Later oxygen: needed extra oxygen later during the stay. Ages are given as recorded; no patient can be recognised from them.",
                          small=True, widths=[9, 7, 6, 8, 9, 9, 8, 8, 9, 10, 9, 9])
    t["staff"] = table("Every hospital worker in the study.", ["Worker", "Age", "Sex", "Job", "Oxygen %", "Breaths /min", "Smokes", "Try 1 (s)", "Try 2 (s)", "Better (s)"],
                       [[s["id"], s["age"], s["sex"], s["job"], s["oxygen"], s["breath_rate"], yesno(s["smoker"]), s["try1"], s["try2"], s["best"]] for s in S],
                       "All workers had a negative lab test in the two days before the measurement and no symptoms.", small=True, widths=[9, 7, 6, 16, 9, 10, 8, 9, 9, 9])

    rows = []
    for name, x in groups[1:]:
        k2 = sum(passed(p) and not p["cough_after"] for p in x)
        rows.append([name, len(x), f"{sum(passed(p) for p in x)}", f"{k2}", f"{sum(p['try1'] > 10 for p in x)}"])
    t["sens_groups"] = table("The main result and two other analyses in groups of patients.", ["Group", "Patients", "Main analysis", "Strict (no cough after)", "First try only"],
                             rows, "Numbers of patients whom the message would have told that they are free of the virus.")
    t["timing"] = table("Two nurses timing the same try: difference between their two times.", ["Difference", "Tries", "Per cent"],
                        [["0 seconds", "14", "70%"], ["1 second", "5", "25%"], ["2 seconds", "1", "5%"], ["3 seconds or more", "0", "0%"], ["All", "20", "100%"]],
                        "Twenty tries, from 10 patients and 10 workers, chosen on days when both study nurses were on duty. Times were noted in whole seconds.")
    home = [p for p in P if p["tried_home"]]
    t["home"] = table("Patients who had tried the breath message at home before coming to hospital.",
                      ["", "Patients"], [["Had heard of the message", f"{sum(p['heard'] for p in P)} of 62"],
                                         ["Had tried it at home", f"{len(home)} of 62"],
                                         ["Said they passed it at home", f"{len(home)} of {len(home)}"],
                                         ["Said that passing made them wait longer before a lab test", f"{sum(p['waited'] for p in P)} of {len(home)}"],
                                         ["Of those who tried it at home: passed it again in hospital", f"{sum(passed(p) for p in home)} of {len(home)}"]],
                      "Answers to questions 14 to 17 of the case form (Appendix C).")
    miss = k / 62
    rows = []
    for share in (1, 5, 10, 20):
        ill_n = 10 * share
        free_ill = round(ill_n * miss)
        rows.append([f"{share}%", ill_n, free_ill, ill_n - free_ill, 1000 - ill_n, f"{100 * free_ill / (free_ill + 1000 - ill_n):.1f}%"])
    t["per1000"] = table("What the breath test would do in 1,000 people, if it worked everywhere as it did in our study.",
                         ["Share of people with the virus", "People with the virus", "...told they are free of it", "...told they may have it",
                          "People without the virus", "Among all told 'free of the virus': share who have it"],
                         rows, f"Based on the {k} of 62 patients who passed and the 0 of 40 workers who failed. People without the virus are all counted as "
                         "told 'free of the virus', as all workers were. People at home are less ill than our patients, so the true number of people with the "
                         "virus who pass is likely to be even higher.", widths=[16, 14, 16, 16, 16, 22])
    t["timeline"] = table("The message and the study: a timeline.", ["When", "What happened"], [
        ["Spring 2020", "Harbor flu reaches the Harbor Lands. Lantern Hill Hospital opens the harbor flu ward (March)."],
        ["April 2020", "The first form of the breath message is seen in family chats."],
        ["Summer 2020", "Fewer cases. Versions 2 and 3 of the message appear."],
        ["October 2020", "Second wave. Patients on the ward say that they tested themselves by holding their breath. Version 4 appears."],
        ["19 October 2020", "Study plan filed with the review board."], ["28 October 2020", "Review board approves the study."],
        ["2 November 2020", "First patient takes part."], ["December 2020", "The hospital puts a notice on its public pages: the message did not come from it."],
        ["29 January 2021", "Last patient takes part (62nd)."],
        ["February 2021", "First results shared with the city's health office; a short summary is published by the hospital. Readers send questions (Appendix H)."],
        ["12 March 2021", "This paper is sent to the journal."]], "", widths=[22, 78])

    weeks = ["2 Nov", "9 Nov", "16 Nov", "23 Nov", "30 Nov", "7 Dec", "14 Dec", "21 Dec", "28 Dec", "4 Jan", "11 Jan", "18 Jan", "25 Jan"]
    screened = [12, 15, 18, 21, 22, 20, 19, 14, 13, 16, 17, 15, 12]
    eligible = [4, 5, 6, 7, 7, 6, 6, 4, 5, 5, 6, 5, 5]
    took = [3, 5, 5, 6, 6, 5, 5, 4, 4, 4, 6, 4, 5]
    assert sum(screened) == 214 and sum(eligible) == 71 and sum(took) == 62 and all(a <= b for a, b in zip(took, eligible))
    rows, start = [], 0
    for w, s, e, k2 in zip(weeks, screened, eligible, took):
        mine = P[start:start + k2]
        start += k2
        rows.append([w, s, e, k2, f"{mine[0]['id']} to {mine[-1]['id']}", sum(passed(p) for p in mine), f"{med([p['best'] for p in mine]):.0f}"])
    rows.append(["All 13 weeks", 214, 71, 62, "P01 to P62", k, f"{med([p['best'] for p in P]):.0f}"])
    t["weeks"] = table("Recruitment week by week.", ["Week starting", "Screened", "Eligible", "Took part", "Patients", "Passed the message's test", "Median time (s)"],
                       rows, "Weeks of 2020 and 2021. Patients are numbered in the order in which they took part.")
    lo, hi = min(s["age"] for s in S), max(s["age"] for s in S)
    pm = [p for p in P if lo <= p["age"] <= hi]
    t["matched"] = table(f"Patients and workers of the same ages ({lo} to {hi} years).", ["", "Patients", "Hospital workers"], [
        ["People", len(pm), len(S)], ["Age, median", f"{med([p['age'] for p in pm]):.0f}", f"{med([s['age'] for s in S]):.0f}"],
        ["Better try, median (s)", f"{med([p['best'] for p in pm]):.0f}", f"{med([s['best'] for s in S]):.0f}"],
        ["Better try, range (s)", f"{min(p['best'] for p in pm)} to {max(p['best'] for p in pm)}", f"{min(s['best'] for s in S)} to {max(s['best'] for s in S)}"],
        ["Held longer than 10 s without coughing", f"{sum(passed(p) for p in pm)} of {len(pm)}", f"{sum(s['best'] > 10 for s in S)} of {len(S)}"]],
        "Only patients whose age lies within the age range of the workers.")
    t["seen"] = table("Where the 41 patients who knew the message had seen it, and why those who tried it had trusted it.", ["Answer", "Patients"], [
        ["Where seen (41 patients who had heard of it)", ""], ["In a family chat", "27"], ["In a chat with friends or colleagues", "7"],
        ["In a public post", "4"], ["Told by another person", "3"], ["Why trusted (11 patients who had tried it)", ""],
        ["It named the hospital", "5"], ["So many people had sent it", "3"], ["It sounded logical", "2"], ["A family member asked me to do it", "1"]],
        "Free answers to questions 14 to 17, sorted into groups by two authors (GW and SA). One answer per patient: the first reason given.")
    rows = []
    for job in sorted({s["job"] for s in S}, key=lambda j: -sum(s["job"] == j for s in S)):
        x = [s for s in S if s["job"] == job]
        rows.append([job, len(x), f"{med([s['age'] for s in x]):.0f}", f"{med([s['best'] for s in x]):.0f}", min(s["best"] for s in x)])
    t["jobs"] = table("Hospital workers by job.", ["Job", "Workers", "Median age", "Median better try (s)", "Shortest better try (s)"], rows,
                      "Groups are small; the table only shows that every kind of worker held the breath for longer than 10 seconds.")

    rows = []
    for name, fp, fs in (("Under 40", lambda x: x["age"] < 40, lambda x: x["age"] < 40), ("40 to 59", lambda x: 40 <= x["age"] < 60, lambda x: 40 <= x["age"] < 60),
                         ("60 and over", lambda x: x["age"] >= 60, lambda x: x["age"] >= 60), ("Women", lambda x: x["sex"] == "F", lambda x: x["sex"] == "F"),
                         ("Men", lambda x: x["sex"] == "M", lambda x: x["sex"] == "M")):
        pp, ss = [p for p in P if fp(p)], [s for s in S if fs(s)]
        cells = []
        for c in (10, 20, 30, 40):
            a = f"{sum(p['best'] > c for p in pp)}/{len(pp)}"
            b = f"{sum(s['best'] <= c for s in ss)}/{len(ss)}" if ss else "none"
            cells.append(f"{a}; {b}")
        rows.append([name, *cells])
    t["cuts_groups"] = table("Other time limits within groups of age and sex.", ["Group", "10 s", "20 s", "30 s", "40 s"], rows,
                             "Each cell: patients told they are free of the virus (above the limit) / all patients in the group; then healthy workers told they may have "
                             "it (at or below the limit) / all workers in the group. No worker was 60 or older.")
    t["dictionary"] = table("The columns of the two data files.", ["Column", "Meaning", "Values"], [
        ["id", "Study number, in the order of taking part", "P01 to P62; S01 to S40"], ["age", "Age in years", "whole years"], ["sex", "Sex", "F, M"],
        ["days", "Days since the first symptoms (patients)", "1 to 9"], ["oxygen", "Oxygen level after five minutes of rest", "per cent"],
        ["breath_rate", "Breaths in one minute after five minutes of rest", "per minute"], ["temp", "Body temperature closest to the measurement (patients)", "degrees"],
        ["score", "Symptom score (patients)", "0 to 10"], ["smoker", "Smokes now", "True, False"], ["lung", "Long-term illness of the lungs", "True, False"],
        ["try1, try2", "Time of the first and the second try", "whole seconds"], ["best", "The better of the two tries", "whole seconds"],
        ["stop", "How the better try ended (patients)", "needed to breathe, cough"], ["cough_before_10", "Coughed in the first 10 seconds of the better try", "True, False"],
        ["cough_after", "Coughed in the 30 seconds after a try", "True, False"], ["later_oxygen", "Needed extra oxygen later during the stay", "True, False"],
        ["stay", "Days in hospital up to discharge", "days"], ["heard, tried_home, waited", "Answers to questions 14, 15 and 17 of the case form", "True, False"],
        ["job", "Job (workers)", "seven kinds"]], "patients.csv has one row per patient and staff.csv one row per worker.", widths=[22, 52, 26])

    rows = []
    for name, x in (("Had heard of the message", [p for p in P if p["heard"]]), ("Had not heard of it", [p for p in P if not p["heard"]]),
                    ("Had tried it at home", [p for p in P if p["tried_home"]]), ("Had not tried it at home", [p for p in P if not p["tried_home"]])):
        rows.append([name, len(x), f"{med([p['best'] for p in x]):.0f}", f"{med([p['age'] for p in x]):.0f}", f"{sum(passed(p) for p in x)} of {len(x)}"])
    t["heard"] = table("Breath-holding of patients who had or had not heard of the message.", ["Patients", "Number", "Median better try (s)", "Median age",
                                                                                                 "Passed the message's test"], rows, "")
    t["checklist"] = table("Every item of the analysis plan and where it is reported.", ["Item of the plan (Appendix F)", "Where in this paper"], [
        ["F.4 Main measure", "Section 3.2, Table 3"], ["F.5 (a) Share of workers who pass", "Section 3.2, Table 3"],
        ["F.5 (b) Breath-holding times", "Section 3.3, Table 4, Figures 2 and 3"], ["F.5 (c) Other time limits", "Section 3.7, Table 8, Figure 7; Appendix U"],
        ["F.5 (d) Groups of patients", "Section 3.5, Table 6, Figures 4 to 6; Appendix N"], ["F.5 (e) Agreement between the tries", "Section 3.8, Table 9, Figure 8"],
        ["F.5 (f) Patients and workers compared", "Section 3.6, Table 7; Appendices L and P"], ["F.5 (g) Later course", "Section 3.11, Table 12"],
        ["F.6 (1) and (2) First or second try only", "Section 3.10, Table 11"], ["F.6 (3) and (4) Without smokers, without lung illness", "Section 3.10, Table 11"],
        ["Added: strict rule about coughing", "Sections 3.9 and 3.10, Table 11"], ["Added: limits of 12 and 20 seconds", "Section 3.10, Table 11"],
        ["F.8 Patients who did not finish", "Appendix F (none)"]], "", widths=[50, 50])

    rows = []
    for name, x in (("Patients who passed", [p for p in P if passed(p)]), ("Patients who failed", [p for p in P if not passed(p)]),
                    ("Hospital workers", S)):
        during = sum(p.get("cough_before_10", False) for p in x)
        after = sum(p["cough_after"] for p in x)
        rows.append([name, len(x), during, after, len(x) - after - during if name != "Hospital workers" else len(x) - after])
    for name, f in (("Passed, symptom score 0 to 3", lambda p: p["score"] <= 3), ("Passed, symptom score 4 to 6", lambda p: 4 <= p["score"] <= 6),
                    ("Passed, symptom score 7 to 10", lambda p: p["score"] >= 7)):
        x = [p for p in P if passed(p) and f(p)]
        rows.append([name, len(x), 0, sum(p["cough_after"] for p in x), len(x) - sum(p["cough_after"] for p in x)])
    t["cough"] = table("Coughing during and after the tries.", ["Group", "People", "Coughed in the first 10 s", "Coughed in the 30 s after a try", "Did not cough"],
                       rows, "Patients who failed: two of the five ended the better try with a cough. The last three lines split the patients who passed by symptom score.")

    return t, {"plan_ci": pct(54, 60), "b_simple": (b0[1], s0[1]), "b_adj": (b1[1], s1[1]), "r_p": r_p, "r_s": r_s, "flips": flips}


def figures(P, S):
    # Figure 1: flow
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.axis("off")
    boxes = [(0.25, 0.9, "Adults on the harbor flu ward\n2 Nov 2020 to 29 Jan 2021: 214"), (0.25, 0.62, "Eligible and asked: 71"),
             (0.25, 0.34, "Took part: 62"), (0.25, 0.08, "Analysed: 62"), (0.75, 0.9, "Hospital workers who\nvolunteered: 47"),
             (0.75, 0.62, "Eligible: 40"), (0.75, 0.08, "Took part and analysed: 40")]
    side = [(0.58, 0.76, "Not eligible: 143"), (0.58, 0.48, "Declined: 9")]
    for x, y, s in boxes:
        ax.text(x, y, s, ha="center", va="center", fontsize=8, bbox=dict(boxstyle="square,pad=0.5", fc="white", ec=DARK))
    for x, y, s in side:
        ax.text(x, y, s, ha="center", va="center", fontsize=7.5, color=DARK, bbox=dict(boxstyle="square,pad=0.4", fc="#f3f3f3", ec="#999999"))
    for y0, y1 in ((0.83, 0.68), (0.56, 0.40), (0.28, 0.14)):
        ax.annotate("", (0.25, y1), (0.25, y0), arrowprops=dict(arrowstyle="->", color=DARK))
    for y0, y1 in ((0.83, 0.68), (0.56, 0.14)):
        ax.annotate("", (0.75, y1), (0.75, y0), arrowprops=dict(arrowstyle="->", color=DARK))
    for y in (0.76, 0.48):
        ax.annotate("", (0.47, y), (0.25, y), arrowprops=dict(arrowstyle="->", color="#999999"))
    ax.text(0.75 + 0.02, 0.76, "Not eligible: 7", fontsize=7.5, color=DARK, ha="left", va="center")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    save_figure(fig, HERE, "fig1.png")

    # Figure 2: every time
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    rng = np.random.default_rng(7)
    for row, (xs, name) in enumerate(((P, "Patients"), (S, "Workers"))):
        v = np.array([x["best"] for x in xs])
        ax.scatter(v, row + rng.uniform(-0.18, 0.18, len(v)), s=16, color=ACCENT if row == 0 else DARK, alpha=0.85, lw=0)
        ax.plot([np.median(v)] * 2, [row - 0.3, row + 0.3], color="#c0504d", lw=1.5)
    ax.axvline(10, color="#c0504d", ls="--", lw=1)
    ax.text(10.8, 1.42, "the message's limit: 10 s", fontsize=7.5, color="#c0504d")
    ax.set_yticks([0, 1], ["Patients\n(all with the virus)", "Hospital workers\n(none with the virus)"])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlim(0, 95)
    ax.set_xlabel("Breath-holding time, better of two tries (seconds)")
    save_figure(fig, HERE, "fig2.png")

    # Figure 3: share still holding
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    grid = np.arange(0, 96)
    for xs, name, col in ((P, "Patients", ACCENT), (S, "Hospital workers", DARK)):
        v = np.array([x["best"] for x in xs])
        ax.step(grid, [100 * (v > g).mean() for g in grid], where="post", color=col, label=name)
    ax.axvline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xlabel("Seconds")
    ax.set_ylabel("Still holding their\nbreath (per cent)")
    ax.legend(frameon=False, fontsize=8)
    ax.set_ylim(0, 102)
    save_figure(fig, HERE, "fig3.png")

    # Figure 4: time and oxygen
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    rng = np.random.default_rng(8)
    ox = np.array([p["oxygen"] for p in P]) + rng.uniform(-0.15, 0.15, len(P))
    v = np.array([p["best"] for p in P])
    ax.scatter(ox, v, s=18, color=[("#c0504d" if p["best"] <= 10 else ACCENT) for p in P], lw=0)
    ax.axhline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xticks([94, 95, 96, 97, 98, 99])
    ax.set_xlabel("Oxygen in the blood (per cent), finger clip")
    ax.set_ylabel("Breath-holding time (s)")
    save_figure(fig, HERE, "fig4.png")

    # Figure 5: time limits
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    cuts = np.arange(5, 61)
    ax.plot(cuts, [100 * np.mean([p["best"] > c for p in P]) for c in cuts], color=ACCENT, label="Patients told they are free of the virus")
    ax.plot(cuts, [100 * np.mean([s["best"] <= c for s in S]) for c in cuts], color=DARK, ls="--", label="Healthy workers told they may have it")
    ax.axvline(10, color="#c0504d", ls=":", lw=1)
    ax.set_xlabel("Time limit of the rule (seconds)")
    ax.set_ylabel("Per cent")
    ax.legend(frameon=False, fontsize=7.5, loc="center right")
    save_figure(fig, HERE, "fig5.png")

    # Figure 6: two tries
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    ax.scatter([p["try1"] for p in P], [p["try2"] for p in P], s=16, color=ACCENT, lw=0, label="Patients")
    ax.scatter([s["try1"] for s in S], [s["try2"] for s in S], s=16, color=DARK, lw=0, marker="s", label="Workers")
    ax.plot([0, 95], [0, 95], color="#999999", lw=0.8)
    ax.set_xlabel("First try (s)")
    ax.set_ylabel("Second try (s)")
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig6.png")

    # Figure 7: by age
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    bands = [(18, 39, "under 40"), (40, 59, "40 to 59"), (60, 99, "60 and over")]
    for k, (lo, hi, name) in enumerate(bands):
        for off, xs, col in ((-0.17, P, ACCENT), (0.17, S, DARK)):
            v = [x["best"] for x in xs if lo <= x["age"] <= hi]
            if v:
                ax.boxplot([v], positions=[k + off], widths=0.28, patch_artist=True, showfliers=True,
                           boxprops=dict(facecolor=col, alpha=0.35, color=col), medianprops=dict(color=col), whiskerprops=dict(color=col),
                           capprops=dict(color=col), flierprops=dict(markeredgecolor=col, markersize=3))
    ax.set_xticks(range(3), [b[2] for b in bands])
    ax.axhline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xlabel("Age in years (blue: patients, grey: hospital workers)")
    ax.set_ylabel("Breath-holding time (s)")
    save_figure(fig, HERE, "fig7.png")

    # Figure 8: by days ill
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    days = sorted({p["days"] for p in P})
    for d in days:
        v = [p["best"] for p in P if p["days"] == d]
        ax.scatter([d] * len(v), v, s=16, color=ACCENT, lw=0)
        ax.plot([d - 0.3, d + 0.3], [np.median(v)] * 2, color="#c0504d", lw=1.5)
    ax.axhline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xticks(days)
    ax.set_xlabel("Days since the first symptoms")
    ax.set_ylabel("Breath-holding time (s)")
    save_figure(fig, HERE, "fig8.png")


def more_figures(P, S):
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    for xs, name, col, mk in ((P, "Patients", ACCENT, "o"), (S, "Hospital workers", DARK, "s")):
        a = np.array([x["age"] for x in xs], float)
        v = np.array([x["best"] for x in xs], float)
        ax.scatter(a, v, s=14, color=col, marker=mk, lw=0, label=name)
        b = np.polyfit(a, v, 1)
        g = np.linspace(a.min(), a.max(), 10)
        ax.plot(g, np.polyval(b, g), color=col, lw=1)
    ax.axhline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xlabel("Age in years")
    ax.set_ylabel("Breath-holding time (s)")
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig9.png")

    rng = np.random.default_rng(9)
    for name, key, label in (("fig10.png", "score", "Symptom score (0 to 10)"), ("fig11.png", "breath_rate", "Breaths per minute at rest")):
        fig, ax = plt.subplots(figsize=(6.4, 2.6))
        x = np.array([p[key] for p in P], float) + rng.uniform(-0.15, 0.15, len(P))
        ax.scatter(x, [p["best"] for p in P], s=16, color=[("#c0504d" if p["best"] <= 10 else ACCENT) for p in P], lw=0)
        ax.axhline(10, color="#c0504d", ls="--", lw=1)
        ax.set_xlabel(label)
        ax.set_ylabel("Breath-holding time (s)")
        save_figure(fig, HERE, name)

    fig, axes = plt.subplots(2, 1, figsize=(6.4, 3.6), sharex=True)
    bins = np.arange(0, 95, 5)
    for ax, xs, name, col in ((axes[0], P, "Patients", ACCENT), (axes[1], S, "Hospital workers", DARK)):
        ax.hist([x["best"] for x in xs], bins=bins, color=col, alpha=0.8, edgecolor="white")
        ax.axvline(10, color="#c0504d", ls="--", lw=1)
        ax.set_ylabel(name, fontsize=8)
    axes[1].set_xlabel("Better try (seconds), in steps of 5 seconds")
    save_figure(fig, HERE, "fig13.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    weeks = ["2 Nov", "9 Nov", "16 Nov", "23 Nov", "30 Nov", "7 Dec", "14 Dec", "21 Dec", "28 Dec", "4 Jan", "11 Jan", "18 Jan", "25 Jan"]
    ax.bar(range(13), [12, 15, 18, 21, 22, 20, 19, 14, 13, 16, 17, 15, 12], color="#d9d9d9", label="Screened")
    ax.bar(range(13), [3, 5, 5, 6, 6, 5, 5, 4, 4, 4, 6, 4, 5], color=ACCENT, label="Took part")
    ax.set_xticks(range(13), weeks, fontsize=7, rotation=45)
    ax.set_ylabel("Patients")
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig14.png")

    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    order = sorted(P, key=lambda p: p["best"])
    for k, p in enumerate(order):
        ax.plot([k, k], [p["try1"], p["try2"]], color="#a9c1dc", lw=1.2)
        ax.plot(k, p["try1"], "o", ms=2.6, color=DARK)
        ax.plot(k, p["try2"], "s", ms=2.6, color=ACCENT)
    ax.axhline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xticks([])
    ax.set_xlabel("The 62 patients, from the shortest to the longest better try")
    ax.set_ylabel("Seconds (dot: first try,\nsquare: second try)")
    save_figure(fig, HERE, "fig12.png")


def temp_figure(P):
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.scatter([p["temp"] for p in P], [p["best"] for p in P], s=16, color=[("#c0504d" if p["best"] <= 10 else ACCENT) for p in P], lw=0)
    ax.axhline(10, color="#c0504d", ls="--", lw=1)
    ax.set_xlabel("Body temperature (degrees)")
    ax.set_ylabel("Breath-holding time (s)")
    save_figure(fig, HERE, "fig15.png")
    r = np.corrcoef([p["temp"] for p in P], [p["best"] for p in P])[0, 1]
    return r


def group_figures(P, S):
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    cuts = np.arange(5, 61)
    for (lo, hi, name), col in zip(((18, 39, "under 40"), (40, 59, "40 to 59")), (ACCENT, "#5b84b1")):
        pp = [p for p in P if lo <= p["age"] <= hi]
        ss = [s for s in S if lo <= s["age"] <= hi]
        ax.plot(cuts, [100 * np.mean([p["best"] > c for p in pp]) for c in cuts], color=col, label=f"Patients {name}: told free of the virus")
        ax.plot(cuts, [100 * np.mean([s["best"] <= c for s in ss]) for c in cuts], color=col, ls="--", label=f"Workers {name}: told they may have it")
    ax.set_xlabel("Time limit of the rule (seconds)")
    ax.set_ylabel("Per cent")
    ax.legend(frameon=False, fontsize=7, loc="center right")
    save_figure(fig, HERE, "fig16.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    grid = np.arange(0, 80)
    for (name, f), col in zip((("Oxygen 94%", lambda p: p["oxygen"] == 94), ("Oxygen 95 to 96%", lambda p: 95 <= p["oxygen"] <= 96),
                               ("Oxygen 97 to 99%", lambda p: p["oxygen"] >= 97)), ("#c0504d", "#5b84b1", ACCENT)):
        v = np.array([p["best"] for p in P if f(p)])
        ax.step(grid, [100 * (v > g).mean() for g in grid], where="post", color=col, label=f"{name} ({len(v)} patients)")
    ax.axvline(10, color="#c0504d", ls=":", lw=1)
    ax.set_xlabel("Seconds")
    ax.set_ylabel("Still holding their\nbreath (per cent)")
    ax.legend(frameon=False, fontsize=7.5)
    save_figure(fig, HERE, "fig17.png")


def main():
    P, S = make()
    for name, rows in (("patients.csv", P), ("staff.csv", S)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    t, extra = tables(P, S)
    save_tables(HERE, t)
    figures(P, S)
    more_figures(P, S)
    group_figures(P, S)
    extra["r_temp"] = round(float(temp_figure(P)), 2)
    extra["r_oxygen"] = round(float(np.corrcoef([p["oxygen"] for p in P], [p["best"] for p in P])[0, 1]), 2)
    extra["temp_range"] = (min(p["temp"] for p in P), max(p["temp"] for p in P))
    return P, S, t, extra


if __name__ == "__main__":
    P, S, t, extra = main()
    for name, tb in t.items():
        if name in ("patients", "staff"):
            continue
        print(f"\n== {name}: {tb['caption']}")
        print(" | ".join(tb["header"]))
        for row in tb["rows"]:
            print(" | ".join(row))
    print("\nextra:", extra)
    bp = sorted(p["best"] for p in P)
    print("patients best: median", np.median(bp), "min", bp[0], "max", bp[-1], ">10:", sum(b > 10 for b in bp), "<10:", sum(b < 10 for b in bp),
          ">17:", sum(b > 17 for b in bp), ">=31:", sum(b >= 31 for b in bp), ">31:", sum(b > 31 for b in bp))
    bs = sorted(s["best"] for s in S)
    print("staff best: median", np.median(bs), "min", bs[0], "max", bs[-1], "patients above the staff median:", sum(b > np.median(bs) for b in bp),
          "staff below the patient median:", sum(b < np.median(bp) for b in bs))
    print("passed but later oxygen:", sum(p["later_oxygen"] and p["best"] > 10 for p in P), "| cough_after among passed:",
          sum(p["cough_after"] for p in P if p["best"] > 10), "| oxygen 94 ids:", [p["id"] for p in P if p["oxygen"] == 94])
    print("cough before 10 among short:", [(p["id"], p["stop"]) for p in P if p["best"] <= 10])
    print("smokers:", sum(p["smoker"] for p in P), "lung:", sum(p["lung"] for p in P), "women:", sum(p["sex"] == "F" for p in P))
    print("tried home ids passed in hospital:", [(p["id"], p["best"]) for p in P if p["tried_home"]])
    print("later oxygen ids:", [(p["id"], p["best"], p["oxygen"]) for p in P if p["later_oxygen"]])
    print("staff jobs:", {j: sum(s["job"] == j for s in S) for j in sorted({s["job"] for s in S})})
    print("mean best patients", np.mean(bp), "staff", np.mean(bs))
