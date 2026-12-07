"""Made-up data of the phone survey about the breath tip (s-b05). Every person and number here is invented for the game Proof, Please!
src/make_papers.py runs main(); it writes people.csv, tables.json and the figures next to this file."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ACCENT, DARK, SHADES, pct, plt, save_figure, save_tables, table  # noqa: E402

AGES = ["18 to 29", "30 to 44", "45 to 59", "60 to 74", "75 and over"]
AGE_N = [240, 360, 405, 345, 150]
AGE_CITY = [20, 26, 25, 20, 9]
DISTRICTS = ["Neon School", "Arcade Harbor", "Flood Street", "Lantern Hill", "Old Mill", "Tin Roof"]
DIST_N = [280, 310, 230, 260, 220, 200]
DIST_CITY = [18, 21, 15, 17, 15, 14]
WHERE = [("family chat", 547), ("chat with friends or colleagues", 221), ("public post", 115), ("other: told in person, radio, notice", 77)]
WHY = [("it named a hospital", 87), ("so many people had sent it", 56), ("it sounded logical", 22), ("a family member sent it", 17)]


def pick(rng, idx, k, weights):
    w = np.asarray(weights, float)
    return set(rng.choice(idx, k, replace=False, p=w / w.sum()).tolist())


def make():
    rng = np.random.default_rng(2102)
    n = 1500
    age = np.repeat(np.arange(5), AGE_N)
    rng.shuffle(age)
    dist = np.repeat(np.arange(6), DIST_N)
    rng.shuffle(dist)
    women = np.zeros(n, bool)
    women[rng.choice(n, 790, replace=False)] = True
    chats = np.clip(rng.normal(3.2 - 0.35 * age, 1.0), 0, 6).round().astype(int)  # family/friend chat groups used daily
    idx = np.arange(n)
    seen = pick(rng, idx, 960, 0.5 + 0.12 * chats + 0.05 * (age == 2) + 0.08 * (age == 3))
    s_idx = np.array(sorted(seen))
    where = {}
    pool = list(s_idx)
    for (name, k), bias in zip(WHERE, (lambda i: 1 + 0.5 * age[i], lambda i: 2.2 - 0.3 * age[i], lambda i: 1.8 - 0.3 * age[i], lambda i: 1.0)):
        chosen = pick(rng, np.array(pool), k, [max(0.1, bias(i)) for i in pool]) if k < len(pool) else set(pool)
        for i in chosen:
            where[i] = name
        pool = [i for i in pool if i not in chosen]
    believed = pick(rng, s_idx, 182, [0.6 + 0.35 * age[i] + (0.6 if where[i] == "family chat" else 0) for i in s_idx])
    b_idx = np.array(sorted(believed))
    skipped = pick(rng, b_idx, 42, [1.0 + 0.2 * (age[i] < 2) for i in b_idx])
    fwd_b = pick(rng, b_idx, 75, [1.0 + 0.3 * age[i] for i in b_idx])
    nb_idx = np.array(sorted(seen - believed))
    fwd_nb = pick(rng, nb_idx, 47, [1.0 + 0.2 * age[i] for i in nb_idx])
    tried = pick(rng, s_idx, 233, [3.0 if i in believed else 1.0 for i in s_idx]) | set()
    why = {}
    pool = list(b_idx)
    for name, k in WHY:
        chosen = set(rng.choice(pool, k, replace=False).tolist()) if k < len(pool) else set(pool)
        for i in chosen:
            why[i] = name
        pool = [i for i in pool if i not in chosen]
    people = []
    for i in idx:
        people.append({"id": f"R{i + 1:04d}", "age": AGES[age[i]], "sex": "F" if women[i] else "M", "district": DISTRICTS[dist[i]], "chats": int(chats[i]),
                       "seen": i in seen, "where": where.get(i, ""), "believed": i in believed, "tried": i in tried, "skipped": i in skipped,
                       "forwarded": i in fwd_b or i in fwd_nb, "why": why.get(i, "")})
    return people


def rake(people):
    w = np.ones(len(people))
    a = np.array([AGES.index(p["age"]) for p in people])
    d = np.array([DISTRICTS.index(p["district"]) for p in people])
    s = np.array([p["sex"] == "F" for p in people])
    for _ in range(50):
        for k in range(5):
            w[a == k] *= AGE_CITY[k] / 100 * len(w) / w[a == k].sum()
        for k in range(6):
            w[d == k] *= DIST_CITY[k] / 100 * len(w) / w[d == k].sum()
        for k, share in ((True, 0.51), (False, 0.49)):
            w[s == k] *= share * len(w) / w[s == k].sum()
    return w


def tables(P, w):
    t = {}
    t["response"] = table("From phone numbers to interviews.", ["Step", "Numbers", "Per cent of the step before"], [
        ["Phone numbers drawn by lot from the city's phone register", "4,120", ""], ["Not in use or a business", "610", "14.8%"],
        ["No answer after six calls", "1,200", "34.2%"], ["Answered", "2,310", "65.8%"], ["Refused or broke off", "792", "34.3%"],
        ["Not an adult living in the city", "18", "0.8%"], ["Completed interviews", "1,500", "64.9%"]],
        "Calls were made from 1 to 26 February 2021, at different times of the day and on all days of the week. Per cents: line 2 of all 4,120 numbers; "
        "lines 3 and 4 of the 3,510 numbers in use; lines 5 to 7 of the 2,310 numbers answered.")
    rows = []
    for k, name in enumerate(AGES):
        rows.append([f"Age {name}", AGE_N[k], f"{100 * AGE_N[k] / 1500:.0f}%", f"{AGE_CITY[k]}%"])
    rows.append(["Women", 790, f"{100 * 790 / 1500:.0f}%", "51%"])
    for k, name in enumerate(DISTRICTS):
        rows.append([name, DIST_N[k], f"{100 * DIST_N[k] / 1500:.0f}%", f"{DIST_CITY[k]}%"])
    t["sample"] = table("The people interviewed and the adults of the city.", ["Group", "Interviewed", "Share of interviews", "Share of the city's adults"], rows,
                        "City shares from the city's register of residents, January 2021.")
    seen = [p for p in P if p["seen"]]
    bel = [p for p in seen if p["believed"]]
    nb = [p for p in seen if not p["believed"]]
    t["chain"] = table("From seeing the tip to acting on it.", ["Step", "People", "Of the step before", "Per cent (95% interval)"], [
        ["Interviewed", 1500, "", ""], ["Had seen the tip", len(seen), "of 1,500", pct(len(seen), 1500)],
        ["Believed it at the time", len(bel), f"of {len(seen)} who had seen it", pct(len(bel), len(seen))],
        ["Skipped a real test because of it", sum(p["skipped"] for p in bel), f"of {len(bel)} who believed it", pct(sum(p["skipped"] for p in bel), len(bel))],
        ["Sent it on (believers)", sum(p["forwarded"] for p in bel), f"of {len(bel)} who believed it", pct(sum(p["forwarded"] for p in bel), len(bel))],
        ["Sent it on (did not believe it)", sum(p["forwarded"] for p in nb), f"of {len(nb)} who did not believe it", pct(sum(p["forwarded"] for p in nb), len(nb))],
        ["Both skipped a test and sent it on", sum(p["skipped"] and p["forwarded"] for p in bel), f"of {len(bel)} who believed it",
         pct(sum(p["skipped"] and p["forwarded"] for p in bel), len(bel))],
        ["Tried the breath test themselves", sum(p["tried"] for p in seen), f"of {len(seen)} who had seen it", pct(sum(p["tried"] for p in seen), len(seen))],
        ["Tried it (believers)", sum(p["tried"] for p in bel), f"of {len(bel)} who believed it", pct(sum(p["tried"] for p in bel), len(bel))],
        ["Tried it (did not believe it)", sum(p["tried"] for p in nb), f"of {len(nb)} who did not believe it", pct(sum(p["tried"] for p in nb), len(nb))]],
        "Unweighted numbers. Table 7 gives the same shares weighted to the adults of the city.", widths=[34, 14, 26, 26])
    rows = []
    for name, _ in WHERE:
        x = [p for p in seen if p["where"] == name]
        rows.append([name, len(x), f"{100 * len(x) / len(seen):.0f}%", f"{sum(p['believed'] for p in x)} ({100 * sum(p['believed'] for p in x) / len(x):.0f}%)"])
    t["where"] = table("Where people had first seen the tip, and how many of them believed it.", ["Where", "People", "Share of those who had seen it",
                       "Believed it"], rows, f"{len(seen)} people who had seen the tip. Last column: number and share of the people in the line.")
    rows = []
    for k, name in enumerate(AGES):
        x = [p for p in P if p["age"] == name]
        s = [p for p in x if p["seen"]]
        b = [p for p in s if p["believed"]]
        rows.append([name, len(x), f"{100 * len(s) / len(x):.0f}%", f"{100 * len(b) / len(s):.0f}%", f"{sum(p['skipped'] for p in b)} of {len(b)}",
                     f"{100 * sum(p['forwarded'] for p in s) / len(s):.0f}%", f"{100 * sum(p['where'] == 'family chat' for p in s) / len(s):.0f}%"])
    t["ages"] = table("The tip in age groups.", ["Age", "Interviewed", "Had seen it", "Believed it (of those who saw it)", "Skipped a test (believers)",
                                                 "Sent it on (of those who saw it)", "Saw it first in a family chat"], rows, "Per cents of the people in each age group.")
    rows = [[name, sum(p["why"] == name for p in bel), f"{100 * sum(p['why'] == name for p in bel) / len(bel):.0f}%"] for name, _ in WHY]
    t["why"] = table("Why the believers had trusted the tip: the first reason they gave.", ["Reason", "People", "Share of believers"], rows,
                     f"{len(bel)} people who said that they had believed the tip. Free answers, sorted into groups by two of us.")
    ws = np.array([1.0 if p["seen"] else 0.0 for p in P])
    def wshare(cond, base):
        num = sum(wi for wi, p in zip(w, P) if base(p) and cond(p))
        den = sum(wi for wi, p in zip(w, P) if base(p))
        return f"{100 * num / den:.1f}%"
    t["weighted"] = table("Main shares without and with weights.", ["Share", "Unweighted", "Weighted to the city's adults"], [
        ["Had seen the tip (of all)", f"{100 * len(seen) / 1500:.1f}%", wshare(lambda p: p["seen"], lambda p: True)],
        ["Believed it (of those who saw it)", f"{100 * len(bel) / len(seen):.1f}%", wshare(lambda p: p["believed"], lambda p: p["seen"])],
        ["Skipped a real test (of believers)", f"{100 * sum(p['skipped'] for p in bel) / len(bel):.1f}%", wshare(lambda p: p["skipped"], lambda p: p["believed"])],
        ["Sent it on (of believers)", f"{100 * sum(p['forwarded'] for p in bel) / len(bel):.1f}%", wshare(lambda p: p["forwarded"], lambda p: p["believed"])],
        ["Sent it on (of those who did not believe it)", f"{100 * sum(p['forwarded'] for p in nb) / len(nb):.1f}%",
         wshare(lambda p: p["forwarded"], lambda p: p["seen"] and not p["believed"])]],
        "Weights make the interviewed people match the city's adults by age group, sex and district (raking).", widths=[44, 26, 30])
    return t


def figures(P):
    seen = [p for p in P if p["seen"]]
    bel = [p for p in seen if p["believed"]]
    steps = [("Interviewed", 1500), ("Had seen the tip", len(seen)), ("Believed it", len(bel)), ("Sent it on\n(believers)", sum(p["forwarded"] for p in bel)),
             ("Skipped a\nreal test", sum(p["skipped"] for p in bel))]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.bar(range(len(steps)), [s[1] for s in steps], color=[DARK, ACCENT, "#5b84b1", "#a9c1dc", "#c0504d"], width=0.6)
    for k, (_, v) in enumerate(steps):
        ax.text(k, v + 25, f"{v:,}", ha="center", fontsize=8)
    ax.set_xticks(range(len(steps)), [s[0] for s in steps], fontsize=8)
    ax.set_ylabel("People")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    x = np.arange(5)
    for off, (label, f) in zip((-0.27, 0, 0.27), (("Had seen it", lambda xs: [p for p in xs if p["seen"]]),
                                                  ("Believed it (of those who saw it)", None), ("Sent it on (of those who saw it)", None))):
        vals = []
        for name in AGES:
            xs = [p for p in P if p["age"] == name]
            s = [p for p in xs if p["seen"]]
            vals.append(100 * len(s) / len(xs) if f else (100 * sum(p["believed"] for p in s) / len(s) if "Believed" in label else 100 * sum(p["forwarded"] for p in s) / len(s)))
        ax.bar(x + off, vals, width=0.26, label=label, color={"Had seen it": ACCENT}.get(label, "#a9c1dc" if "Believed" in label else "#5b84b1"))
    ax.set_xticks(x, AGES)
    ax.set_xlabel("Age group")
    ax.set_ylabel("Per cent")
    ax.legend(frameon=False, fontsize=7.5)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.2))
    vals = [sum(p["where"] == name for p in seen) for name, _ in WHERE]
    ax.barh(range(4), vals, color=ACCENT, height=0.6)
    for k, v in enumerate(vals):
        ax.text(v + 6, k, f"{v} ({100 * v / len(seen):.0f}%)", va="center", fontsize=8)
    ax.set_yticks(range(4), [name for name, _ in WHERE], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("People who had first seen the tip there")
    ax.set_xlim(0, 650)
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.2))
    vals = [sum(p["why"] == name for p in bel) for name, _ in WHY]
    ax.barh(range(4), vals, color="#5b84b1", height=0.6)
    for k, v in enumerate(vals):
        ax.text(v + 1.5, k, f"{v} ({100 * v / len(bel):.0f}%)", va="center", fontsize=8)
    ax.set_yticks(range(4), [name for name, _ in WHY], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel(f"Believers who gave this as their first reason (of {len(bel)})")
    ax.set_xlim(0, 110)
    save_figure(fig, HERE, "fig4.png")


def main():
    P = make()
    with open(HERE / "people.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(P[0]))
        wr.writeheader()
        wr.writerows(P)
    w = rake(P)
    save_tables(HERE, tables(P, w))
    figures(P)
    return P


if __name__ == "__main__":
    P = main()
    import json
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name, tb in t.items():
        print(f"\n== {name}: {tb['caption']}")
        print(" | ".join(tb["header"]))
        for row in tb["rows"]:
            print(" | ".join(row))
    seen = [p for p in P if p["seen"]]
    print("\ntried among believers:", sum(p["tried"] for p in P if p["believed"]), "| tried among non-believers:", sum(p["tried"] for p in seen if not p["believed"]))
    print("skipped & forwarded:", sum(p["skipped"] and p["forwarded"] for p in P))
    print("believers in family chat:", sum(p["believed"] and p["where"] == "family chat" for p in P), "| believers not via family:",
          sum(p["believed"] and p["where"] != "family chat" for p in P))
    for name, _ in WHERE:
        s = [p for p in seen if p["where"] == name]
        print(name, len(s), "believed", sum(p["believed"] for p in s), f"{100 * sum(p['believed'] for p in s) / len(s):.0f}%")
    print("women seen", sum(p["seen"] for p in P if p["sex"] == "F"), "of 790; men seen", sum(p["seen"] for p in P if p["sex"] == "M"), "of 710")
    print("women believed", sum(p["believed"] for p in P if p["sex"] == "F"), "men believed", sum(p["believed"] for p in P if p["sex"] == "M"))
