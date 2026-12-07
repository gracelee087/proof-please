"""Made-up data of the workshop test of robots with AI (s-r03). Every robot, task and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes tries.csv, tables.json and the figures next to this file.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

SEED = 4040
ROBOTS = ["Robot 1", "Robot 2", "Robot 3"]
TRADES = {"P": "Plumbing", "E": "Electrics", "B": "Bike repair"}
# task: trade, name, soft or bendy parts (0-2), force or fine work (0-2), checklist items, apprentice pass rate, written plan passes
TASKS = [
    ("P", "Change the washer of a dripping tap", 0, 1, 7), ("P", "Fit a new siphon under a basin", 1, 1, 6), ("P", "Cut and join two copper pipes with a press fitting", 0, 2, 8),
    ("P", "Bend a copper pipe to a drawn angle", 1, 2, 5), ("P", "Replace the flush valve in a toilet cistern", 1, 1, 7), ("P", "Fit a flexible hose to a washing machine tap", 2, 1, 5),
    ("P", "Seal a basin to the wall with silicone", 2, 1, 6), ("P", "Fit a shower head and hose", 2, 0, 5), ("P", "Find and fix a leak at a screwed joint", 1, 2, 8),
    ("P", "Fit a radiator valve", 0, 2, 8), ("P", "Clear a blocked sink trap", 2, 1, 6), ("P", "Mount a basin on two wall brackets", 0, 1, 7),
    ("P", "Cut a plastic waste pipe and join it with a sleeve", 1, 1, 6), ("P", "Fit a mixer tap to a sink", 1, 2, 8),
    ("E", "Sort a box of mixed screws by size", 0, 0, 5), ("E", "Wire a lamp with a switch", 2, 1, 8), ("E", "Fit a plug to a cable", 2, 1, 7),
    ("E", "Wire a two-way switch for a stair light", 2, 1, 9), ("E", "Mount a socket box and connect a socket", 2, 2, 9), ("E", "Strip and join cables in a junction box", 2, 2, 7),
    ("E", "Replace a fuse and test the circuit", 0, 1, 6), ("E", "Lay a cable in a duct and fix the cover", 2, 0, 6), ("E", "Fit a ceiling lamp holder", 2, 1, 7),
    ("E", "Connect a doorbell with a transformer", 2, 1, 8), ("E", "Measure and record the resistance of three circuits", 1, 1, 6),
    ("E", "Fit a cable gland and connect a motor terminal box", 2, 2, 9), ("E", "Find the fault in a wired board", 1, 1, 6),
    ("B", "Tighten a loose bolt on a bike rack", 0, 1, 5), ("B", "Change a tyre and inner tube", 2, 1, 8), ("B", "Mend a puncture", 2, 1, 7),
    ("B", "Adjust the rear brake", 1, 2, 6), ("B", "Replace a brake cable", 2, 2, 8), ("B", "Adjust the rear gears", 1, 2, 7), ("B", "Replace a chain and set its length", 2, 2, 7),
    ("B", "Fit new brake pads", 0, 2, 6), ("B", "True a wheel with a spoke key", 1, 2, 7), ("B", "Adjust the headset", 0, 2, 6), ("B", "Fit pedals", 0, 1, 5),
    ("B", "Grease and adjust a wheel hub bearing", 1, 2, 8), ("B", "Fit mudguards", 1, 1, 7),
]
PLAN_FAILS = {"Find and fix a leak at a screwed joint", "Find the fault in a wired board", "True a wheel with a spoke key", "Adjust the rear gears"}
FINISHED = {"Robot 1": {"Sort a box of mixed screws by size": 4, "Tighten a loose bolt on a bike rack": 3}, "Robot 2": {"Sort a box of mixed screws by size": 3}, "Robot 3": {}}
APPRENTICES = {"P": 48, "E": 61, "B": 37}
REASONS = ["Soft or bendy parts", "Lost track after something unexpected", "Too much or too little force", "Could not see the part well enough", "Ran out of time",
           "Followed a wrong step of the plan"]
N_SAFETY = 87


def make():
    rng = np.random.default_rng(SEED)
    tasks = []
    for t, name, soft, force, items in TASKS:
        tasks.append({"trade": t, "name": name, "soft": soft, "force": force, "items": items, "plan": name not in PLAN_FAILS})
    # apprentice pass rates: mean exactly 0.90 over the 40 tasks
    raw = np.clip(0.93 - 0.025 * np.array([x["soft"] + x["force"] for x in tasks]) + rng.normal(0, 0.03, 40), 0.74, 0.99)
    for _ in range(50):
        raw = np.clip(raw + (36.0 - raw.sum()) / 40, 0.74, 0.98)
    for x, r in zip(tasks, raw):
        x["appr"] = float(r)
    skill = {"Robot 1": 0.0, "Robot 2": -0.5, "Robot 3": -0.9}
    tries = []
    for rb in ROBOTS:
        for x in tasks:
            fixed = FINISHED[rb].get(x["name"])
            if fixed is not None:
                passes = fixed
            else:
                p = 1 / (1 + np.exp(-(-1.9 + skill[rb] - 1.1 * x["soft"] - 0.7 * x["force"])))
                passes = min(2, int(rng.binomial(5, p)))
            ok = [True] * passes + [False] * (5 - passes)
            rng.shuffle(ok)
            for k in range(5):
                share = 1.0 if ok[k] else float(np.clip(rng.beta(2.2, 2.8) * (1.15 - 0.18 * x["soft"]) * (1 + 0.15 * skill[rb]), 0, (x["items"] - 1) / x["items"]))
                tries.append({"robot": rb, "task": x["name"], "trade": x["trade"], "try": k + 1, "passed": ok[k],
                              "items_met": int(round(share * x["items"])) if not ok[k] else x["items"], "items": x["items"], "soft": x["soft"], "force": x["force"]})
    failed = [r for r in tries if not r["passed"]]
    # main reason of every failed try: exactly 44% soft or bendy parts and 31% lost track
    nf = len(failed)
    n_soft, n_lost = round(0.44 * nf), round(0.31 * nf)
    w = np.array([0.05 + r["soft"] ** 2 for r in failed], dtype=float)
    soft_idx = set(rng.choice(nf, n_soft, replace=False, p=w / w.sum()).tolist())
    rest = [i for i in range(nf) if i not in soft_idx]
    lost_idx = set(np.array(rest)[rng.choice(len(rest), n_lost, replace=False)].tolist())
    for i, r in enumerate(failed):
        if i in soft_idx:
            r["reason"] = REASONS[0]
        elif i in lost_idx:
            r["reason"] = REASONS[1]
        else:
            r["reason"] = REASONS[2 + int(rng.choice(4, p=[0.38, 0.27, 0.21, 0.14] if r["task"] not in PLAN_FAILS else [0.2, 0.15, 0.15, 0.5]))]
    # safety stops: exactly 87 failed tries, more often where force or soft parts were involved
    w = np.array([(r["reason"] != REASONS[4]) * (1 + r["force"] + 0.5 * r["soft"] + (0.8 if r["robot"] == "Robot 1" else 0.3 if r["robot"] == "Robot 2" else 0))
                  for r in failed], dtype=float)
    stop_idx = set(rng.choice(nf, N_SAFETY, replace=False, p=w / w.sum()).tolist())
    for i, r in enumerate(tries):
        r["stopped"] = False
    for i, r in enumerate(failed):
        r["stopped"] = i in stop_idx
    # the two exam masters: same pass or fail for most tries
    for r in tries:
        r["masters_agree"] = bool(rng.random() > (0.06 if (r["passed"] or r["items_met"] >= r["items"] - 1) else 0.015))
    # minutes per try relative to the apprentices' time limit
    limits = {x["name"]: int(15 + 5 * x["items"] + 10 * x["force"] + int(rng.integers(0, 10))) for x in tasks}
    for r in tries:
        r["limit"] = limits[r["task"]]
        if not r["passed"] and r["reason"] == REASONS[4]:
            r["minutes"] = 3 * r["limit"]
        else:
            r["minutes"] = int(round(min(3 * r["limit"] - 1, r["limit"] * np.exp(rng.normal(0.75, 0.35)))))
    return tasks, tries


def tables(tasks, tries):
    T, S = {}, {}
    fin = {rb: [x["name"] for x in tasks if sum(r["passed"] for r in tries if r["robot"] == rb and r["task"] == x["name"]) >= 3] for rb in ROBOTS}
    S["fin"] = fin
    rws = []
    for rb in ROBOTS:
        mine = [r for r in tries if r["robot"] == rb]
        k = len(fin[rb])
        rws.append([rb, f"{k}", pct(k, 40), f"{sum(r['passed'] for r in mine)} of 200", f"{100 * sum(r['items_met'] for r in mine) / sum(r['items'] for r in mine):.0f}%",
                    str(sum(r["stopped"] for r in mine))])
    rws.append(["Apprentices at the end of training (2025 exams)", f"{sum(x['appr'] for x in tasks):.0f} on average", "", "", "", ""])
    T["main"] = table("Tasks finished without help, by robot (40 tasks, five tries each).",
                      ["", "Tasks finished", "Per cent (95% interval)", "Tries passed", "Checklist items met, all tries", "Tries stopped for safety"], rws,
                      "A task counts as finished when the robot passed the exam checklist in at least three of five tries. Interval: Wilson score method. "
                      "Apprentices: the sum over the 40 tasks of the share of apprentices who passed the task in the 2025 final exams. "
                      f"In {sum(1 for x in tasks if not any(r['passed'] for r in tries if r['task'] == x['name']))} of the 40 tasks, no robot passed a single try. "
                      f"Robot 1 passed at least one try in {sum(1 for x in tasks if any(r['passed'] for r in tries if r['task'] == x['name'] and r['robot'] == 'Robot 1'))} tasks.")
    # by trade
    rws = []
    for t, name in TRADES.items():
        xs = [x for x in tasks if x["trade"] == t]
        names = {x["name"] for x in xs}
        rws.append([name, str(len(xs)), f"{sum(x['appr'] for x in xs):.1f}", str(APPRENTICES[t])] +
                   [str(len([n for n in fin[rb] if n in names])) for rb in ROBOTS] +
                   [f"{sum(r['passed'] for r in tries if r['task'] in names)} of {len(xs) * 15}", f"{sum(x['plan'] for x in xs)}"])
    rws.append(["All", "40", f"{sum(x['appr'] for x in tasks):.1f}", str(sum(APPRENTICES.values()))] + [str(len(fin[rb])) for rb in ROBOTS] +
               [f"{sum(r['passed'] for r in tries)} of 600", str(sum(x["plan"] for x in tasks))])
    T["trades"] = table("Results by trade.", ["Trade", "Tasks", "Mean passed by apprentices", "Apprentices (2025)", "Robot 1: finished",
                                              "Robot 2: finished", "Robot 3: finished", "Tries passed, all robots", "Plan would pass"], rws)
    # reasons
    failed = [r for r in tries if not r["passed"]]
    S["nfail"] = len(failed)
    rws = []
    for reason in REASONS:
        rws.append([reason] + [str(sum(1 for r in failed if r["robot"] == rb and r["reason"] == reason)) for rb in ROBOTS] +
                   [f"{sum(1 for r in failed if r['reason'] == reason)} ({100 * sum(1 for r in failed if r['reason'] == reason) / len(failed):.0f}%)"])
    rws.append(["All failed tries"] + [str(sum(1 for r in failed if r["robot"] == rb)) for rb in ROBOTS] + [str(len(failed))])
    T["reasons"] = table("Main reason why a try failed, as noted by the exam masters.", ["Reason", "Robot 1", "Robot 2", "Robot 3", "All robots"], rws,
                         "One main reason per failed try. Tries stopped for safety are counted with the reason that led to the stop.")
    S["reasons"] = {reason: sum(1 for r in failed if r["reason"] == reason) for reason in REASONS}
    # safety
    rws = []
    for t, name in TRADES.items():
        rws.append([name] + [str(sum(1 for r in tries if r["robot"] == rb and r["trade"] == t and r["stopped"])) for rb in ROBOTS] +
                   [str(sum(1 for r in tries if r["trade"] == t and r["stopped"])), str(sum(1 for r in tries if r["trade"] == t))])
    rws.append(["All"] + [str(sum(1 for r in tries if r["robot"] == rb and r["stopped"])) for rb in ROBOTS] + [str(sum(r["stopped"] for r in tries)), "600"])
    stops = [r for r in tries if r["stopped"]]
    S["stop_reasons"] = {reason: sum(1 for r in stops if r["reason"] == reason) for reason in REASONS}
    T["safety"] = table("Tries stopped by the exam masters for safety.", ["Trade", "Robot 1", "Robot 2", "Robot 3", "All robots", "Tries"], rws,
                        "Main reason of the stopped tries: " + "; ".join(f"{k.lower()} {v}" for k, v in S["stop_reasons"].items() if v) + ".")
    # plan vs hands
    rws = []
    for x in tasks:
        if not x["plan"]:
            rws.append([x["name"], TRADES[x["trade"]]])
    T["planfail"] = table("The four tasks for which the written plan would not have passed.", ["Task", "Trade"], rws,
                          "The exam masters judged the robots' written plans with the rules for the written part of the exam.")
    # checklist items by kind of part
    rws = []
    for soft, lab in ((0, "Only firm parts"), (1, "Some soft or bendy parts"), (2, "Mainly soft or bendy parts")):
        xs = [x for x in tasks if x["soft"] == soft]
        names = {x["name"] for x in xs}
        cells = []
        for rb in ROBOTS:
            mine = [r for r in tries if r["robot"] == rb and r["task"] in names]
            cells.append(f"{100 * sum(r['items_met'] for r in mine) / sum(r['items'] for r in mine):.0f}%")
        rws.append([lab, str(len(xs))] + cells + [f"{100 * np.mean([x['appr'] for x in xs]):.0f}%"])
    T["parts"] = table("Share of checklist items met, by the kind of parts in the task.", ["Parts", "Tasks", "Robot 1", "Robot 2", "Robot 3", "Apprentices: share who passed"], rws,
                       "Robots: checklist items met in all five tries of all tasks in the group. Apprentices: share who passed the whole task.")
    # masters
    agree = sum(r["masters_agree"] for r in tries)
    S["agree"] = agree
    # minutes
    rws = []
    for rb in ROBOTS:
        mine = [r for r in tries if r["robot"] == rb]
        rws.append([rb, f"{np.median([r['minutes'] / r['limit'] for r in mine]):.1f}", f"{np.median([r['minutes'] / r['limit'] for r in mine if r['passed']]):.1f}",
                    str(sum(1 for r in mine if not r["passed"] and r["reason"] == REASONS[4]))])
    T["time"] = table("Time per try, as a multiple of the apprentices' time limit.", ["Robot", "Median, all tries", "Median, passed tries", "Tries that ran out of time"], rws,
                      f"The robots had three times the apprentices' time limit. The two exam masters agreed on pass or fail for {agree} of 600 tries ({100 * agree / 600:.0f}%); "
                      "they settled the rest together.")
    # every task
    rws = []
    for x in tasks:
        rws.append([x["name"], x["trade"], f"{100 * x['appr']:.0f}%"] + [str(sum(r["passed"] for r in tries if r["robot"] == rb and r["task"] == x["name"])) for rb in ROBOTS] +
                   ["yes" if x["plan"] else "no"])
    T["tasks"] = table("Every task: share of apprentices who passed it in 2025, tries passed by each robot (of five), and whether the written plan would have passed.",
                       ["Task", "Trade", "Apprentices passed", "Robot 1", "Robot 2", "Robot 3", "Plan"], rws,
                       "Trade: P plumbing, E electrics, B bike repair.", small=True)
    rws = []
    for rb in ROBOTS:
        f = [r for r in tries if r["robot"] == rb and not r["passed"]]
        rws.append([rb, str(len(f)), str(sum(1 for r in f if r["items_met"] == r["items"] - 1)), str(sum(1 for r in f if r["items"] - 3 <= r["items_met"] <= r["items"] - 2)),
                    str(sum(1 for r in f if r["items_met"] < r["items"] - 3)), str(sum(1 for r in f if r["items_met"] == 0))])
    T["close"] = table("How close the failed tries came: checklist items missed.", ["Robot", "Failed tries", "One item missed", "Two or three items missed",
                                                                                     "Four or more items missed", "No item met"], rws)
    T["desk"] = table("The best result in this test and in the desk trial of small shops.", ["Test", "Best machine: finished", "Per cent (95% interval)"],
                      [["Desk jobs of small shops, summer 2024 (best agent)", "6 of 180", pct(6, 180)],
                       ["Desk jobs of small shops, March 2026 (best agent)", "61 of 180", pct(61, 180)],
                       ["Workshop tasks, spring 2026 (best robot)", f"{len(fin['Robot 1'])} of 40", pct(len(fin["Robot 1"]), 40)]],
                      "Desk trial: results as reported in the two rounds of the Shop Week Trial. The two tests differ in many ways (Section 4.3).")
    return T, S


def figures(tasks, tries):
    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    M = np.array([[sum(r["passed"] for r in tries if r["robot"] == rb and r["task"] == x["name"]) for rb in ROBOTS] for x in tasks])
    ax.imshow(M, cmap="Blues", vmin=0, vmax=5, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(3):
            ax.text(j, i, str(M[i, j]), ha="center", va="center", fontsize=6.5, color="white" if M[i, j] >= 3 else DARK)
    ax.set_xticks(range(3), ROBOTS, fontsize=8)
    ax.set_yticks(range(len(tasks)), [f"{x['trade']}  {x['name']}" for x in tasks], fontsize=6)
    ax.xaxis.tick_top()
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    failed = [r for r in tries if not r["passed"]]
    vals = [100 * sum(1 for r in failed if r["reason"] == x) / len(failed) for x in REASONS]
    ax.barh(range(len(REASONS)), vals, color=[ACCENT, "#5b84b1"] + ["#a9c1dc"] * 4)
    for i, v in enumerate(vals):
        ax.text(v + 0.6, i, f"{v:.0f}%", va="center", fontsize=7.5)
    ax.set_yticks(range(len(REASONS)), REASONS, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 52)
    ax.set_xlabel("Per cent of failed tries")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    labs = ["Only firm parts", "Some soft or\nbendy parts", "Mainly soft or\nbendy parts"]
    pos = np.arange(3)
    for k, (rb, c) in enumerate(zip(ROBOTS, [ACCENT, "#5b84b1", "#a9c1dc"])):
        v = []
        for soft in range(3):
            names = {x["name"] for x in tasks if x["soft"] == soft}
            mine = [r for r in tries if r["robot"] == rb and r["task"] in names]
            v.append(100 * sum(r["items_met"] for r in mine) / sum(r["items"] for r in mine))
        ax.bar(pos + (k - 1) * 0.26, v, 0.26, color=c, label=rb)
    ax.set_xticks(pos, labs, fontsize=8)
    ax.set_ylabel("Checklist items met (per cent)")
    ax.set_ylim(0, 70)
    ax.legend(fontsize=7, frameon=False, ncol=3)
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.3))
    labs = ["Desk jobs, 2024\n(best agent)", "Desk jobs, 2026\n(best agent)", "Workshop tasks, 2026\n(best robot)"]
    ks = [(6, 180), (61, 180), (2, 40)]
    for i, (k, n) in enumerate(ks):
        m, lo, hi = wilson(k, n)
        ax.bar(i, m, 0.55, color=ACCENT if i < 2 else "#c0504d")
        ax.plot([i, i], [lo, hi], color=DARK, lw=1)
        ax.text(i + 0.3, m, f"{k} of {n}", va="center", fontsize=7.5)
    ax.set_xticks(range(3), labs, fontsize=7.5)
    ax.set_ylabel("Finished (per cent)")
    ax.set_ylim(0, 45)
    save_figure(fig, HERE, "fig4.png")


def main():
    tasks, tries = make()
    T, S = tables(tasks, tries)
    save_tables(HERE, T)
    figures(tasks, tries)
    with open(HERE / "tries.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["robot", "task", "trade", "try", "passed", "items_met", "items", "reason", "stopped_for_safety", "minutes", "apprentice_limit"])
        for r in tries:
            w.writerow([r["robot"], r["task"], r["trade"], r["try"], r["passed"], r["items_met"], r["items"], r.get("reason", ""), r["stopped"], r["minutes"], r["limit"]])
    return S


if __name__ == "__main__":
    S = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
        if t.get("note"):
            print("note:", t["note"])
    print(S)
