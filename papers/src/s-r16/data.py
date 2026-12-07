"""Made-up data of the phone survey of 1,200 workers (s-r16). Every person and number is invented for the game Proof, Please!

The workers' jobs come from the made-up job register of s-r09, so each answer has the openness score of the worker's job.
"""
import runpy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, pct, plt, save_figure, save_tables, table  # noqa: E402

HERE = Path(__file__).resolve().parent
FAMILIES = {"O": "Office and administration", "S": "Sales and service", "P": "Teaching, care and health",
            "T": "Technical, science and media", "H": "Hands-on work"}
DISTRICTS = ["Neon School", "Arcade Harbor", "Flood Street", "Lantern Hill", "Old Mill", "Tin Roof"]
AGES = ["18 to 29", "30 to 44", "45 to 59", "60 and over"]
USES = {"Writing or rewriting texts": 0.61, "Searching for information": 0.55, "Summing up long texts": 0.38, "Translating": 0.21,
        "Working with numbers and tables": 0.17, "Planning and scheduling": 0.14, "Something else": 0.09}
WEEKLY = {"O": 0.58, "H": 0.12}
CALLS = {"Talked to us": 1200, "Never answered after six calls": 1020, "Refused to take part": 540, "Number no longer in use, or person left the register": 240}
PHONES = 371000
TRIAL = 40
INTERVIEWERS = 14
DONT_KNOW = {"Q7": 48, "Q8": 72, "Q10": 108}
OPEN_Q11 = 742
REGISTER = {}
SIZES = ["fewer than 10", "10 to 49", "50 to 249", "250 or more"]
NEW_KINDS = ["Checking texts that an AI wrote", "Writing instructions for AI tools", "Correcting tables or summaries made by AI tools",
             "Showing colleagues how to use the tools", "Other new tasks"]
FEAR_WHY = ["The firm is bringing in new AI tools", "Colleagues have already left and were not replaced", "Much of my work can be done by the tools",
            "The firm is doing badly for other reasons", "Other reasons"]


def pick(rng, people, k, weight):
    w = np.array([weight(p) for p in people], dtype=float)
    idx = rng.choice(len(people), k, replace=False, p=w / w.sum())
    return [people[i] for i in idx]


