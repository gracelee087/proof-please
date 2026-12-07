"""Made-up data of the overview of breath machines in the lab and in clinics (s-b04). Every test, person and number here is invented for the game
Proof, Please! src/make_papers.py runs main(); it writes clinic_patients.csv, tables.json and the figures next to this file."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ACCENT, DARK, pct, plt, save_figure, save_tables, table, wilson  # noqa: E402

# test id, setting, year, place, machine, people, positive, found, negative, false alarms, full data
TESTS = [
    ("L1", "lab", "2022", "Lantern Hill Hospital, testing area", "Machine A (Neon School of Science design)", 400, 100, 88, 300, 27, True),
    ("L2", "lab", "2021", "laboratory of Maker B", "Machine B", 650, 200, 170, 450, 45, False),
    ("L3", "lab", "2023", "Neon School of Science, sample room", "Machine C", 520, 160, 146, 360, 29, True),
    ("C1", "clinic", "2022", "clinic in Flood Street", "Machine B", 560, 130, 81, 430, 73, False),
    ("C2", "clinic", "2023", "clinic in Tin Roof", "Machine A (Neon School of Science design)", 310, 70, 49, 240, 38, True),
    ("C3", "clinic", "2024", "clinic in Arcade Harbor", "Machine C", 900, 180, 133, 720, 130, True),
]
RETRAIN = ("C2b", 260, 62, 49, 198, 30)  # the Tin Roof clinic after training the program again with its own samples
FACTORS = [("ate", "Had eaten or drunk within 2 hours", 0.34, 0.55), ("smoked", "Had smoked within 2 hours", 0.17, 1.3),
           ("mouth", "Had used mouthwash or brushed teeth within 2 hours", 0.11, 0.8), ("lung", "Known other illness of the airways or lungs", 0.10, 1.1),
           ("old_set", "Machine last set anew more than 3 weeks before", None, 1.0)]


def top_k(rng, scores, k):
    order = np.argsort(-(scores + rng.normal(0, 1e-9, len(scores))))
    out = np.zeros(len(scores), bool)
    out[order[:k]] = True
    return out


def clinic(rng, tid, n_pos, found, n_neg, fa, old_share):
    """Patients of one clinic test; who gets a virus signal is decided by a made-up risk that depends on the factors, so that the totals are exact."""
    P = []
    for virus, n in ((True, n_pos), (False, n_neg)):
        for _ in range(n):
            p = {"test": tid, "virus": virus, "symptoms": bool(rng.random() < (0.72 if virus else 0.55))}
            for key, _, share, _ in FACTORS[:4]:
                p[key] = bool(rng.random() < share)
            p["old_set"] = bool(rng.random() < old_share)
            P.append(p)
    for virus, k in ((True, found), (False, fa)):
        idx = [i for i, p in enumerate(P) if p["virus"] == virus]
        if virus:
            s = np.array([1.2 * P[i]["symptoms"] - 0.5 * P[i]["ate"] - 0.4 * P[i]["mouth"] + rng.normal(0, 1) for i in idx])
        else:
            s = np.array([sum(w * P[i][key] for key, _, _, w in FACTORS) + 0.3 * P[i]["symptoms"] + rng.normal(0, 2.2) for i in idx])
        for i, sig in zip(idx, top_k(rng, s, k)):
            P[i]["signal"] = bool(sig)
    return P


def make():
    rng = np.random.default_rng(2024)
    C2 = clinic(rng, "C2", 70, 49, 240, 38, 0.46)
    C3 = clinic(rng, "C3", 180, 133, 720, 130, 0.22)
    C2b = clinic(rng, "C2b", 62, 49, 198, 30, 0.08)
    return C2 + C3 + C2b


def tables(P):
    t = {}
    t["tests"] = table("The six tests of breath machines for harbor flu in the Harbor Lands, 2021 to 2024.", ["Test", "Setting", "Year", "Place", "Machine",
                       "People", "Full data seen"], [[tid, s, y, pl, m, n, "yes" if full else "no"] for tid, s, y, pl, m, n, *_, full in TESTS],
                       "Machine A was built from the published design of the Neon School of Science; Makers B and C sell their machines. The tests in the lab took "
                       "samples under strict rules; the tests in clinics took samples from ordinary patients during ordinary work.", small=True,
                       widths=[6, 8, 6, 26, 30, 9, 9])
    rows = []
    for tid, s, y, pl, m, n, pos, fd, neg, fa, full in TESTS:
        rows.append([tid, s, f"{fd} of {pos}", pct(fd, pos), f"{fa} of {neg}", pct(fa, neg)])
    t["results"] = table("Results of the six tests.", ["Test", "Setting", "Found", "Per cent found (95% interval)", "False alarms", "Per cent false alarms (95% interval)"],
                         rows, "Found: samples or patients with a positive lab test that the machine flagged. False alarms: those with a negative lab test that it flagged.",
                         widths=[7, 9, 14, 25, 14, 31])
    rows = []
    for s in ("lab", "clinic"):
        x = [tt for tt in TESTS if tt[1] == s]
        pos, fd, neg, fa = (sum(tt[k] for tt in x) for k in (6, 7, 8, 9))
        rows.append([s, len(x), sum(tt[5] for tt in x), f"{min(round(100 * tt[7] / tt[6]) for tt in x)}% to {max(round(100 * tt[7] / tt[6]) for tt in x)}%",
                     pct(fd, pos), f"{100 * np.mean([tt[9] / tt[8] for tt in x]):.1f}%", pct(fa, neg)])
    t["pooled"] = table("Tests in the lab and in clinics compared.", ["Setting", "Tests", "People", "Found, range", "Found, all tests together",
                        "False alarms, mean of tests", "False alarms, all tests together"], rows,
                        "All tests together: counts of the three tests added up. Mean of tests: average of the three per cents.", widths=[10, 8, 9, 15, 21, 15, 22])
    clin = [p for p in P if p["test"] in ("C2", "C3")]
    neg, posp = [p for p in clin if not p["virus"]], [p for p in clin if p["virus"]]
    rows = []
    for key, name, *_ in FACTORS:
        a, b = [p for p in neg if p[key]], [p for p in neg if not p[key]]
        rows.append([name, f"{sum(p['signal'] for p in a)} of {len(a)}", f"{100 * np.mean([p['signal'] for p in a]):.0f}%",
                     f"{sum(p['signal'] for p in b)} of {len(b)}", f"{100 * np.mean([p['signal'] for p in b]):.0f}%"])
    t["reasons"] = table("False alarms in the two clinic tests with full data, by what the patient had done and by the state of the machine.",
                         ["Patients with a negative lab test", "False alarms, yes", "Per cent", "False alarms, no", "Per cent"], rows,
                         f"Tests C2 and C3 together: {len(neg)} patients with a negative lab test. 'Yes': the patient had done this, or the machine was in this state.",
                         widths=[40, 15, 10, 15, 10])
    rows = []
    for name, f in (("With symptoms", lambda p: p["symptoms"]), ("Without symptoms", lambda p: not p["symptoms"]),
                    ("Had eaten or drunk within 2 hours", lambda p: p["ate"]), ("Had not eaten or drunk", lambda p: not p["ate"]),
                    ("Mouthwash or brushed teeth within 2 hours", lambda p: p["mouth"])):
        x = [p for p in posp if f(p)]
        rows.append([name, f"{sum(p['signal'] for p in x)} of {len(x)}", pct(sum(p["signal"] for p in x), len(x))])
    t["found"] = table("Patients with the virus found in the two clinic tests with full data.", ["Patients with a positive lab test", "Found", "Per cent (95% interval)"],
                       rows, f"Tests C2 and C3 together: {len(posp)} patients with a positive lab test.", widths=[46, 20, 34])
    t["conditions"] = table("Conditions of the six tests.", ["Test", "Rules about food, drink and smoking", "Who ran the machine", "Set anew",
                            "Staff knew the lab result", "Cut-off fixed in advance"], [
        ["L1", "yes, 2 hours", "trained study staff", "every week", "no", "yes"],
        ["L2", "yes, 2 hours", "staff of the maker", "every week", "no", "yes"],
        ["L3", "yes, 2 hours", "trained study staff", "every week", "no", "yes"],
        ["C1", "no", "clinic nurses", "every month, as advised", "no", "yes"],
        ["C2", "no", "clinic nurses", "irregularly", "no", "yes"],
        ["C3", "no", "clinic nurses", "every month, some weeks later", "no", "yes"]],
        "From the reports and, where available, the full data. In all six tests the lab result came the next day, after the machine result had been recorded.",
        widths=[7, 20, 19, 20, 17, 17])
    _, n, pos, fd, neg, fa = RETRAIN
    c2 = TESTS[4]
    t["retrain"] = table("The clinic in Tin Roof before and after training the program again with its own samples.", ["Period", "Patients", "Found",
                         "Per cent found (95% interval)", "False alarms", "Per cent false alarms (95% interval)"], [
        ["Before (test C2), 2023", c2[5], f"{c2[7]} of {c2[6]}", pct(c2[7], c2[6]), f"{c2[9]} of {c2[8]}", pct(c2[9], c2[8])],
        ["After, 2023 to 2024", n, f"{fd} of {pos}", pct(fd, pos), f"{fa} of {neg}", pct(fa, neg)]],
        "The program was trained again with 600 samples collected in the clinic itself. The patients after training were other patients.",
        widths=[20, 10, 12, 22, 13, 23])
    return t


def figures(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.8), sharey=True)
    labels = [f"{tt[0]} ({tt[1]})" for tt in TESTS]
    for ax, (k_pos, k_hit, title) in zip(axes, ((6, 7, "Found (per cent)"), (8, 9, "False alarms (per cent)"))):
        for i, tt in enumerate(TESTS):
            v, lo, hi = wilson(tt[k_hit], tt[k_pos])
            col = ACCENT if tt[1] == "lab" else "#c0504d"
            ax.plot([lo, hi], [i, i], color=col, lw=1.4)
            ax.scatter([v], [i], color=col, zorder=3, s=22)
        ax.set_xlabel(title)
        ax.set_yticks(range(len(TESTS)), labels, fontsize=8)
        ax.invert_yaxis()
    axes[0].set_xlim(40, 100)
    axes[1].set_xlim(0, 30)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    for tt in TESTS:
        col = ACCENT if tt[1] == "lab" else "#c0504d"
        ax.scatter(100 * tt[9] / tt[8], 100 * tt[7] / tt[6], s=tt[5] / 5, color=col, alpha=0.8, lw=0)
        ax.annotate(tt[0], (100 * tt[9] / tt[8], 100 * tt[7] / tt[6]), xytext=(6, -3), textcoords="offset points", fontsize=8)
    _, n, pos, fd, neg, fa = RETRAIN
    ax.scatter(100 * fa / neg, 100 * fd / pos, s=n / 5, facecolor="none", edgecolor="#c0504d")
    ax.annotate("C2 after\nnew training", (100 * fa / neg, 100 * fd / pos), xytext=(6, -3), textcoords="offset points", fontsize=7.5)
    ax.set_xlabel("False alarms (per cent)")
    ax.set_ylabel("Found (per cent)")
    ax.set_xlim(0, 25)
    ax.set_ylim(55, 95)
    save_figure(fig, HERE, "fig2.png")

    clin = [p for p in P if p["test"] in ("C2", "C3") and not p["virus"]]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    names, vals, ns = [], [], []
    for key, name, *_ in FACTORS:
        a = [p for p in clin if p[key]]
        names.append(name.replace(" within 2 hours", "\nwithin 2 hours").replace(" more than 3 weeks before", "\nmore than 3 weeks before"))
        vals.append(100 * np.mean([p["signal"] for p in a]))
    none = [p for p in clin if not any(p[k] for k, *_ in FACTORS)]
    names.append("None of these")
    vals.append(100 * np.mean([p["signal"] for p in none]))
    ax.barh(range(len(vals)), vals, color=["#c0504d"] * 5 + [ACCENT], height=0.6)
    for i, v in enumerate(vals):
        ax.text(v + 0.6, i, f"{v:.0f}%", va="center", fontsize=8)
    ax.set_yticks(range(len(vals)), names, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("False alarms among patients with a negative lab test (per cent)")
    save_figure(fig, HERE, "fig3.png")
    fig, ax = plt.subplots(figsize=(6.4, 2.4))
    keys = [k for k, *_ in FACTORS]
    groups = [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3 or more", 3, 9)]
    vals, ns = [], []
    for name, lo, hi in groups:
        x = [p for p in clin if lo <= sum(p[k] for k in keys) <= hi]
        vals.append(100 * np.mean([p["signal"] for p in x]))
        ns.append((len(x), sum(p["signal"] for p in x)))
    ax.bar(range(4), vals, color=[ACCENT, "#5b84b1", "#c0504d", "#8b2f2c"], width=0.6)
    for i, (v, (n, k)) in enumerate(zip(vals, ns)):
        ax.text(i, v + 1, f"{k} of {n}", ha="center", fontsize=8)
    ax.set_xticks(range(4), [g[0] for g in groups])
    ax.set_xlabel("Number of the five factors in Table 4 that applied")
    ax.set_ylabel("False alarms (per cent)")
    ax.set_ylim(0, max(vals) + 10)
    save_figure(fig, HERE, "fig4.png")
    return len(none), sum(p["signal"] for p in none), ns


def main():
    P = make()
    with open(HERE / "clinic_patients.csv", "w", newline="", encoding="utf-8") as f:
        keys = ["test", "virus", "symptoms", "ate", "smoked", "mouth", "lung", "old_set", "signal"]
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(P)
    save_tables(HERE, tables(P))
    return P, figures(P)


if __name__ == "__main__":
    P, none = main()
    import json
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name, tb in t.items():
        print(f"\n== {name}: {tb['caption']}")
        print(" | ".join(tb["header"]))
        for row in tb["rows"]:
            print(" | ".join(str(c) for c in row))
    print("\nclinic negatives with none of the factors:", none[0], "false alarms", none[1], "| by number of factors (people, false alarms):", none[2])
    for tid in ("C2", "C3", "C2b"):
        x = [p for p in P if p["test"] == tid and not p["virus"]]
        print(tid, "old_set share", round(np.mean([p["old_set"] for p in x]), 2), "FA among old_set", sum(p["signal"] for p in x if p["old_set"]),
              "of", sum(p["old_set"] for p in x))
