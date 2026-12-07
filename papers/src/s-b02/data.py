"""Made-up data of the overview of home tips for harbor flu (s-b02). Every message, source and number here is invented for the game Proof, Please!
src/make_papers.py runs main(); it writes messages.csv, tables.json and the figures next to this file."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ACCENT, DARK, pct, plt, save_figure, save_tables, table  # noqa: E402

MONTHS = [f"{m} {y}" for y, ms in ((2020, range(3, 13)), (2021, range(1, 13))) for m in ms]
NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LABELS = [f"{NAMES[int(m.split()[0]) - 1]} {m.split()[1]}" for m in MONTHS]
# tip id, short name, claim, messages, first month index (0 = March 2020), share naming a source
TIPS = [
    ("breath", "Holding the breath", "hold the breath for 10 seconds without coughing: free of the virus", 874, 1, 0.78),
    ("garlic", "Smelling garlic", "smell a crushed clove of garlic: free of the virus", 253, 2, 0.55),
    ("nail", "Pressing a fingernail", "colour comes back within two seconds: free of the virus", 187, 3, 0.62),
    ("mirror", "Fog on a mirror", "breath fog on a cold mirror vanishes within three seconds: free of the virus", 150, 6, 0.48),
    ("stairs", "Climbing stairs", "climb two floors without stopping: free of the virus", 132, 4, 0.41),
    ("sugar", "Sugar on the tongue", "sugar tastes sweet at once: free of the virus", 118, 7, 0.36),
    ("hum", "Humming", "hum one note for 20 seconds without a break: free of the virus", 104, 8, 0.52),
    ("pulse", "Pulse after standing up", "pulse rises by fewer than ten beats: free of the virus", 96, 5, 0.67),
    ("lemon", "Tasting lemon juice", "lemon juice tastes sour at once: free of the virus", 88, 9, 0.30),
    ("ears", "Cold ears", "ears feel cold in the evening: a sign of the virus", 77, 10, 0.26),
    ("eyes", "Pink eyes", "whites of the eyes look pink in the morning: a sign of the virus", 69, 12, 0.39),
    ("spoon", "Spoon on the forehead", "a cold spoon on the forehead warms within 30 seconds: a sign of the virus", 58, 14, 0.33),
    ("balloon", "Blowing up a balloon", "blow up a balloon in three breaths: free of the virus", 52, 11, 0.44),
    ("whistle", "Whistling", "whistle a tune for 15 seconds: free of the virus", 42, 16, 0.29),
]
WAVE = np.array([3, 5, 4, 3, 2, 2, 3, 6, 10, 12, 11, 9, 6, 4, 3, 2, 2, 3, 5, 7, 6, 4], float)
KINDS = ["hospital or its doctors", "single named doctor or nurse", "university or school", "health office", "other named source"]
SOURCES = [  # name in this paper, kind, notice already posted before our letter
    ("Lantern Hill Hospital", "hospital or its doctors", "December 2020"),
    ("The city's health office", "health office", "February 2021"),
    ("Neon School of Science", "university or school", ""),
    ("Arcade Harbor University", "university or school", ""),
    ("Doctor A, a children's doctor in Flood Street", "single named doctor or nurse", ""),
    ("Doctor B, a lung doctor in Old Mill", "single named doctor or nurse", ""),
    ("Old Mill Polytechnic, nursing course", "university or school", ""),
    ("Nurse C, a ward nurse in Tin Roof", "single named doctor or nurse", ""),
    ("The nurses' union of the city", "other named source", ""),
]


def make():
    rng = np.random.default_rng(2022)
    msgs = []
    for tid, name, _, n, start, p_src in TIPS:
        w = WAVE.copy()
        w[:start] = 0
        w = w / w.sum()
        months = np.repeat(np.arange(22), rng.multinomial(n, w))
        for m in months:
            named = rng.random() < p_src
            if named:
                if tid == "breath":
                    kp = [0.55, 0.18, 0.17, 0.05, 0.05]
                else:
                    kp = [0.32, 0.30, 0.18, 0.08, 0.12]
                kind = KINDS[rng.choice(5, p=kp)]
            else:
                kind = ""
            link = named and rng.random() < 0.06
            msgs.append({"tip": tid, "month": MONTHS[m], "m": int(m), "named": named, "kind": kind, "link": link,
                         "forward_all": rng.random() < (0.61 if tid == "breath" else 0.44), "urgent": rng.random() < 0.37,
                         "versions": 0})
    order = rng.permutation(len(msgs))
    msgs = [msgs[i] for i in order]
    for i, msg in enumerate(msgs):
        msg["id"] = f"M{i + 1:04d}"
    # which of the nine sources each named message points to (the most named ones), others get "other"
    src_w = {"hospital or its doctors": [("Lantern Hill Hospital", 0.62)], "health office": [("The city's health office", 0.81)],
             "university or school": [("Neon School of Science", 0.38), ("Arcade Harbor University", 0.27), ("Old Mill Polytechnic, nursing course", 0.21)],
             "single named doctor or nurse": [("Doctor A, a children's doctor in Flood Street", 0.21), ("Doctor B, a lung doctor in Old Mill", 0.19),
                                              ("Nurse C, a ward nurse in Tin Roof", 0.12)],
             "other named source": [("The nurses' union of the city", 0.33)]}
    for msg in msgs:
        msg["source"] = ""
        if msg["named"]:
            r = rng.random()
            acc = 0
            for s, p in src_w[msg["kind"]]:
                acc += p
                if r < acc:
                    msg["source"] = s
                    break
            if not msg["source"]:
                msg["source"] = f"other source {rng.integers(1, 73)}"
    return msgs


def tables(M):
    t = {}
    n = len(M)
    rows = []
    for tid, name, claim, k, start, _ in TIPS:
        x = [m for m in M if m["tip"] == tid]
        first = min(m["m"] for m in x)
        rows.append([name, claim, len(x), f"{100 * len(x) / n:.0f}%", LABELS[first], f"{100 * np.mean([m['named'] for m in x]):.0f}%",
                     "1" if tid == "breath" else "none"])
    t["tips"] = table("The 14 home tips in the 2,300 forwarded messages.", ["Tip", "What the message claims", "Messages", "Share", "First seen",
                      "Names a source", "Studies found"], rows, "Each message was sorted under the one tip it describes. 'First seen': month in which the "
                      "question line first received the tip. Studies found: studies that compared the tip with a lab test.", small=True,
                      widths=[17, 38, 9, 7, 10, 10, 9])
    named = [m for m in M if m["named"]]
    rows = []
    for kind in KINDS:
        b = [m for m in named if m["kind"] == kind and m["tip"] == "breath"]
        o = [m for m in named if m["kind"] == kind and m["tip"] != "breath"]
        rows.append([kind, len(b), len(o), len(b) + len(o)])
    rows.append(["any named source", sum(m["tip"] == "breath" for m in named), sum(m["tip"] != "breath" for m in named), len(named)])
    rows.append(["no source named", sum(m["tip"] == "breath" and not m["named"] for m in M), sum(m["tip"] != "breath" and not m["named"] for m in M),
                 n - len(named)])
    t["kinds"] = table("Kinds of source named in the messages.", ["Kind of source", "Breath tip", "Other 13 tips", "All messages"], rows,
                       "Each message counted once, under the first source it names.")
    feats = [("Names a source", lambda m: m["named"]), ("Gives a link to the named source", lambda m: m["link"]),
             ("Asks the reader to send it to everyone", lambda m: m["forward_all"]), ("Uses words of urgency, such as 'now' or 'before it is too late'", lambda m: m["urgent"])]
    rows = []
    for name, f in feats:
        b = [m for m in M if m["tip"] == "breath"]
        o = [m for m in M if m["tip"] != "breath"]
        rows.append([name, pct(sum(f(m) for m in b), len(b)), pct(sum(f(m) for m in o), len(o)), pct(sum(f(m) for m in M), n)])
    t["features"] = table("Features of the messages, per cent (95% interval).", ["Feature", f"Breath tip ({sum(m['tip'] == 'breath' for m in M)})",
                          f"Other 13 tips ({sum(m['tip'] != 'breath' for m in M)})", f"All ({n})"], rows, "", widths=[37, 21, 21, 21])
    rows = []
    for name, kind, notice in sorted(SOURCES, key=lambda s: -sum(m["source"] == s[0] for m in M)):
        rows.append([name, kind, sum(m["source"] == name for m in M), "yes", "no", notice if notice else "no"])
    others = {}
    for m in M:
        if m["source"].startswith("other source"):
            others[m["source"]] = others.get(m["source"], 0) + 1
    rows.append([f"{len(others)} other sources", "all kinds", sum(others.values()), "not asked", "", ""])
    t["sources"] = table("The nine sources named most often, and their answers.", ["Source", "Kind", "Messages naming it", "Answered our letter",
                         "Said the message was theirs", "Notice already posted"], rows,
                         f"Letters sent on 10 January 2022; the last answer arrived on 22 February 2022. Persons named in messages are not named here. "
                         f"None of the other sources was named in more than {max(others.values())} messages.",
                         small=True, widths=[30, 22, 11, 12, 12, 13])
    t["search"] = table("The search of the health journals of the Harbor Lands.", ["Step", "Articles"], [
        ["Articles in the 11 health journals of the Harbor Lands, 2018 to 2021", "4,812"],
        ["Found by the search words for at least one tip", "236"], ["Left after reading the title", "87"],
        ["Left after reading the abstract, and read in full", "41"], ["Studies that compared a tip with a lab test", "1"],
        ["Articles that only mention a tip without checking it", "9"]],
        "The search words for each tip are listed in Appendix B. The one study is the breath-holding study of Lantern Hill Hospital.", widths=[75, 25])
    t["heads"] = table("Answers of the heads of medicine of six hospitals.", ["Hospital", "Answered", "Knew of a study of the breath tip",
                       "Knew of a study of any other tip"], [
        ["Hospital 1 (our own)", "yes", "yes, our own", "no"], ["Hospital 2", "yes", "yes, the same study", "no"], ["Hospital 3", "yes", "yes, the same study", "no"],
        ["Hospital 4", "yes", "yes, the same study", "no"], ["Hospital 5", "yes", "no", "no"], ["Hospital 6", "yes", "yes, the same study", "no"]],
        "Asked in December 2021 and January 2022. Hospitals 2 to 6 are not named, as agreed with their heads.")
    return t


def figures(M):
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    x = np.arange(22)
    b = np.array([sum(m["tip"] == "breath" and m["m"] == k for m in M) for k in x])
    g = np.array([sum(m["tip"] == "garlic" and m["m"] == k for m in M) for k in x])
    o = np.array([sum(m["tip"] not in ("breath", "garlic") and m["m"] == k for m in M) for k in x])
    ax.bar(x, b, color=ACCENT, label="Holding the breath")
    ax.bar(x, g, bottom=b, color="#5b84b1", label="Smelling garlic")
    ax.bar(x, o, bottom=b + g, color="#c8d6e8", label="Other 12 tips")
    ax.set_xticks(x[::3], [LABELS[k] for k in x[::3]], fontsize=7.5)
    ax.set_ylabel("Messages")
    ax.legend(frameon=False, fontsize=7.5)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    counts = [sum(m["tip"] == tid for m in M) for tid, *_ in TIPS]
    ax.barh(range(14), counts, color=[ACCENT if tid == "breath" else "#5b84b1" for tid, *_ in TIPS], height=0.65)
    for k, v in enumerate(counts):
        ax.text(v + 8, k, f"{v} ({100 * v / len(M):.0f}%)", va="center", fontsize=7.5)
    ax.set_yticks(range(14), [name for _, name, *_ in TIPS], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 1020)
    ax.set_xlabel("Forwarded messages")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.4))
    names = [s[0].split(",")[0] for s in SOURCES]
    vals = [sum(m["source"] == s[0] for m in M) for s in SOURCES]
    ax.barh(range(9), vals, color=[("#c0504d" if s[2] else DARK) for s in SOURCES], height=0.6)
    ax.set_yticks(range(9), names, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Messages naming the source (red: notice already posted)")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    for tid, name, _, _, _, _ in TIPS:
        x = [m for m in M if m["tip"] == tid]
        a = 100 * np.mean([m["named"] for m in x])
        b = 100 * np.mean([m["forward_all"] for m in x])
        ax.scatter(a, b, s=len(x) / 3, color=ACCENT if tid == "breath" else "#5b84b1", alpha=0.8, lw=0)
        ax.annotate(name, (a, b), fontsize=6.5, xytext=(4, 3), textcoords="offset points")
    ax.set_xlabel("Messages that name a source (per cent)")
    ax.set_ylabel("Messages that ask to be\nsent to everyone (per cent)")
    ax.set_xlim(10, 100)
    save_figure(fig, HERE, "fig4.png")


def main():
    M = make()
    with open(HERE / "messages.csv", "w", newline="", encoding="utf-8") as f:
        keys = ["id", "tip", "month", "named", "kind", "source", "link", "forward_all", "urgent"]
        wr = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(M)
    save_tables(HERE, tables(M))
    figures(M)
    return M


if __name__ == "__main__":
    M = main()
    import json
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name, tb in t.items():
        print(f"\n== {name}: {tb['caption']}")
        print(" | ".join(tb["header"]))
        for row in tb["rows"]:
            print(" | ".join(row))
    for y in ("2020", "2021"):
        print(y, sum(m["month"].endswith(y) for m in M))
    peak = max(range(22), key=lambda k: sum(m["m"] == k for m in M))
    print("peak month", LABELS[peak], sum(m["m"] == peak for m in M))
    print("named any of nine:", sum(m["source"] != "" and not m["source"].startswith("other") for m in M))
    b = [m for m in M if m["tip"] == "breath"]
    print("breath named Lantern Hill:", sum(m["source"] == "Lantern Hill Hospital" for m in b), "of", len(b))
    print("named without link:", sum(m["named"] and not m["link"] for m in M), "of named", sum(m["named"] for m in M))