def make():
    rng = np.random.default_rng(2024 + 16)
    jobs, _ = runpy.run_path(str(HERE.parent / "s-r09" / "data.py"))["make"]()
    REGISTER["workers"] = sum(j["workers_2024"] for j in jobs)
    open_jobs = [j for j in jobs if j["score"] > 0.6]
    rest = [j for j in jobs if j["score"] <= 0.6]
    people = []
    for pool, n in ((open_jobs, 310), (rest, 890)):
        w = np.array([j["workers_2024"] for j in pool], dtype=float)
        for i in rng.choice(len(pool), n, p=w / w.sum()):
            j = pool[i]
            people.append({"job": j["name"], "code": j["job"], "family": j["family"], "score": j["score"]})
    rng.shuffle(people)
    for i, p in enumerate(people, 1):
        p["id"] = i
        p["district"] = str(rng.choice(DISTRICTS, p=[.17, .21, .19, .14, .15, .14]))
        p["age"] = str(rng.choice(AGES, p=[.18, .33, .34, .15]))
        p["sex"] = str(rng.choice(["woman", "man"], p=[.52, .48]))
        p["open"] = p["score"] > 0.6

    # weekly use of an AI tool: 58% of office workers, 12% of hands-on workers, 492 (41%) in all
    counts = {f: sum(p["family"] == f for p in people) for f in FAMILIES}
    k = {f: round(WEEKLY[f] * counts[f]) for f in WEEKLY}
    other = [f for f in FAMILIES if f not in WEEKLY]
    left = 492 - sum(k.values())
    share = {f: counts[f] for f in other}
    for f in other:
        k[f] = int(left * share[f] / sum(share.values()))
    k[other[0]] += left - sum(k[f] for f in other)
    for p in people:
        p["use"] = "less than weekly"
    for f in FAMILIES:
        mine = [p for p in people if p["family"] == f]
        for p in pick(rng, mine, k[f], lambda p: 0.2 + p["score"]):
            p["use"] = "weekly"
        weekly = [p for p in mine if p["use"] == "weekly"]
        for p in pick(rng, weekly, int(0.45 * len(weekly)), lambda p: 0.2 + p["score"]):
            p["use"] = "daily"
    never = [p for p in people if p["use"] == "less than weekly"]
    for p in pick(rng, never, int(0.55 * len(never)), lambda p: 1.2 - p["score"]):
        p["use"] = "never"
    for p in people:
        p["weekly"] = p["use"] in ("weekly", "daily")
        p["uses"] = [u for u, q in USES.items() if p["weekly"] and rng.random() < q]

    # what changed: exact counts among the 310 workers in open jobs, and among the 890 others
    for group, n_little, n_lot, n_new, n_fear in ((True, 131, 67, 68, 16), (False, 196, 81, 71, 27)):
        mine = [p for p in people if p["open"] == group]
        for p in mine:
            p["changed"], p["new_tasks"], p["fear"] = "no", False, False
        lot = pick(rng, mine, n_lot, lambda p: 0.1 + p["weekly"])
        for p in lot:
            p["changed"] = "a lot"
        little = pick(rng, [p for p in mine if p["changed"] == "no"], n_little, lambda p: 0.2 + p["weekly"])
        for p in little:
            p["changed"] = "a little"
        for p in pick(rng, mine, n_new, lambda p: 0.05 + (p["changed"] != "no")):
            p["new_tasks"] = True
        for p in pick(rng, mine, n_fear, lambda p: 0.2 + (p["changed"] == "a lot")):
            p["fear"] = True

    # reports about colleagues: 36 lost a job because of AI (21 the firm said so, 15 assumed); 84 leavers not replaced
    for p in people:
        p["colleague"], p["how"], p["not_replaced"] = False, "", False
    for group, n in ((True, 19), (False, 17)):
        for p in pick(rng, [p for p in people if p["open"] == group], n, lambda p: 1.0):
            p["colleague"] = True
    told = pick(rng, [p for p in people if p["colleague"]], 21, lambda p: 1.0)
    for p in people:
        if p["colleague"]:
            p["how"] = "the firm said so" if p in told else "assumed it"
    for p in pick(rng, people, 84, lambda p: 0.3 + p["score"]):
        p["not_replaced"] = True

    # firm size, kinds of new tasks, reasons for fear, and details of the reports about colleagues
    size_p = {"O": [.18, .27, .27, .28], "S": [.34, .30, .20, .16], "P": [.14, .26, .30, .30], "T": [.22, .30, .26, .22], "H": [.36, .32, .18, .14]}
    for p in people:
        p["size"] = str(rng.choice(SIZES, p=size_p[p["family"]]))
    for p in people:
        if p["new_tasks"]:
            p["new_kind"] = str(rng.choice(NEW_KINDS, p=[.46, .19, .15, .12, .08]))
        if p["fear"]:
            p["fear_why"] = str(rng.choice(FEAR_WHY, p=[.35, .26, .19, .12, .08]))
        if p["colleague"]:
            p["n_lost"] = int(rng.choice([1, 1, 1, 2, 2, 3, 4, 6]))
            p["when"] = str(rng.choice(["2023", "2024"], p=[.3, .7]))
    return people


def weights(people, jobs_share):
    """Weights so that the families match the workers of the register."""
    n = len(people)
    w = {f: jobs_share[f] / (sum(p["family"] == f for p in people) / n) for f in FAMILIES}
    for p in people:
        p["w"] = w[p["family"]]
    return w


