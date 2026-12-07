"""Made-up data of the tracing-game trial (s-b06). Every player, message and number here is invented for the game Proof, Please!
src/make_papers.py runs main(); it writes players.csv, answers.csv, tables.json and the figures next to this file."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ACCENT, DARK, diff_ci, mean_ci, pct, plt, save_figure, save_tables, table  # noqa: E402

# the 20 messages of the first test: id, true or false, kind
MESSAGES = [
    ("F1", False, "names an expert or hospital, no link"), ("F2", False, "names an expert or hospital, no link"),
    ("F3", False, "names an expert or hospital, no link"), ("F4", False, "names an expert or hospital, no link"),
    ("F5", False, "no source at all"), ("F6", False, "no source at all"), ("F7", False, "numbers without a source"),
    ("F8", False, "numbers without a source"), ("F9", False, "old message sent again as new"), ("F10", False, "old message sent again as new"),
] + [(f"T{i}", True, k) for i, k in enumerate(["names a source, with a link"] * 5 + ["notice of a health office"] * 3 + ["news report"] * 2, start=1)]
KINDS_FALSE = ["names an expert or hospital, no link", "no source at all", "numbers without a source", "old message sent again as new"]
# correct answers per arm and kind, fixed so that the shares of the outline hold exactly
TARGET = {("tracing", "names an expert or hospital, no link"): 740, ("puzzle", "names an expert or hospital, no link"): 490,
          ("tracing", "no source at all"): 342, ("puzzle", "no source at all"): 318, ("tracing", "numbers without a source"): 341,
          ("puzzle", "numbers without a source"): 322, ("tracing", "old message sent again as new"): 352, ("puzzle", "old message sent again as new"): 320,
          ("tracing", "true"): 2050, ("puzzle", "true"): 2075}
LATER = {("tracing", False): 1379, ("puzzle", False): 1177, ("tracing", True): 1693, ("puzzle", True): 1665}


def top_k(rng, s, k):
    out = np.zeros(len(s), bool)
    out[np.argsort(-(s + rng.normal(0, 1e-9, len(s))))[:k]] = True
    return out


def make():
    rng = np.random.default_rng(2206)
    arms = np.array(["tracing"] * 250 + ["puzzle"] * 250)
    rng.shuffle(arms)
    players = []
    for i, arm in enumerate(arms):
        players.append({"id": f"V{i + 1:03d}", "arm": arm, "age": int(np.clip(rng.normal(44, 15), 18, 84)), "sex": "F" if rng.random() < 0.58 else "M",
                        "family_chat": bool(rng.random() < 0.78), "uni": bool(rng.random() < 0.41), "ability": float(rng.normal(0, 1))})
    # who came back after four weeks: 209 of the tracing players and 203 of the puzzle players
    for arm, k in (("tracing", 209), ("puzzle", 203)):
        idx = [i for i, p in enumerate(players) if p["arm"] == arm]
        back = top_k(rng, np.array([0.3 * (players[i]["age"] - 44) / 15 + rng.normal(0, 1) for i in idx]), k)
        for i, b in zip(idx, back):
            players[i]["returned"] = bool(b)
    answers = []
    for mid, true, kind in MESSAGES:
        diff = rng.normal(0, 0.5)
        for p in players:
            answers.append({"player": p["id"], "arm": p["arm"], "message": mid, "true": true, "kind": kind, "round": 1,
                            "_s": p["ability"] + diff + rng.normal(0, 1)})
    for arm in ("tracing", "puzzle"):
        for kind in KINDS_FALSE + ["true"]:
            cell = [a for a in answers if a["arm"] == arm and (a["true"] if kind == "true" else a["kind"] == kind)]
            ok = top_k(rng, np.array([a["_s"] for a in cell]), TARGET[(arm, kind)])
            for a, o in zip(cell, ok):
                a["correct"] = bool(o)
    later = []
    back = [p for p in players if p["returned"]]
    for k in range(20):
        true = k >= 10
        for p in back:
            later.append({"player": p["id"], "arm": p["arm"], "message": f"{'T' if true else 'F'}{k % 10 + 11}", "true": true, "kind": "", "round": 2,
                          "_s": p["ability"] + rng.normal(0, 1.2)})
    for arm in ("tracing", "puzzle"):
        for true in (False, True):
            cell = [a for a in later if a["arm"] == arm and a["true"] == true]
            ok = top_k(rng, np.array([a["_s"] for a in cell]), LATER[(arm, true)])
            for a, o in zip(cell, ok):
                a["correct"] = bool(o)
    # question at four weeks: have you checked the source of a forwarded message since the game?
    for arm, k in (("tracing", 121), ("puzzle", 64)):
        idx = [p for p in back if p["arm"] == arm]
        chk = top_k(rng, np.array([p["ability"] + rng.normal(0, 1) for p in idx]), k)
        for p, c in zip(idx, chk):
            p["checked_since"] = bool(c)
    return players, answers, later


def share(answers, pid_list, f):
    by = {}
    for a in answers:
        if f(a):
            by.setdefault(a["player"], []).append(a["correct"])
    return [100 * np.mean(by[p]) for p in pid_list if p in by]


def tables(players, answers, later):
    t = {}
    rows = []
    for name, f in (("Players", lambda x: True), ("Came back after four weeks", lambda x: x["returned"])):
        for arm in ("tracing", "puzzle"):
            x = [p for p in players if p["arm"] == arm and f(p)]
            rows.append([name, arm, len(x), f"{np.median([p['age'] for p in x]):.0f}", f"{100 * np.mean([p['sex'] == 'F' for p in x]):.0f}%",
                         f"{100 * np.mean([p['family_chat'] for p in x]):.0f}%", f"{100 * np.mean([p['uni'] for p in x]):.0f}%"])
    t["players"] = table("The players.", ["", "Game", "People", "Median age", "Women", "Uses a family chat every day", "Studied at a university or college"], rows,
                         "Game: tracing game or puzzle game, decided by lot.", widths=[22, 10, 9, 10, 9, 20, 20])
    ids = {arm: [p["id"] for p in players if p["arm"] == arm] for arm in ("tracing", "puzzle")}
    rows = []
    for name, f in (("False messages marked as false", lambda a: not a["true"]), ("True messages marked as true", lambda a: a["true"])):
        tr, pu = share(answers, ids["tracing"], f), share(answers, ids["puzzle"], f)
        mt, lt, ht = mean_ci(tr)
        mp, lp, hp = mean_ci(pu)
        d, ld, hd = diff_ci(tr, pu)
        rows.append([name, f"{mt:.1f} ({lt:.1f} to {ht:.1f})", f"{mp:.1f} ({lp:.1f} to {hp:.1f})", f"{d:+.1f} ({ld:+.1f} to {hd:+.1f})"])
    t["main"] = table("Main results directly after the game: average share of messages judged correctly, per cent (95% interval).",
                      ["Messages", "Tracing game (250)", "Puzzle game (250)", "Difference"], rows,
                      "Each player judged 10 false and 10 true messages. The share is first computed for each player and then averaged.", widths=[34, 22, 22, 22])
    rows = []
    for kind in KINDS_FALSE:
        n_msg = sum(m[2] == kind for m in MESSAGES)
        tr = [a["correct"] for a in answers if a["arm"] == "tracing" and a["kind"] == kind]
        pu = [a["correct"] for a in answers if a["arm"] == "puzzle" and a["kind"] == kind]
        rows.append([kind, n_msg, pct(sum(tr), len(tr)), pct(sum(pu), len(pu))])
    t["kinds"] = table("False messages marked as false, by kind of message, per cent (95% interval).", ["Kind of false message", "Messages",
                       "Tracing game", "Puzzle game"], rows, "All judgements of all players: for example, 4 messages times 250 players gives 1,000 judgements per game.",
                       widths=[38, 10, 26, 26])
    back = {arm: [p["id"] for p in players if p["arm"] == arm and p["returned"]] for arm in ("tracing", "puzzle")}
    rows = []
    for name, f in (("False messages marked as false", lambda a: not a["true"]), ("True messages marked as true", lambda a: a["true"])):
        cells = []
        for arm in ("tracing", "puzzle"):
            first = share(answers, back[arm], f)
            second = share(later, back[arm], f)
            cells += [f"{np.mean(first):.1f}", f"{np.mean(second):.1f}"]
        d, ld, hd = diff_ci(share(later, back["tracing"], f), share(later, back["puzzle"], f))
        rows.append([name, *cells, f"{d:+.1f} ({ld:+.1f} to {hd:+.1f})"])
    t["later"] = table("The 412 players who came back after four weeks: average share judged correctly, per cent.", ["Messages", "Tracing: right after",
                       "Tracing: four weeks", "Puzzle: right after", "Puzzle: four weeks", "Difference at four weeks (95% interval)"], rows,
                       "Right after: the first test, for the same 412 players. Four weeks: 20 other messages, 10 of them false.", widths=[26, 12, 12, 12, 12, 26])
    rows = []
    for arm in ("tracing", "puzzle"):
        x = [p for p in players if p["arm"] == arm and p["returned"]]
        rows.append([arm, len(x), f"{sum(p['checked_since'] for p in x)}", pct(sum(p["checked_since"] for p in x), len(x))])
    t["checked"] = table("Answer at four weeks to: 'Since the game, have you checked where a forwarded message came from before you believed or sent it?'",
                         ["Game", "Came back", "Said yes", "Per cent (95% interval)"], rows, "What the players said; we could not check what they did.")
    rows = []
    for mid, true, kind in MESSAGES:
        tr = [a["correct"] for a in answers if a["arm"] == "tracing" and a["message"] == mid]
        pu = [a["correct"] for a in answers if a["arm"] == "puzzle" and a["message"] == mid]
        rows.append([mid, "true" if true else "false", kind, f"{100 * np.mean(tr):.0f}%", f"{100 * np.mean(pu):.0f}%"])
    t["messages"] = table("Each of the 20 messages of the first test: share of players who judged it correctly.", ["Message", "True or false", "Kind",
                          "Tracing game", "Puzzle game"], rows, "The messages are described in Appendix B.", small=True, widths=[10, 12, 46, 16, 16])
    return t


def figures(players, answers, later):
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    x = np.arange(len(KINDS_FALSE) + 1)
    labels = ["names an expert\nor hospital, no link", "no source\nat all", "numbers without\na source", "old message\nsent again", "true messages\n(marked true)"]
    for off, arm, col in ((-0.2, "tracing", ACCENT), (0.2, "puzzle", "#a9c1dc")):
        vals = [100 * np.mean([a["correct"] for a in answers if a["arm"] == arm and a["kind"] == k]) for k in KINDS_FALSE]
        vals.append(100 * np.mean([a["correct"] for a in answers if a["arm"] == arm and a["true"]]))
        ax.bar(x + off, vals, width=0.38, color=col, label=f"{arm} game")
        for xi, v in zip(x + off, vals):
            ax.text(xi, v + 1.5, f"{v:.0f}", ha="center", fontsize=7)
    ax.set_xticks(x, labels, fontsize=7.5)
    ax.set_ylabel("Judged correctly (per cent)")
    ax.set_ylim(0, 112)
    ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(4.4, 3.6))
    for mid, true, kind in MESSAGES:
        tr = 100 * np.mean([a["correct"] for a in answers if a["arm"] == "tracing" and a["message"] == mid])
        pu = 100 * np.mean([a["correct"] for a in answers if a["arm"] == "puzzle" and a["message"] == mid])
        col = "#5b84b1" if true else ("#c0504d" if kind == KINDS_FALSE[0] else DARK)
        ax.scatter(pu, tr, color=col, s=24, zorder=3)
        ax.annotate(mid, (pu, tr), xytext=(3, 3), textcoords="offset points", fontsize=6.5)
    ax.plot([0, 100], [0, 100], color="#999999", lw=0.8, ls="--")
    ax.set_xlim(10, 100)
    ax.set_ylim(10, 100)
    ax.set_xlabel("Puzzle game: judged correctly (per cent)")
    ax.set_ylabel("Tracing game: judged correctly (per cent)")
    save_figure(fig, HERE, "fig4.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    bins = np.arange(-0.5, 11, 1)
    for arm, col, alpha in (("puzzle", "#a9c1dc", 1.0), ("tracing", ACCENT, 0.7)):
        ids = [p["id"] for p in players if p["arm"] == arm]
        k = [sum(a["correct"] for a in answers if a["player"] == i and not a["true"]) for i in ids]
        ax.hist(k, bins=bins, color=col, alpha=alpha, label=f"{arm} game")
    ax.set_xlabel("False messages marked as false (of 10)")
    ax.set_ylabel("Players")
    ax.set_xticks(range(11))
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(5.0, 2.8))
    for arm, col, mk in (("tracing", ACCENT, "o-"), ("puzzle", "#c0504d", "s--")):
        ids = [p["id"] for p in players if p["arm"] == arm and p["returned"]]
        a = np.mean(share(answers, ids, lambda z: not z["true"]))
        b = np.mean(share(later, ids, lambda z: not z["true"]))
        ax.plot([0, 1], [a, b], mk, color=col, label=f"{arm} game")
    ax.set_xticks([0, 1], ["right after the game", "four weeks later"])
    ax.set_ylabel("False messages marked\nas false (per cent)")
    ax.set_ylim(50, 80)
    ax.set_xlim(-0.3, 1.3)
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig3.png")


def main():
    players, answers, later = make()
    with open(HERE / "players.csv", "w", newline="", encoding="utf-8") as f:
        keys = ["id", "arm", "age", "sex", "family_chat", "uni", "returned", "checked_since"]
        wr = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(players)
    with open(HERE / "answers.csv", "w", newline="", encoding="utf-8") as f:
        keys = ["player", "arm", "round", "message", "true", "kind", "correct"]
        wr = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(answers + later)
    save_tables(HERE, tables(players, answers, later))
    figures(players, answers, later)
    return players, answers, later


if __name__ == "__main__":
    players, answers, later = main()
    import json
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name, tb in t.items():
        print(f"\n== {name}: {tb['caption']}")
        print(" | ".join(tb["header"]))
        for row in tb["rows"]:
            print(" | ".join(row))
    for arm in ("tracing", "puzzle"):
        k = [sum(a["correct"] for a in answers if a["player"] == p["id"] and not a["true"]) for p in players if p["arm"] == arm]
        print(arm, "median false spotted", np.median(k), "spotted 8 or more:", sum(v >= 8 for v in k))
        nb = [a["correct"] for a in answers if a["arm"] == arm and not a["true"] and a["kind"] != KINDS_FALSE[0]]
        print(arm, "other false kinds together:", sum(nb), "of", len(nb), f"{100 * np.mean(nb):.1f}%")
    nr = [p for p in players if not p["returned"]]
    print("did not return:", len(nr), "median age", np.median([p["age"] for p in nr]))
    for arm in ("tracing", "puzzle"):
        ids = [p["id"] for p in players if p["arm"] == arm and not p["returned"]]
        print(arm, "did not return:", len(ids), "first test, false marked false:", f"{np.mean(share(answers, ids, lambda a: not a['true'])):.1f}",
              "true marked true:", f"{np.mean(share(answers, ids, lambda a: a['true'])):.1f}")
