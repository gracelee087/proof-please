"""Made-up data of the second round of the Shop Week Trial (s-r02). Every shop, job, agent and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It reads the 180 jobs and the 2024 results of the first round from ../s-r01 and writes
results2026.csv, tables.json and the figures next to this file.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

SEED = 2026
AGENTS = "GHIJKLMN"
TOTALS = dict(zip(AGENTS, [61, 50, 43, 39, 39, 33, 28, 22]))
BEST_BY_TYPE = {"W": 24, "T": 26, "P": 9, "M": 2}
TYPES = {"W": "Writing", "T": "Tables and numbers", "P": "Planning", "M": "Several files"}
SHOPS = {"B1": "Bakery 1", "B2": "Bakery 2", "B3": "Bakery 3", "K1": "Bike shop 1", "K2": "Bike shop 2", "P1": "Print shop", "O1": "Book shop 1",
         "O2": "Book shop 2", "F1": "Florist", "H1": "Boat hire", "T1": "Tailor", "D1": "Pet shop"}
BINS = [(0, 15, "15 minutes or less"), (16, 30, "16 to 30 minutes"), (31, 60, "31 to 60 minutes"), (61, 120, "61 to 120 minutes"), (121, 10 ** 6, "More than 120 minutes")]
REASONS = ["Not complete", "Misread the request", "File broken", "Made-up facts", "Ended without a result"]
OLD_REASON = {"incomplete": "Not complete", "misread": "Misread the request", "broken file": "File broken", "made up facts": "Made-up facts",
              "stopped": "Ended without a result"}
REASON_P = {"W": [0.18, 0.45, 0.04, 0.31, 0.02], "T": [0.55, 0.19, 0.12, 0.11, 0.03], "P": [0.58, 0.25, 0.06, 0.08, 0.03], "M": [0.41, 0.16, 0.36, 0.03, 0.04]}
FIX_P = {"W": 0.55, "T": 0.38, "P": 0.30, "M": 0.12}
SRC = HERE.parent / "s-r01"


def load():
    jobs = list(csv.DictReader(open(SRC / "jobs.csv", encoding="utf-8")))
    old = list(csv.DictReader(open(SRC / "results.csv", encoding="utf-8")))
    for j in jobs:
        j["minutes"] = int(j["minutes"])
        j["n_files"] = int(j["n_files"])
        j["untidy"] = j["untidy"] == "True"
        j["worker_accepted"] = j["worker_accepted"] == "True"
        j["old_any"] = sum(1 for r in old if r["job"] == j["job"] and r["accepted"] == "True")
    return jobs, old


def simulate(jobs, old):
    rng = np.random.default_rng(SEED)
    base = {"W": -1.6, "T": 0.0, "P": 1.3, "M": 2.4}
    d = np.array([base[j["type"]] + 0.7 * np.log(j["minutes"] / 41) + 0.7 * j["untidy"] + 0.25 * (j["n_files"] - 2) - 1.0 * (j["old_any"] > 0)
                  for j in jobs]) + rng.normal(0, 0.5, len(jobs))
    acc = {}
    for a in AGENTS:
        w = np.exp(-1.7 * (d + rng.normal(0, 0.35, len(jobs))))
        chosen = set()
        if a == "G":
            for t, k in BEST_BY_TYPE.items():
                idx = [i for i, j in enumerate(jobs) if j["type"] == t]
                p = w[idx] / w[idx].sum()
                chosen |= set(np.array(idx)[rng.choice(len(idx), k, replace=False, p=p)].tolist())
        else:
            chosen = set(rng.choice(len(jobs), TOTALS[a], replace=False, p=w / w.sum()).tolist())
        acc[a] = chosen
    rows = []
    for a in AGENTS:
        speed = rng.uniform(0.6, 1.6)
        price = rng.uniform(0.4, 3.5)
        for i, j in enumerate(jobs):
            ok = i in acc[a]
            reason = "" if ok else REASONS[rng.choice(5, p=REASON_P[j["type"]])]
            fix = (not ok) and reason not in ("Ended without a result",) and rng.random() < FIX_P[j["type"]] * (1.3 if reason == "Made-up facts" else 1.0)
            minutes = max(2, int(round(np.exp(np.log(18 * speed) + 0.35 * np.log(j["minutes"] / 41) + rng.normal(0, 0.6)))))
            rows.append({"job": j["job"], "agent": a, "accepted": ok, "reason": reason, "worth_fixing": bool(fix), "minutes": minutes,
                         "cost": round(price * minutes / 18 * rng.uniform(0.7, 1.3), 2)})
    # the owners fixed the results of Agent G that they judged worth fixing and timed it
    for r in rows:
        if r["agent"] == "G" and r["worth_fixing"]:
            wm = next(j["minutes"] for j in jobs if j["job"] == r["job"])
            r["fix_minutes"] = max(2, int(round(wm * np.exp(np.log(0.42) + rng.normal(0, 0.65)))))
    # the 60 old results judged again: all 18 accepted 2024 agent results and 42 others drawn by lot
    acc_old = [r for r in old if r["accepted"] == "True"]
    rest = [r for r in old if r["accepted"] != "True"]
    pick = [rest[i] for i in rng.choice(len(rest), 42, replace=False)]
    flip_acc = set(rng.choice(18, 3, replace=False).tolist())
    flip_rej = set(rng.choice(42, 2, replace=False).tolist())
    rejudge = [(r, i not in flip_acc) for i, r in enumerate(acc_old)] + [(r, i in flip_rej) for i, r in enumerate(pick)]
    # the workers' results judged again: the same as in 2024, except one result of Bakery 2 that the new judge did not accept
    worker26 = {j["job"]: j["worker_accepted"] for j in jobs}
    b2 = [j["job"] for j in jobs if j["shop"] == "B2" and j["worker_accepted"]]
    worker26[b2[int(rng.integers(len(b2)))]] = False
    return rows, rejudge, worker26


def binof(m):
    return next(lab for lo, hi, lab in BINS if lo <= m <= hi)


def tables(jobs, old, rows, rejudge, worker26):
    T = {}
    J = {j["job"]: j for j in jobs}
    byagent = {a: [r for r in rows if r["agent"] == a] for a in AGENTS}
    anyjob = {r["job"] for r in rows if r["accepted"]}
    old_any = {r["job"] for r in old if r["accepted"] == "True"}
    rws = []
    for a in AGENTS:
        rr = byagent[a]
        k = sum(r["accepted"] for r in rr)
        fx = sum(r["worth_fixing"] for r in rr)
        rws.append([f"Agent {a}", str(k), pct(k, 180), str(fx), f"{np.median([r['minutes'] for r in rr]):.0f}", f"{np.median([r['cost'] for r in rr]):.2f}",
                    f"{sum(r['cost'] for r in rr) / k:.0f}"])
    rws.append(["Any of the eight agents", str(len(anyjob)), pct(len(anyjob), 180), "", "", "", ""])
    rws.append(["Best agent of 2024 (Agent A)", "6", pct(6, 180), "", "", "", ""])
    rws.append(["Any of the six agents of 2024", str(len(old_any)), pct(len(old_any), 180), "", "", "", ""])
    rws.append(["Shop workers, judged again in 2026", str(sum(worker26.values())), pct(sum(worker26.values()), 180), "", "", "", ""])
    T["agents"] = table("Jobs finished well enough for the shop owner, by agent (180 jobs).",
                        ["", "Jobs accepted", "Per cent (95% interval)", "Not accepted but worth fixing", "Median minutes per run", "Median cost per run (crowns)",
                         "Cost per accepted job (crowns)"], rws,
                        "Interval: Wilson score method. Worth fixing: the owner said that fixing the result would take less time than doing the job anew. "
                        "Cost per accepted job: the cost of all 180 runs divided by the number of accepted jobs.")
    S = {"any": len(anyjob), "old_any": len(old_any)}
    # by type
    rws = []
    for t, name in TYPES.items():
        ids = [j["job"] for j in jobs if j["type"] == t]
        oldA = sum(1 for r in old if r["agent"] == "A" and r["accepted"] == "True" and J[r["job"]]["type"] == t)
        g = sum(1 for r in byagent["G"] if r["accepted"] and J[r["job"]]["type"] == t)
        rws.append([name, str(len(ids)), str(oldA), str(len([x for x in ids if x in old_any])), f"{g} ({100 * g / len(ids):.0f}%)",
                    f"{len([x for x in ids if x in anyjob])} ({100 * len([x for x in ids if x in anyjob]) / len(ids):.0f}%)"])
    rws.append(["All jobs", "180", "6", str(len(old_any)), f"61 ({100 * 61 / 180:.0f}%)", f"{len(anyjob)} ({100 * len(anyjob) / 180:.0f}%)"])
    T["types"] = table("Jobs finished by job type, 2024 and 2026.", ["Job type", "Jobs", "2024: best agent", "2024: any agent", "2026: best agent", "2026: any agent"], rws,
                       "Best agent: Agent A in 2024, Agent G in 2026. Job types as sorted in the first round.")
    # by length
    rws = []
    S["bins"] = {}
    for lo, hi, lab in BINS:
        ids = [j["job"] for j in jobs if lo <= j["minutes"] <= hi]
        g = sum(1 for r in byagent["G"] if r["accepted"] and r["job"] in ids)
        an = len([x for x in ids if x in anyjob])
        S["bins"][lab] = (len(ids), len([x for x in ids if x in old_any]), g, an)
        rws.append([lab, str(len(ids)), str(len([x for x in ids if x in old_any])), f"{g} ({100 * g / len(ids):.0f}%)", f"{an} ({100 * an / len(ids):.0f}%)"])
    T["length"] = table("Jobs finished by the time that the shop worker needed for the job.", ["Worker's time", "Jobs", "2024: any agent", "2026: best agent", "2026: any agent"], rws,
                        "Worker's time from the job diaries of the first round. The 61 jobs of Agent G had taken the workers "
                        f"{sum(J[r['job']]['minutes'] for r in byagent['G'] if r['accepted']):,} of the {sum(j['minutes'] for j in jobs):,} minutes of all 180 jobs "
                        f"({100 * sum(J[r['job']]['minutes'] for r in byagent['G'] if r['accepted']) / sum(j['minutes'] for j in jobs):.1f}%).")
    # failures
    fails26 = [r for r in rows if not r["accepted"]]
    fails24 = [r for r in old if r["accepted"] != "True"]
    gfails = [r for r in byagent["G"] if not r["accepted"]]
    rws = []
    for reason in REASONS:
        a = sum(1 for r in fails24 if OLD_REASON[r["reason"]] == reason)
        b = sum(1 for r in fails26 if r["reason"] == reason)
        c = sum(1 for r in gfails if r["reason"] == reason)
        rws.append([reason, f"{a} ({100 * a / len(fails24):.1f}%)", f"{b} ({100 * b / len(fails26):.1f}%)", f"{c} ({100 * c / len(gfails):.1f}%)"])
    rws.append(["All results not accepted", str(len(fails24)), str(len(fails26)), str(len(gfails))])
    T["failures"] = table("Main reason why agent results were not accepted.", ["Reason", "2024, six agents", "2026, eight agents", "2026, Agent G"], rws,
                          "The reasons were sorted with the same rules as in the first round.")
    S["fails26"] = len(fails26)
    rws = []
    for t, name in TYPES.items():
        ff = [r for r in fails26 if J[r["job"]]["type"] == t]
        rws.append([name, str(len(ff))] + [f"{100 * sum(r['reason'] == x for r in ff) / len(ff):.0f}%" for x in REASONS])
    T["failtypes"] = table("Main reason why agent results were not accepted in 2026, by job type (per cent of the results not accepted).",
                           ["Job type", "Results not accepted", "Not complete", "Misread", "File broken", "Made-up facts", "No result"], rws)
    # judging again
    same = sum(1 for r, now in rejudge if (r["accepted"] == "True") == now)
    a11 = sum(1 for r, now in rejudge if r["accepted"] == "True" and now)
    a10 = sum(1 for r, now in rejudge if r["accepted"] == "True" and not now)
    a01 = sum(1 for r, now in rejudge if r["accepted"] != "True" and now)
    a00 = sum(1 for r, now in rejudge if r["accepted"] != "True" and not now)
    n = 60
    po = (a11 + a00) / n
    pe = ((a11 + a10) * (a11 + a01) + (a01 + a00) * (a10 + a00)) / n / n
    kappa = (po - pe) / (1 - pe)
    T["rejudge"] = table("Sixty results of 2024 judged again in 2026, without the owners knowing.", ["Judgement in 2024", "Accepted in 2026", "Not accepted in 2026", "All"],
                         [["Accepted", str(a11), str(a10), str(a11 + a10)], ["Not accepted", str(a01), str(a00), str(a01 + a00)],
                          ["All", str(a11 + a01), str(a10 + a00), "60"]],
                         f"Same answer for {same} of 60 results ({100 * same / 60:.0f}%); Cohen's kappa {kappa:.2f}. The 60 results were all 18 accepted agent results of 2024 "
                         "and 42 results drawn by lot from the 1,062 that were not accepted.")
    S.update(same=same, kappa=kappa, a11=a11, a10=a10, a01=a01, a00=a00)
    # shops
    rws = []
    for code, name in SHOPS.items():
        ids = [j["job"] for j in jobs if j["shop"] == code]
        g = sum(1 for r in byagent["G"] if r["accepted"] and r["job"] in ids)
        rws.append([name + (" (new judge)" if code == "B2" else ""), "15", str(len([x for x in ids if x in old_any])), str(g), str(len([x for x in ids if x in anyjob])),
                    f"{sum(1 for r in rows if r['accepted'] and r['job'] in ids)} of 120", str(sum(worker26[x] for x in ids))])
    T["byshop"] = table("Results by shop.", ["Shop", "Jobs", "2024: any agent", "2026: Agent G", "2026: any agent", "2026: all agent results accepted", "Workers' results accepted, 2026"], rws)
    # files
    rws = []
    for lab, f in (("One file", lambda j: j["n_files"] == 1), ("Two files", lambda j: j["n_files"] == 2), ("Three or more files", lambda j: j["n_files"] >= 3),
                   ("A scan or a photo of handwriting", lambda j: j["untidy"]), ("No scan or handwriting", lambda j: not j["untidy"])):
        ids = [j["job"] for j in jobs if f(j)]
        g = sum(1 for r in byagent["G"] if r["accepted"] and r["job"] in ids)
        an = len([x for x in ids if x in anyjob])
        rws.append([lab, str(len(ids)), str(len([x for x in ids if x in old_any])), f"{g} ({100 * g / len(ids):.0f}%)", f"{an} ({100 * an / len(ids):.0f}%)"])
    T["files"] = table("Jobs finished by the files that came with the job.", ["Files", "Jobs", "2024: any agent", "2026: Agent G", "2026: any agent"], rws)
    # fixing time
    fx = [r for r in byagent["G"] if r["worth_fixing"]]
    fm = np.array([r["fix_minutes"] for r in fx])
    wm = np.array([J[r["job"]]["minutes"] for r in fx])
    S.update(nfix=len(fx), fix_med=float(np.median(fm)), wm_med=float(np.median(wm)), longer=int((fm > wm).sum()), saved=int((wm - fm).sum()),
             fix_sum=int(fm.sum()), wm_sum=int(wm.sum()))
    rws = []
    for t, name in TYPES.items():
        ff = [r for r in fx if J[r["job"]]["type"] == t]
        if ff:
            a_ = np.array([r["fix_minutes"] for r in ff])
            b_ = np.array([J[r["job"]]["minutes"] for r in ff])
            rws.append([name, str(len(ff)), f"{np.median(a_):.0f}", f"{np.median(b_):.0f}", str(int((a_ > b_).sum()))])
    rws.append(["All", str(len(fx)), f"{np.median(fm):.0f}", f"{np.median(wm):.0f}", str(int((fm > wm).sum()))])
    T["fixing"] = table("Results of Agent G that the owners judged worth fixing: time to fix them, and the worker's time for the same job.",
                        ["Job type", "Results worth fixing", "Median minutes to fix", "Median minutes of the worker", "Fixing took longer than the worker"], rws,
                        "The owner or the worker who had done the job in 2024 fixed the result and noted the minutes. "
                        f"In all, fixing took {S['fix_sum']:,} minutes; the workers had needed {S['wm_sum']:,} minutes for the same {S['nfix']} jobs.")
    # every job
    rws = []
    for j in jobs:
        k26 = sum(1 for r in rows if r["job"] == j["job"] and r["accepted"])
        g = next(r for r in byagent["G"] if r["job"] == j["job"])
        rws.append([j["job"], j["type"], str(j["minutes"]), str(j["old_any"]), str(k26), "yes" if g["accepted"] else ("fix" if g["worth_fixing"] else "-")])
    T["jobs"] = table("Every job: agents whose result was accepted in 2024 (of six) and 2026 (of eight), and the result of Agent G.",
                      ["Job", "Type", "Worker's minutes", "2024", "2026", "Agent G"], rws,
                      "Type: W writing, T tables and numbers, P planning, M several files. Agent G: yes accepted; fix not accepted but worth fixing; - neither. "
                      "The short form of every job is in Appendix B of the first report.", small=True)
    return T, S


def figures(jobs, old, rows, S):
    k26 = [sum(r["accepted"] for r in rows if r["agent"] == a) for a in AGENTS]
    k24 = [sum(1 for r in old if r["agent"] == a and r["accepted"] == "True") for a in "ABCDEF"]
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    labels = [f"{a} (2024)" for a in "ABCDEF"] + [f"{a} (2026)" for a in AGENTS]
    vals = k24 + k26
    for i, k in enumerate(vals):
        m, lo, hi = wilson(k, 180)
        c = "#8c8c8c" if i < 6 else ACCENT
        ax.plot([lo, hi], [i, i], color=c, lw=1.2)
        ax.plot(m, i, "o", color=c, ms=5)
    ax.set_yticks(range(len(vals)), labels, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 45)
    ax.set_xlabel("Jobs accepted by the shop owner (per cent of 180)")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    J = {j["job"]: j for j in jobs}
    pos = np.arange(4)
    old_any = {r["job"] for r in old if r["accepted"] == "True"}
    for off, label, color, fn in ((-0.27, "2024: any agent", "#a9c1dc", lambda t: len([j for j in jobs if j["type"] == t and j["job"] in old_any])),
                                  (0.0, "2026: Agent G", ACCENT, lambda t: sum(1 for r in rows if r["agent"] == "G" and r["accepted"] and J[r["job"]]["type"] == t)),
                                  (0.27, "2026: any agent", "#5b84b1", lambda t: len({r["job"] for r in rows if r["accepted"] and J[r["job"]]["type"] == t}))):
        ax.bar(pos + off, [100 * fn(t) / sum(1 for j in jobs if j["type"] == t) for t in TYPES], 0.26, color=color, label=label)
    ax.set_xticks(pos, [f"{n}\n({sum(1 for j in jobs if j['type'] == t)} jobs)" for t, n in TYPES.items()], fontsize=8)
    ax.set_ylabel("Jobs finished (per cent)")
    ax.legend(fontsize=7, frameon=False)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    labs = list(S["bins"])
    pos = np.arange(len(labs))
    ax.bar(pos - 0.2, [100 * S["bins"][l][1] / S["bins"][l][0] for l in labs], 0.4, color="#a9c1dc", label="2024: any agent")
    ax.bar(pos + 0.2, [100 * S["bins"][l][2] / S["bins"][l][0] for l in labs], 0.4, color=ACCENT, label="2026: Agent G")
    ax.set_xticks(pos, [l.replace(" minutes", "\nminutes") for l in labs], fontsize=7.5)
    ax.set_ylabel("Jobs finished (per cent)")
    ax.legend(fontsize=7, frameon=False)
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    x = np.linspace(2024.5, 2029, 200)
    p24, p26 = 100 * 6 / 180, 100 * 61 / 180
    lin = p24 + (p26 - p24) * (x - 2024.5) / 1.5
    rate = np.log(p26 / p24) / 1.5
    expo = p24 * np.exp(rate * (x - 2024.5))
    cap = 45
    slow = cap - (cap - p24) * np.exp(np.log((cap - p26) / (cap - p24)) * (x - 2024.5) / 1.5)
    ax.plot(x, np.minimum(lin, 100), color=DARK, lw=1, ls="--", label="A straight line")
    ax.plot(x, np.minimum(expo, 100), color="#c0504d", lw=1, ls=":", label="Growth that speeds up")
    ax.plot(x, slow, color="#5b84b1", lw=1, ls="-.", label="Growth that levels off")
    ax.plot([2024.5, 2026], [p24, p26], "o", color=ACCENT, ms=7, zorder=5, label="Measured: best agent")
    ax.set_ylim(0, 100)
    ax.set_xlim(2024.3, 2029)
    ax.set_ylabel("Jobs finished (per cent)")
    ax.set_xlabel("Year")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    save_figure(fig, HERE, "fig4.png")


def main():
    jobs, old = load()
    rows, rejudge, worker26 = simulate(jobs, old)
    T, S = tables(jobs, old, rows, rejudge, worker26)
    save_tables(HERE, T)
    figures(jobs, old, rows, S)
    with open(HERE / "results2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["job", "agent", "accepted", "reason", "worth_fixing", "agent_minutes", "cost", "fix_minutes"])
        for r in rows:
            w.writerow([r["job"], r["agent"], r["accepted"], r["reason"], r["worth_fixing"], r["minutes"], r["cost"], r.get("fix_minutes", "")])
    return S


if __name__ == "__main__":
    S = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        if k == "jobs":
            continue
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
        if t.get("note"):
            print("note:", t["note"])
    print({k: v for k, v in S.items() if k != "bins"})