def tables(people):
    t, s = {}, {}
    n = len(people)
    rows = []
    for f, name in [*FAMILIES.items(), ("all", "All workers")]:
        mine = [p for p in people if f == "all" or p["family"] == f]
        wk = sum(p["weekly"] for p in mine)
        rows.append([name, len(mine), f"{sum(p['use'] == 'daily' for p in mine)}", f"{wk} ({100 * wk / len(mine):.0f}%)",
                     f"{sum(p['use'] == 'never' for p in mine)} ({100 * sum(p['use'] == 'never' for p in mine) / len(mine):.0f}%)"])
    t["use"] = table("Use of AI tools at work, by job family.", ["Job family", "Workers", "Daily", "At least weekly", "Never"], rows,
                     "At least weekly includes daily use. Unweighted counts.", widths=[34, 13, 13, 22, 18])

    rows = []
    for group, label in ((True, "Open jobs (score above 0.6)"), (False, "Other jobs (0.6 or less)")):
        mine = [p for p in people if p["open"] == group]
        m = len(mine)
        ch = sum(p["changed"] != "no" for p in mine)
        rows.append([label, m, f"{sum(p['changed'] == 'a lot' for p in mine)}", f"{sum(p['changed'] == 'a little' for p in mine)}",
                     f"{ch} ({100 * ch / m:.0f}%)", f"{sum(p['new_tasks'] for p in mine)} ({100 * sum(p['new_tasks'] for p in mine) / m:.0f}%)",
                     f"{sum(p['fear'] for p in mine)} ({100 * sum(p['fear'] for p in mine) / m:.0f}%)"])
        s[f"open_{group}"] = (m, ch, sum(p["new_tasks"] for p in mine), sum(p["fear"] for p in mine))
    t["changed"] = table("What changed in the working day, in open jobs and in other jobs.",
                         ["Workers", "n", "Tasks changed a lot", "A little", "Changed in all", "New tasks", "Fear losing the job within a year"], rows,
                         "Open jobs: jobs with an openness score above 0.6 in the city job register (2023). New tasks: tasks that the worker did not do before AI tools came.",
                         widths=[26, 7, 13, 10, 14, 13, 17])

    col = [p for p in people if p["colleague"]]
    rows = [["A colleague lost a job because of AI", f"{len(col)} ({100 * len(col) / n:.0f}%)", f"{sum(p['open'] for p in col)}", f"{sum(not p['open'] for p in col)}"],
            ["  of these: the firm had said so", f"{sum(p['how'] == 'the firm said so' for p in col)}", f"{sum(p['open'] and p['how'] == 'the firm said so' for p in col)}",
             f"{sum((not p['open']) and p['how'] == 'the firm said so' for p in col)}"],
            ["  of these: the worker assumed it", f"{sum(p['how'] == 'assumed it' for p in col)}", f"{sum(p['open'] and p['how'] == 'assumed it' for p in col)}",
             f"{sum((not p['open']) and p['how'] == 'assumed it' for p in col)}"],
            ["The firm did not replace a colleague who left and gave the work to an AI tool",
             f"{sum(p['not_replaced'] for p in people)} ({100 * sum(p['not_replaced'] for p in people) / n:.0f}%)",
             f"{sum(p['not_replaced'] and p['open'] for p in people)}", f"{sum(p['not_replaced'] and not p['open'] for p in people)}"]]
    t["colleague"] = table("Reports about colleagues.", ["Report", "All 1,200 workers", "In open jobs (310)", "In other jobs (890)"], rows,
                           "Nobody checked these reports with the firms.", widths=[52, 16, 16, 16])
    s["colleague"] = (len(col), sum(p["how"] == "the firm said so" for p in col), sum(p["not_replaced"] for p in people))

    users = [p for p in people if p["weekly"]]
    rows = [[u, f"{sum(u in p['uses'] for p in users)}", f"{100 * sum(u in p['uses'] for p in users) / len(users):.0f}%"] for u in USES]
    t["uses"] = table(f"What the {len(users)} weekly users use AI tools for.", ["Use", "Workers", "Share of weekly users"], rows,
                      "More than one answer was possible.", widths=[50, 25, 25])

    bands = [(0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0)]
    rows = []
    for lo, hi in bands:
        mine = [p for p in people if lo < p["score"] <= hi] if lo else [p for p in people if p["score"] <= hi]
        rows.append([f"{lo:.1f} to {hi:.1f}", len(mine), f"{100 * np.mean([p['weekly'] for p in mine]):.0f}%",
                     f"{100 * np.mean([p['changed'] != 'no' for p in mine]):.0f}%", f"{100 * np.mean([p['new_tasks'] for p in mine]):.0f}%",
                     f"{100 * np.mean([p['fear'] for p in mine]):.0f}%", f"{100 * np.mean([p['colleague'] for p in mine]):.1f}%"])
    t["bands"] = table("Answers by the openness score of the worker's job.", ["Score of the job", "Workers", "Weekly use", "Tasks changed", "New tasks",
                                                                             "Fear", "Colleague lost job"], rows, "Unweighted shares.",
                       widths=[18, 12, 14, 14, 14, 12, 16])

    rows = []
    for label, key in (("Use AI at least weekly", "weekly"), ("Tasks changed a little or a lot", "changed"), ("Do new tasks", "new_tasks"),
                       ("Fear losing the job within a year", "fear"), ("A colleague lost a job because of AI", "colleague"),
                       ("A leaver was not replaced", "not_replaced")):
        val = [(p["changed"] != "no") if key == "changed" else p[key] for p in people]
        unw = 100 * np.mean(val)
        wtd = 100 * np.average(val, weights=[p["w"] for p in people])
        rows.append([label, f"{unw:.1f}%", f"{wtd:.1f}%"])
    t["weighted"] = table("Main results without and with weights.", ["Answer", "Unweighted", "Weighted"], rows,
                          "Weights make the shares of the five job families match the workers of the city job register in 2024.", widths=[56, 22, 22])

    rows = []
    for f, name in FAMILIES.items():
        mine = [p for p in people if p["family"] == f]
        m = len(mine)
        rows.append([name, m, f"{100 * np.mean([p['weekly'] for p in mine]):.0f}%", f"{100 * np.mean([p['changed'] != 'no' for p in mine]):.0f}%",
                     f"{100 * np.mean([p['new_tasks'] for p in mine]):.0f}%", f"{100 * np.mean([p['fear'] for p in mine]):.0f}%",
                     f"{sum(p['colleague'] for p in mine)}", f"{sum(p['not_replaced'] for p in mine)}"])
    t["families"] = table("All main answers by job family.", ["Job family", "Workers", "Weekly use", "Tasks changed", "New tasks", "Fear", "Colleague lost job",
                                                              "Leaver not replaced"], rows, "Per cent of the workers in each family, or numbers of workers.",
                          widths=[30, 10, 10, 10, 10, 8, 11, 11])

    rows = []
    for d in DISTRICTS:
        mine = [p for p in people if p["district"] == d]
        rows.append([d, len(mine), f"{100 * len(mine) / n:.0f}%", f"{100 * np.mean([p['weekly'] for p in mine]):.0f}%"])
    t["districts"] = table("Workers reached, by district.", ["District", "Workers", "Share of the sample", "Weekly use"], rows, "", widths=[34, 22, 22, 22])
    rows = []
    for size in SIZES:
        mine = [p for p in people if p["size"] == size]
        rows.append([size, len(mine), f"{100 * np.mean([p['weekly'] for p in mine]):.0f}%", f"{100 * np.mean([p['changed'] != 'no' for p in mine]):.0f}%",
                     f"{sum(p['colleague'] for p in mine)} ({100 * np.mean([p['colleague'] for p in mine]):.1f}%)",
                     f"{sum(p['not_replaced'] for p in mine)} ({100 * np.mean([p['not_replaced'] for p in mine]):.1f}%)"])
    t["size"] = table("Answers by the size of the workplace.", ["People at the workplace", "Workers", "Weekly use", "Tasks changed", "Colleague lost job",
                                                               "Leaver not replaced"], rows, "", widths=[22, 12, 14, 14, 19, 19])
    newp = [p for p in people if p["new_tasks"]]
    rows = [[k, sum(p.get("new_kind") == k for p in newp), f"{100 * np.mean([p.get('new_kind') == k for p in newp]):.0f}%",
             sum(p.get("new_kind") == k and p["open"] for p in newp)] for k in NEW_KINDS]
    t["newkinds"] = table(f"The new tasks named by the {len(newp)} workers who do new tasks.", ["New task", "Workers", "Share", "Of these, in open jobs"], rows,
                          "The main new task named by each worker, sorted from the open answers to Q6.", widths=[52, 16, 14, 18])
    fearp = [p for p in people if p["fear"]]
    rows = [[k, sum(p.get("fear_why") == k for p in fearp)] for k in FEAR_WHY]
    t["fear"] = table(f"Why the {len(fearp)} workers who fear losing their job within a year fear it.", ["Main reason given", "Workers"], rows,
                      "Sorted from the open answers to Q7.", widths=[75, 25])
    title = lambda p: f"Register job {p['code']}" if p["job"].split()[-1].isdigit() else p["job"]   # s-r09 lists 100 of the 900 jobs by name
    col = sorted([p for p in people if p["colleague"]], key=lambda p: (p["family"], title(p)))
    rows = [[f"R{i:02d}", title(p), FAMILIES[p["family"]], p["size"], p["when"], str(p["n_lost"]), p["how"], "yes" if p["open"] else "no"]
            for i, p in enumerate(col, 1)]
    t["reports"] = table("The 36 reports of a colleague who lost a job because of AI.", ["No.", "Job of the worker", "Job family", "Workplace size",
                                                                                         "Year", "Colleagues", "How known", "Open job"], rows,
                         "Colleagues: how many colleagues the worker said had lost their job. Nobody checked these reports. Jobs outside the 100 common jobs listed by name by Dunmarrow, Yarrowind and Okarell (2023) are shown by their number in the register.", small=True,
                         widths=[7, 24, 24, 13, 8, 10, 14, 9])
    rows = []
    for label, test in [*[(a, lambda p, a=a: p["age"] == a) for a in AGES], ("Women", lambda p: p["sex"] == "woman"), ("Men", lambda p: p["sex"] == "man")]:
        mine = [p for p in people if test(p)]
        rows.append([label, len(mine), f"{100 * np.mean([p['weekly'] for p in mine]):.0f}%", f"{100 * np.mean([p['changed'] != 'no' for p in mine]):.0f}%",
                     f"{100 * np.mean([p['new_tasks'] for p in mine]):.0f}%", f"{100 * np.mean([p['fear'] for p in mine]):.1f}%"])
    t["agesex"] = table("Main answers by age group and sex.", ["Group", "Workers", "Weekly use", "Tasks changed", "New tasks", "Fear"], rows,
                        "Age in years.", widths=[24, 14, 15, 17, 15, 15])
    s["size"] = {size: sum(p["size"] == size for p in people) for size in SIZES}
    s["n_lost"] = sum(p["n_lost"] for p in col)
    assert sum(CALLS.values()) == 3000 and CALLS["Talked to us"] == n
    rows = [["Workers in the jobs of the city job register, 2024", f"{REGISTER['workers']:,}"],
            ["  of these: with a phone number in the register of workers, August 2024", f"{PHONES:,}"],
            ["Phone numbers drawn by lot", f"{sum(CALLS.values()):,}"]]
    rows += [[f"  {k}", f"{v:,} ({100 * v / 3000:.0f}%)"] for k, v in CALLS.items()]
    rows += [["Workers in the trial of the questions, August 2024 (not in the sample)", f"{TRIAL}"],
             ["Interviewers", f"{INTERVIEWERS}"]]
    rows += [[f"Workers who answered \"do not know\" to {k}", f"{v} ({100 * v / n:.0f}%)"] for k, v in DONT_KNOW.items()]
    rows += [["Workers who added something in Q11", f"{OPEN_Q11} ({100 * OPEN_Q11 / n:.0f}%)"]]
    t["fieldwork"] = table("The survey in numbers.", ["", "Number"], rows, "\"Do not know\" was counted as no.", widths=[78, 22])
    s["weekly"] = sum(p["weekly"] for p in people)
    s["counts"] = {f: sum(p["family"] == f for p in people) for f in FAMILIES}
    s["ages"] = {a: (sum(p["age"] == a for p in people), round(100 * np.mean([p["weekly"] for p in people if p["age"] == a]))) for a in AGES}
    s["sex"] = {x: round(100 * np.mean([p["weekly"] for p in people if p["sex"] == x])) for x in ("woman", "man")}
    return t, s


