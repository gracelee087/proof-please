"""Made-up data of the openness score study (s-r09). Every job, task, label and number is invented for the game Proof, Please!

make() builds the 900 job descriptions of the city job register with their 12,600 tasks and the advisers' labels.
s-r10 and s-r16 reuse make(), so the three papers share one made-up register.
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, mean_ci, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
FAMILIES = {"O": "Office and administration", "S": "Sales and service", "P": "Teaching, care and health",
            "T": "Technical, science and media", "H": "Hands-on work"}
SIZES = {"O": 330, "S": 130, "P": 130, "T": 110, "H": 200}
ABOVE = {"O": 150, "S": 6, "P": 0, "T": 15, "H": 0}  # jobs with a score above 0.7
MEANS = {"O": 0.62, "H": 0.11}
WEIGHT = {"yes": 1.0, "partly": 0.5, "no": 0.0}
NAMES = {
    "O": ["Payroll clerk", "Accounts clerk", "Data entry clerk", "Office manager", "Receptionist", "Legal secretary", "Insurance claims clerk",
          "Bank clerk", "Tax adviser's assistant", "Personnel officer", "Purchasing clerk", "Invoice clerk", "Archive clerk", "School secretary",
          "Medical records clerk", "Sales administrator", "Property manager", "Customs clerk", "Book-keeper", "Logistics planner"],
    "S": ["Call centre worker", "Shop assistant", "Travel agent", "Estate agent", "Insurance salesperson", "Waiter", "Hotel receptionist",
          "Cashier", "Bank customer adviser", "Market trader", "Ticket seller", "Car salesperson", "Florist", "Hairdresser", "Tour guide",
          "Telephone sales worker", "Funeral director", "Bar staff", "Debt collector", "Rental agent"],
    "P": ["School teacher", "Carer", "Nurse", "Family doctor", "Kindergarten teacher", "Social worker", "Physiotherapist", "Pharmacist",
          "Dental nurse", "Youth worker", "Driving instructor", "Librarian", "Police officer", "Midwife", "Psychologist", "Sports coach",
          "Care home manager", "Teaching assistant", "Speech therapist", "X-ray doctor"],
    "T": ["Translator", "Software developer", "Journalist", "Graphic designer", "Lab technician", "Engineer", "Architect", "Statistician",
          "Technical writer", "Web designer", "Proofreader", "Photographer", "Surveyor", "Chemist", "Advertising copywriter", "Video editor",
          "Map maker", "Sound engineer", "Insurance mathematician", "Research assistant"],
    "H": ["Roofer", "Cook", "Electrician", "Plumber", "Bricklayer", "Baker", "Bus driver", "Cleaner", "Car mechanic", "Gardener",
          "Warehouse worker", "Painter and decorator", "Welder", "Butcher", "Carpenter", "Boat builder", "Farm worker", "Bike mechanic",
          "Tailor", "Delivery driver"],
}
# Seven jobs whose tasks we print in the paper: (task, per cent of working hours, label)
WRITTEN = {
    "Payroll clerk": [("Enter hours and absences into the pay program", 22, "yes"), ("Work out pay, tax and deductions for each worker", 18, "yes"),
                      ("Check pay slips against the rules of the pay agreement", 14, "yes"), ("Answer workers' written questions about their pay", 10, "yes"),
                      ("Prepare monthly pay reports for the managers", 9, "yes"), ("Fill in forms for the tax office and the pension funds", 7, "yes"),
                      ("Keep personnel files up to date", 9, "partly"), ("Explain difficult pay cases to workers in person", 7, "partly"),
                      ("Decide unclear cases with the manager and answer for mistakes", 4, "no")],
    "Translator": [("Translate written texts", 46, "yes"), ("Check and correct translations of others", 16, "yes"),
                   ("Translate subtitles and web pages", 12, "yes"), ("Keep word lists for regular customers", 6, "yes"),
                   ("Write summaries of texts in another language", 4, "yes"), ("Translate legal and official papers that must be signed", 14, "partly"),
                   ("Talk with customers about the job and the price", 2, "no")],
    "Call centre worker": [("Answer customer questions in writing, by chat and e-mail", 40, "yes"), ("Look up orders and accounts in the system", 14, "yes"),
                           ("Write a note after each contact", 12, "yes"), ("Pass complaints to the right department", 8, "yes"),
                           ("Answer customer questions by phone", 20, "partly"), ("Calm angry customers and handle hard cases", 4, "no"),
                           ("Take part in team meetings and training", 2, "no")],
    "School teacher": [("Teach lessons in class", 32, "no"), ("Prepare lessons and materials", 18, "partly"), ("Mark homework and tests", 12, "partly"),
                       ("Make tests and worksheets", 8, "yes"), ("Write reports on pupils", 6, "yes"), ("Write letters and messages to parents", 5, "yes"),
                       ("Keep class records and attendance", 4, "yes"), ("Look after pupils in breaks and on trips", 7, "no"),
                       ("Talk with parents and colleagues", 8, "no")],
    "Carer": [("Help people to wash, dress and eat", 40, "no"), ("Talk with people and keep them company", 18, "no"), ("Do household tasks", 14, "no"),
              ("Give medicine as prescribed", 10, "no"), ("Write daily care notes", 8, "partly"), ("Talk with families and nurses", 7, "no"),
              ("Plan the visits of the week", 3, "yes")],
    "Cook": [("Cook dishes", 42, "no"), ("Prepare ingredients", 24, "no"), ("Keep the kitchen clean", 12, "no"), ("Plate and serve dishes", 10, "no"),
             ("Plan menus with the chef", 6, "no"), ("Check deliveries and order stock", 4, "partly"), ("Keep food safety records", 2, "yes")],
    "Roofer": [("Lay and fix roof tiles and sheets", 34, "no"), ("Repair leaks and storm damage", 18, "no"),
               ("Put up and take down safety rails and ladders", 12, "no"), ("Carry materials up and clear waste", 11, "no"),
               ("Inspect roofs and judge the damage on site", 9, "no"), ("Fit gutters and flashing", 8, "no"), ("Talk with the customer on site", 4, "no"),
               ("Write the offer and the bill", 4, "partly")],
}
KINDS = {"K1": "Writing texts and letters", "K2": "Entering, checking and working with numbers and records",
         "K3": "Searching for information and summing it up", "K4": "Planning and organising", "K5": "Talking with people",
         "K6": "Deciding and answering for decisions", "K7": "Work with the hands or the body", "K8": "Looking after people"}
TRAINING = ["No formal training", "Apprenticeship", "College", "University"]
OUTCOMES = ["usable after checking", "usable in part", "not usable"]
FIXED = {"Translator": 0.91, "Payroll clerk": 0.88, "Call centre worker": 0.84, "School teacher": 0.38, "Carer": 0.07, "Cook": 0.04, "Roofer": 0.02}


def fit_mean(x, free, target_sum, lo, hi):
    """Shift the free scores (within lo..hi) so that all scores add up to target_sum."""
    for _ in range(200):
        gap = target_sum - x.sum()
        if abs(gap) < 1e-12:
            break
        x[free] = np.clip(x[free] + gap / free.sum(), lo, hi)
    assert abs(target_sum - x.sum()) < 1e-9


def targets(rng):
    rows = []
    for f, n in SIZES.items():
        names = NAMES[f] + [f"{FAMILIES[f]} job {i}" for i in range(1, n - len(NAMES[f]) + 1)]
        fixed = [FIXED.get(name) for name in names]
        n_above = ABOVE[f] - sum(1 for v in fixed if v is not None and v > 0.7)
        free_idx = [i for i, v in enumerate(fixed) if v is None]
        above = set(rng.choice(free_idx, n_above, replace=False).tolist()) if n_above else set()
        x = np.zeros(n)
        floor = 0.08
        for i in range(n):
            if fixed[i] is not None:
                x[i] = fixed[i]
            elif i in above:
                x[i] = rng.uniform(0.71, 0.83)
            elif f == "O":
                x[i] = np.clip(rng.normal(0.50, 0.11), 0.2, 0.69)
            elif f == "S":
                x[i] = np.clip(rng.normal(0.39, 0.13), floor, 0.69)
            elif f == "P":
                x[i] = np.clip(rng.normal(0.24, 0.09), floor, 0.6)
            elif f == "T":
                x[i] = np.clip(rng.normal(0.44, 0.13), 0.12, 0.69)
            else:
                x[i] = floor + min(0.2, rng.exponential(0.031))
        if f in MEANS:
            below = np.array([fixed[i] is None and i not in above for i in range(n)])
            lo, hi = (0.2, 0.69) if f == "O" else (floor, 0.3)
            fit_mean(x, below, MEANS[f] * n, lo, hi)
        rows += [{"family": f, "name": name, "target": float(v)} for name, v in zip(names, x)]
    return rows


def tasks_for(rng, target, n, f):
    """n tasks with hour shares and labels whose score is exactly target."""
    shares = rng.dirichlet(np.full(n, 1.6))
    shares = 0.01 + shares * (1 - 0.01 * n)
    p_want = min(2 * target, 2 * (1 - target)) * rng.uniform(0.2, 0.9 if f != "H" else 0.6)
    y_want = target - p_want / 2
    labels = []
    y = p = 0.0
    for s in shares:
        if y + s / 2 <= y_want:
            labels.append("yes")
            y += s
        elif p + s / 2 <= p_want:
            labels.append("partly")
            p += s
        else:
            labels.append("no")
    if "no" not in labels and target < 1:
        labels[int(np.argmin(shares))] = "no"
    for _ in range(50):
        score = sum(s * WEIGHT[lab] for s, lab in zip(shares, labels))
        d = target - score
        if abs(d) < 1e-12:
            break
        moved = False
        pairs = [("no", "yes", 1), ("partly", "yes", 2), ("no", "partly", 2)] if d > 0 else [("yes", "no", 1), ("yes", "partly", 2), ("partly", "no", 2)]
        for donor, receiver, k in pairs:
            m = abs(d) * k
            ds = [i for i, lab in enumerate(labels) if lab == donor and shares[i] - m >= 0.004]
            rs = [i for i, lab in enumerate(labels) if lab == receiver]
            if ds and rs:
                i, j = max(ds, key=lambda i: shares[i]), rs[0]
                shares[i] -= m
                shares[j] += m
                moved = True
                break
        if not moved:  # turn one small task into the needed label and try again
            want = "yes" if d > 0 else "no"
            cand = [i for i, lab in enumerate(labels) if lab != want]
            labels[min(cand, key=lambda i: shares[i])] = want if d > 0 else "no"
    score = sum(s * WEIGHT[lab] for s, lab in zip(shares, labels))
    assert abs(score - target) < 1e-9 and min(shares) > 0, (target, score)
    return list(zip(shares, labels))


def make():
    rng = np.random.default_rng(2023)
    jobs = targets(rng)
    free = [j for j in jobs if j["name"] not in WRITTEN]
    n_tasks = np.clip(np.round(rng.normal(14, 3.2, len(free))), 8, 22).astype(int)
    total = 12600 - sum(len(v) for v in WRITTEN.values())
    while n_tasks.sum() != total:
        i = rng.integers(len(n_tasks))
        step = 1 if n_tasks.sum() < total else -1
        if 8 <= n_tasks[i] + step <= 22:
            n_tasks[i] += step
    tasks = []
    k = iter(n_tasks)
    for jid, j in enumerate(jobs, 1):
        j["job"] = f"J{jid:03d}"
        if j["name"] in WRITTEN:
            items = [(pct / 100, lab, text) for text, pct, lab in WRITTEN[j["name"]]]
            assert sum(p for p, _, _ in items) == 1.0 or abs(sum(p for p, _, _ in items) - 1) < 1e-9
        else:
            items = [(s, lab, "") for s, lab in tasks_for(rng, j["target"], next(k), j["family"])]
        for n, (s, lab, text) in enumerate(items, 1):
            tasks.append({"job": j["job"], "task": n, "text": text, "share": s, "label": lab})
        j["tasks"] = len(items)
        j["yes"] = sum(s for s, lab, _ in items if lab == "yes")
        j["partly"] = sum(s for s, lab, _ in items if lab == "partly")
        j["no"] = sum(s for s, lab, _ in items if lab == "no")
        j["score"] = j["yes"] + j["partly"] / 2
        j["upper"] = j["yes"] + j["partly"]
        j["lower"] = j["yes"]
        lab_n = [lab for _, lab, _ in items]
        j["task_score"] = (lab_n.count("yes") + lab_n.count("partly") / 2) / len(lab_n)
        assert abs(j["score"] - j["target"]) < 1e-9
    assert len(tasks) == 12600

    # the two advisers: they agree on 81% of tasks; a third adviser settled the rest
    order = rng.permutation(len(tasks))
    disagree = set(order[:2394].tolist())
    near = {"yes": ["partly"] * 9 + ["no"], "partly": ["yes", "no"], "no": ["partly"] * 9 + ["yes"]}
    for i, t in enumerate(tasks):
        t["adviser_a"] = t["adviser_b"] = t["label"]
        if i in disagree:
            other = str(rng.choice(near[t["label"]]))
            if rng.random() < 0.5:
                t["adviser_a"] = other
            else:
                t["adviser_b"] = other
    # six weeks later both advisers labelled 300 tasks again
    retest = rng.choice(len(tasks), 300, replace=False)
    changed = set(retest[:31].tolist())
    for i in retest:
        tasks[i]["retest"] = str(rng.choice(near[tasks[i]["label"]])) if i in changed else tasks[i]["label"]

    # kind of each task, usual training of each job, and the 240 tasks tried in April 2023
    kind_p = {"yes": {"K1": .32, "K2": .38, "K3": .18, "K4": .10, "K5": .02},
              "partly": {"K1": .14, "K2": .14, "K3": .14, "K4": .26, "K5": .18, "K6": .10, "K8": .04},
              "no": {"K4": .04, "K5": .16, "K6": .10, "K7": .52, "K8": .18}}
    no_by_family = {"H": {"K7": .80, "K5": .08, "K6": .06, "K4": .06}, "P": {"K8": .45, "K5": .30, "K6": .15, "K7": .10}}
    fam = {j["job"]: j["family"] for j in jobs}
    for x in tasks:
        probs = no_by_family.get(fam[x["job"]], kind_p["no"]) if x["label"] == "no" else kind_p[x["label"]]
        x["kind"] = str(rng.choice(list(probs), p=list(probs.values())))
    train_p = {"O": [.05, .45, .35, .15], "S": [.25, .50, .20, .05], "P": [.05, .25, .30, .40], "T": [.02, .18, .35, .45], "H": [.25, .65, .08, .02]}
    for j in jobs:
        j["training"] = str(rng.choice(TRAINING, p=train_p[j["family"]]))
    tried = []
    for f, n in (("O", 80), ("S", 40), ("P", 40), ("T", 40), ("H", 40)):
        pool = [i for i, x in enumerate(tasks) if fam[x["job"]] == f]
        tried += rng.choice(pool, n, replace=False).tolist()
    outcome_p = {"yes": [.78, .18, .04], "partly": [.25, .55, .20], "no": [.03, .17, .80]}
    for i in tried:
        tasks[i]["tried"] = str(rng.choice(OUTCOMES, p=outcome_p[tasks[i]["label"]]))

    # workers in each job in 2024 (used by s-r10 and s-r16, not in this paper)
    bands = [(0.9, 2.0, 20600), (0.7, 0.9, 57700), (0.5, 0.7, 111200), (-1.0, 0.5, 222500)]
    raw = {j["job"]: float(rng.lognormal(5.6, 1.0)) * (1.8 if j["family"] in "OH" else 1.0) for j in jobs}
    big = {"Shop assistant": 15000, "Carer": 14000, "Nurse": 12000, "Call centre worker": 9000, "School teacher": 9000, "Cook": 8000,
           "Electrician": 7000, "Bank clerk": 6000, "Office manager": 6000, "Payroll clerk": 5000, "Accounts clerk": 5000, "Receptionist": 5000,
           "Cleaner": 9000, "Warehouse worker": 8000, "Delivery driver": 6000, "Data entry clerk": 4000, "Bus driver": 4000, "Waiter": 7000,
           "Cashier": 6000, "Software developer": 4000, "Translator": 2500, "Roofer": 2500, "Journalist": 1500, "Kindergarten teacher": 5000,
           "Book-keeper": 3500, "Insurance claims clerk": 3000, "Plumber": 3500, "Car mechanic": 4000, "Baker": 3000, "Family doctor": 2500}
    for j in jobs:
        if j["name"] in big:
            raw[j["job"]] = big[j["name"]]
    for lo, hi, total in bands:
        mine = [j for j in jobs if lo < j["upper"] <= hi]
        s = sum(raw[j["job"]] for j in mine)
        for j in mine:
            j["workers_2024"] = max(5, int(round(raw[j["job"]] / s * total)))
        fix = total - sum(j["workers_2024"] for j in mine)
        max(mine, key=lambda j: j["workers_2024"])["workers_2024"] += fix
    return jobs, tasks


def kappa(a, b, cats=("yes", "partly", "no"), weights=None):
    n = len(a)
    m = np.zeros((3, 3))
    for x, y in zip(a, b):
        m[cats.index(x), cats.index(y)] += 1
    w = np.ones((3, 3)) - np.eye(3) if weights is None else weights
    obs = (w * m).sum() / n
    exp = (w * np.outer(m.sum(1), m.sum(0))).sum() / n / n
    return 1 - obs / exp, m


def tables(jobs, tasks):
    t = {}
    rows = []
    for f, name in FAMILIES.items():
        mine = [j for j in jobs if j["family"] == f]
        sc = [j["score"] for j in mine]
        m, lo, hi = mean_ci(sc)
        rows.append([name, len(mine), sum(j["tasks"] for j in mine), f"{np.mean([j['tasks'] for j in mine]):.1f}", f"{m:.2f}",
                     f"{np.median(sc):.2f}", f"{min(sc):.2f} to {max(sc):.2f}", f"{sum(s > 0.7 for s in sc)} ({100 * np.mean([s > 0.7 for s in sc]):.0f}%)"])
    sc = [j["score"] for j in jobs]
    rows.append(["All jobs", len(jobs), len(tasks), f"{len(tasks) / len(jobs):.1f}", f"{np.mean(sc):.2f}", f"{np.median(sc):.2f}",
                 f"{min(sc):.2f} to {max(sc):.2f}", f"{sum(s > 0.7 for s in sc)} ({100 * np.mean([s > 0.7 for s in sc]):.0f}%)"])
    t["families"] = table("Openness scores of the 900 jobs, by job family.",
                          ["Job family", "Jobs", "Tasks", "Tasks per job", "Mean score", "Median", "Range", "Score above 0.7"], rows,
                          "Score: share of a job's working hours that a chat assistant could do (yes counts fully, partly counts half).")

    fam = {j["job"]: j["family"] for j in jobs}
    rows = []
    for f, name in [*FAMILIES.items(), ("all", "All jobs")]:
        mine = [x for x in tasks if f == "all" or fam[x["job"]] == f]
        hours = {lab: sum(x["share"] for x in mine if x["label"] == lab) for lab in WEIGHT}
        tot = sum(hours.values())
        rows.append([name, len(mine), *[f"{sum(x['label'] == lab for x in mine)} ({100 * hours[lab] / tot:.0f}%)" for lab in WEIGHT]])
    t["labels"] = table("Labels of the 12,600 tasks, by job family.", ["Job family", "Tasks", "Yes", "Partly", "No"], rows,
                        "Cells: number of tasks with the label, and in brackets the share of all working hours in the family that these tasks take.")

    k, m = kappa([x["adviser_a"] for x in tasks], [x["adviser_b"] for x in tasks])
    wk, _ = kappa([x["adviser_a"] for x in tasks], [x["adviser_b"] for x in tasks], weights=np.array([[0, .5, 1], [.5, 0, .5], [1, .5, 0]]))
    cats = ["Yes", "Partly", "No"]
    rows = [[f"Adviser 1: {cats[i]}", *[f"{int(v)}" for v in m[i]], f"{int(m[i].sum())}"] for i in range(3)]
    rows.append(["Total", *[f"{int(v)}" for v in m.sum(0)], f"{int(m.sum())}"])
    agree = int(np.trace(m))
    t["advisers"] = table("Labels of the two advisers for the same 12,600 tasks.", ["", "Adviser 2: Yes", "Adviser 2: Partly", "Adviser 2: No", "Total"], rows,
                          f"Agreement {agree} of 12,600 tasks ({100 * agree / 12600:.1f}%). Cohen's kappa {k:.2f}; weighted kappa {wk:.2f}. "
                          "A third adviser settled the other tasks.")
    t["_stats"] = {"agree": agree, "kappa": round(k, 2), "wkappa": round(wk, 2),
                   "opposite": int(m[0, 2] + m[2, 0])}

    named = sorted(jobs, key=lambda j: -j["score"])
    rows = [[j["name"], FAMILIES[j["family"]], f"{j['score']:.2f}"] for j in named[:10] if not j["name"].endswith(tuple("0123456789"))]
    t["_top"] = [[j["name"], f"{j['score']:.2f}"] for j in named[:12]]
    t["_bottom"] = [[j["name"], f"{j['score']:.2f}"] for j in named[-12:]]

    def fam_means(key):
        return [f"{np.mean([j[key] for j in jobs if j['family'] == f]):.2f}" for f in FAMILIES] + [f"{np.mean([j[key] for j in jobs]):.2f}"]

    def above(key):
        return f"{sum(j[key] > 0.7 for j in jobs)}"

    rows = [["Main rule: partly counts half", *fam_means("score"), above("score")],
            ["Partly counts as no", *fam_means("lower"), above("lower")],
            ["Partly counts as yes", *fam_means("upper"), above("upper")],
            ["Every task counts the same, hours ignored", *fam_means("task_score"), above("task_score")]]
    t["rules"] = table("Mean scores under other counting rules.", ["Rule", "Office", "Sales", "Care", "Technical", "Hands-on", "All", "Jobs above 0.7"],
                       rows, "Office: office and administration; Sales: sales and service; Care: teaching, care and health; Technical: technical, science and media.",
                       widths=[34, 10, 10, 10, 11, 11, 9, 13])

    rows = []
    for name in ["Payroll clerk", "Call centre worker", "School teacher", "Roofer"]:
        for text, p, lab in WRITTEN[name]:
            rows.append([name, text, f"{p}%", lab])
    t["examples"] = table("Tasks, hours and labels of four jobs.", ["Job", "Task", "Hours", "Label"], rows,
                          "Hours: share of the job's working hours, from the register. Scores: payroll clerk 0.88, call centre worker 0.84, school teacher 0.38, roofer 0.02.",
                          small=True, widths=[22, 62, 9, 10])

    rows = []
    for name in ["Translator", "Cook", "Carer"]:
        for text, p, lab in WRITTEN[name]:
            rows.append([name, text, f"{p}%", lab])
    t["examples2"] = table("Tasks, hours and labels of three further jobs.", ["Job", "Task", "Hours", "Label"], rows,
                           "Scores: translator 0.91, cook 0.04, carer 0.07.", small=True, widths=[22, 62, 9, 10])

    rows = []
    listed = [j for j in jobs if not j["name"].split()[-1].isdigit()]
    for j in sorted(listed, key=lambda j: (list(FAMILIES).index(j["family"]), -j["score"])):
        rows.append([j["name"], FAMILIES[j["family"]], j["tasks"], f"{100 * j['yes']:.0f}%", f"{100 * j['partly']:.0f}%", f"{100 * j['no']:.0f}%", f"{j['score']:.2f}"])
    t["appendix"] = table("Openness scores of 100 common jobs.", ["Job", "Family", "Tasks", "Yes", "Partly", "No", "Score"], rows,
                          "Yes, partly, no: share of the job's working hours in tasks with that label.", small=True, widths=[30, 32, 9, 9, 9, 9, 9])

    rows = []
    for k, name in KINDS.items():
        mine = [x for x in tasks if x["kind"] == k]
        rows.append([name, len(mine), *[f"{100 * np.mean([x['label'] == lab for x in mine]):.0f}%" for lab in WEIGHT]])
    t["kinds"] = table("Labels by kind of task.", ["Kind of task", "Tasks", "Yes", "Partly", "No"], rows,
                       "Each task was sorted into one kind by its main activity. Per cent of the tasks of each kind.", widths=[52, 12, 12, 12, 12])
    rows = []
    for level in TRAINING:
        mine = [j for j in jobs if j["training"] == level]
        sc = [j["score"] for j in mine]
        rows.append([level, len(mine), f"{np.mean(sc):.2f}", f"{np.median(sc):.2f}", f"{sum(s > 0.7 for s in sc)}"])
    t["training"] = table("Openness scores by the usual training of a job.", ["Usual training", "Jobs", "Mean score", "Median", "Score above 0.7"], rows,
                          "Usual training as given in the register.")
    m = np.zeros((3, 3), dtype=int)
    for x in tasks:
        if "tried" in x:
            m[list(WEIGHT).index(x["label"]), OUTCOMES.index(x["tried"])] += 1
    rows = [[f"Final label: {lab}", *[str(v) for v in m[i]], str(m[i].sum())] for i, lab in enumerate(WEIGHT)]
    rows.append(["Total", *[str(v) for v in m.sum(0)], str(m.sum())])
    t["tried"] = table("The 240 tasks tried in April 2023: final label and what the advisers saw when they tried them.",
                       ["", "Usable after checking", "Usable in part", "Not usable", "Total"], rows,
                       "The tried tasks were labelled later with all other tasks. Final label: after settling by the third adviser.")
    t["_stats"]["tried"] = m.tolist()
    re = [x for x in tasks if "retest" in x]
    same = sum(x["retest"] == x["label"] for x in re)
    t["_stats"]["retest_same"] = same
    t["_stats"]["retest_n"] = len(re)
    return t


def figures(jobs):
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    bins = np.linspace(0, 1, 21)
    for f, color in zip(FAMILIES, SHADES):
        ax.hist([j["score"] for j in jobs if j["family"] == f], bins=bins, histtype="step", lw=1.6, color=color, label=FAMILIES[f])
    ax.axvline(0.7, color=DARK, lw=0.8, ls="--")
    ax.set_xlabel("Openness score")
    ax.set_ylabel("Number of jobs")
    ax.legend(fontsize=7, frameon=False)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    for i, f in enumerate(FAMILIES):
        m, lo, hi = mean_ci([j["score"] for j in jobs if j["family"] == f])
        ax.plot([lo, hi], [i, i], color=DARK, lw=1.2)
        ax.plot(m, i, "o", color=ACCENT, ms=6)
        ax.text(hi + 0.02, i, f"{m:.2f}", va="center", fontsize=8)
    ax.set_yticks(range(len(FAMILIES)), list(FAMILIES.values()))
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("Mean openness score, with 95% interval")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    for i, f in enumerate(FAMILIES):
        mine = [j for j in jobs if j["family"] == f]
        left = 0
        for k, (lab, shade) in enumerate(zip(("yes", "partly", "no"), (SHADES[0], SHADES[2], SHADES[3]))):
            share = 100 * np.mean([j[lab] for j in mine])
            ax.barh(i, share, left=left, color=shade, height=0.6, label=lab.capitalize() if i == 0 else None)
            if share > 7:
                ax.text(left + share / 2, i, f"{share:.0f}%", ha="center", va="center", fontsize=7.5, color="white" if k == 0 else DARK)
            left += share
    ax.set_yticks(range(len(FAMILIES)), list(FAMILIES.values()))
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of working hours in tasks labelled yes, partly or no (per cent)")
    ax.legend(ncol=3, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.35), frameon=False)
    save_figure(fig, HERE, "fig3.png")


def main():
    jobs, tasks = make()
    with open(HERE / "jobs.csv", "w", newline="", encoding="utf-8") as f:
        keys = ["job", "family", "name", "tasks", "yes", "partly", "no", "score"]
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows({**j, **{k: round(j[k], 4) for k in ("yes", "partly", "no", "score")}} for j in jobs)
    t = tables(jobs, tasks)
    stats = {k: t.pop(k) for k in [k for k in t if k.startswith("_")]}
    save_tables(HERE, t)
    figures(jobs)
    return jobs, tasks, stats


if __name__ == "__main__":
    jobs, tasks, stats = main()
    import json
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name in ("families", "labels", "advisers", "rules", "kinds", "training", "tried"):
        print(f"\n== {name}: {t[name]['caption']}")
        print(" | ".join(t[name]["header"]))
        for row in t[name]["rows"]:
            print(" | ".join(row))
        print("note:", t[name]["note"])
    print(stats)
    print("tasks per job range:", min(j["tasks"] for j in jobs), max(j["tasks"] for j in jobs))
    print("scores of named:", {j["name"]: round(j["score"], 2) for j in jobs if j["name"] in FIXED or j["name"] in ("X-ray doctor", "Journalist", "Software developer", "Data entry clerk", "Nurse", "Electrician", "Bank clerk", "Shop assistant", "Family doctor")})
    s = sorted(jobs, key=lambda j: j["score"])
    print("lowest 5:", [(j["name"], round(j["score"], 3)) for j in s[:5]])
    print("highest 5:", [(j["name"], round(j["score"], 3)) for j in s[-5:]])
    print("upper score bands (jobs):", [sum(lo < j["upper"] <= hi for j in jobs) for lo, hi in ((0.9, 2), (0.7, 0.9), (0.5, 0.7), (-1, 0.5))])
    print("workers 2024:", sum(j["workers_2024"] for j in jobs), "min", min(j["workers_2024"] for j in jobs), "max", max(j["workers_2024"] for j in jobs))