def figures(people):
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    for i, f in enumerate(FAMILIES):
        mine = [p for p in people if p["family"] == f]
        d = 100 * np.mean([p["use"] == "daily" for p in mine])
        w = 100 * np.mean([p["weekly"] for p in mine])
        ax.barh(i, d, color=SHADES[0], height=0.55, label="Daily" if i == 0 else None)
        ax.barh(i, w - d, left=d, color=SHADES[2], height=0.55, label="Weekly, not daily" if i == 0 else None)
        ax.text(w + 1, i, f"{w:.0f}%", va="center", fontsize=8)
    ax.set_yticks(range(len(FAMILIES)), list(FAMILIES.values()))
    ax.invert_yaxis()
    ax.set_xlim(0, 80)
    ax.set_xlabel("Workers who use an AI tool at work at least once a week (per cent)")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig1.png")

    bands = [(0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0)]
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    x = np.arange(len(bands))
    for k, (key, label, color) in enumerate((("changed", "Tasks changed", SHADES[0]), ("new_tasks", "New tasks", SHADES[1]),
                                              ("fear", "Fear losing the job", SHADES[5]), ("colleague", "Colleague lost a job", DARK))):
        ys = []
        for lo, hi in bands:
            mine = [p for p in people if (lo < p["score"] <= hi) or (lo == 0 and p["score"] <= hi)]
            ys.append(100 * np.mean([(p["changed"] != "no") if key == "changed" else p[key] for p in mine]))
        ax.bar(x + (k - 1.5) * 0.2, ys, width=0.2, color=color, label=label)
    ax.set_xticks(x, [f"{lo:.1f} to {hi:.1f}" for lo, hi in bands])
    ax.set_xlabel("Openness score of the worker's job")
    ax.set_ylabel("Share of workers (per cent)")
    ax.legend(fontsize=7, frameon=False, ncol=2)
    save_figure(fig, HERE, "fig2.png")

    users = [p for p in people if p["weekly"]]
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    for i, u in enumerate(USES):
        y = 100 * np.mean([u in p["uses"] for p in users])
        ax.barh(i, y, color=ACCENT, height=0.55)
        ax.text(y + 1, i, f"{y:.0f}%", va="center", fontsize=8)
    ax.set_yticks(range(len(USES)), list(USES))
    ax.invert_yaxis()
    ax.set_xlim(0, 80)
    ax.set_xlabel("Share of weekly users (per cent)")
    save_figure(fig, HERE, "fig3.png")


def figures2(people):
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    x = np.arange(len(SIZES))
    for k, (key, label, color) in enumerate((("weekly", "Weekly use", SHADES[0]), ("changed", "Tasks changed", SHADES[1]),
                                              ("not_replaced", "Leaver not replaced", SHADES[2]), ("colleague", "Colleague lost a job", DARK))):
        ys = [100 * np.mean([(p["changed"] != "no") if key == "changed" else p[key] for p in people if p["size"] == s]) for s in SIZES]
        ax.bar(x + (k - 1.5) * 0.2, ys, width=0.2, color=color, label=label)
    ax.set_xticks(x, [f"{s} people" for s in SIZES])
    ax.set_ylabel("Share of workers (per cent)")
    ax.legend(fontsize=7, frameon=False, ncol=2)
    save_figure(fig, HERE, "fig4.png")

    newp = [p for p in people if p["new_tasks"]]
    fig, ax = plt.subplots(figsize=(6.2, 2.2))
    for i, k in enumerate(NEW_KINDS):
        a = sum(p.get("new_kind") == k and p["open"] for p in newp)
        b = sum(p.get("new_kind") == k and not p["open"] for p in newp)
        ax.barh(i, a, color=SHADES[0], height=0.55, label="Open jobs" if i == 0 else None)
        ax.barh(i, b, left=a, color=SHADES[2], height=0.55, label="Other jobs" if i == 0 else None)
    ax.set_yticks(range(len(NEW_KINDS)), NEW_KINDS)
    ax.invert_yaxis()
    ax.set_xlabel("Workers")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig5.png")


def main():
    people = make()
    share = {"O": 0.31, "S": 0.15, "P": 0.17, "T": 0.07, "H": 0.30}
    weights(people, share)
    t, s = tables(people)
    save_tables(HERE, t)
    figures(people)
    figures2(people)
    return t, s


if __name__ == "__main__":
    t, s = main()
    for name, x in t.items():
        print(f"\n== {name}: {x['caption']}")
        print(" | ".join(x["header"]))
        for row in x["rows"]:
            print(" | ".join(row))
        print("note:", x["note"])
    print(s)
