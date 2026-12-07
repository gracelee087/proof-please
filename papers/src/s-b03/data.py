"""Made-up data of the electronic-nose test (s-b03). Every person, sample and number here is invented for the game Proof, Please!
src/make_papers.py runs main(); it writes samples.csv, tables.json and the figures next to this file."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ACCENT, DARK, pct, plt, save_figure, save_tables, table  # noqa: E402

SEED = 119  # found once by trying seeds until the made-up test set gave the results of the outline
SMOKE_SEED = 1
N_SENS = 16
VIRUS = np.array([0, 0, .9, 0, .7, 0, 0, .8, 0, 0, .6, 0, 0, .5, 0, 0])  # sensors that react to the made-up virus signal
SMOKE = np.array([0, .4, 0, 0, .9, .6, 0, .7, 0, 0, .3, 0, .5, 0, 0, 0])
EXTRA = {}
DRIFT = np.array([.5, -.4, .6, .3, -.5, .4, -.3, .5, .2, -.4, .5, .3, -.2, .4, -.3, .2])


def people(rng, n, pos, start_id, period):
    out = []
    for i in range(n):
        p = i < pos
        sym = rng.random() < (0.76 if p else 0.34)
        out.append({"id": f"{period[0].upper()}{start_id + i:04d}", "set": period, "virus": p, "age": int(np.clip(rng.normal(41, 15), 18, 88)),
                    "sex": "F" if rng.random() < 0.52 else "M", "symptoms": sym,
                    "days": int(rng.integers(1, 7)) if (p and sym) else (int(rng.integers(1, 5)) if sym else 0)})
    return out


def sensors(rng, P, extra=None):
    X = []
    for p in P:
        base = rng.normal(0, 1, N_SENS) * 0.55 + rng.normal(0, 0.35)  # person and sample variation
        strength = (1.25 if p["symptoms"] else 0.75) if p["virus"] else 0.0
        x = base + strength * VIRUS * rng.normal(1, 0.25)
        if extra is not None:
            x = x + extra * rng.normal(1, 0.3)
        X.append(x)
    return np.array(X)


def fit(X, y, steps=1500, lam=0.01):
    """Logistic regression; samples with a positive lab test count twice, so that both groups weigh the same."""
    mu, sd = X.mean(0), X.std(0)
    Z = (X - mu) / sd
    sw = np.where(y == 1, 2.0, 1.0)
    sw = sw / sw.mean()
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(Z @ w + b)))
        r = sw * (p - y)
        w -= 0.1 * (Z.T @ r / len(y) + lam * w)
        b -= 0.1 * r.mean()
    return lambda Xn: 1 / (1 + np.exp(-(((Xn - mu) / sd) @ w + b))), w


def make(seed=SEED, smoke_seed=SMOKE_SEED):
    rng = np.random.default_rng(seed)
    train = people(rng, 1200, 400, 1, "training")
    test = people(rng, 400, 100, 1, "test")
    order = rng.permutation(400)
    for k, i in enumerate(order):
        test[i]["week"] = 1 + k * 6 // 400
    Xtr = sensors(rng, train)
    ytr = np.array([p["virus"] for p in train], float)
    model, w = fit(Xtr, ytr)
    Xa = sensors(rng, test)
    # machine B: the same people blew a second bag, measured on a machine that was not set anew
    Xb = Xa + rng.normal(0, 0.12, Xa.shape) + np.array([DRIFT * max(0, p["week"] - 3) * 0.55 for p in test])
    sa, sb = model(Xa), model(Xb)
    for p, a, b in zip(test, sa, sb):
        p["score_a"], p["score_b"] = float(a), float(b)
        p["result_a"], p["result_b"] = bool(a >= 0.5), bool(b >= 0.5)
    rs = np.random.default_rng(smoke_seed)
    smokers = people(rs, 30, 0, 401, "smokers")
    Xs = sensors(rs, smokers, extra=SMOKE * 1.4)
    EXTRA["smoke_push"] = np.round((((Xs - Xtr.mean(0)) / Xtr.std(0)) * w).mean(0), 2)  # mean push of each sensor on the smokers' scores
    for p, s in zip(smokers, model(Xs)):
        p["score_a"], p["result_a"], p["week"] = float(s), bool(s >= 0.5), 0
    for p, s in zip(train, model(Xtr)):
        p["score_a"], p["result_a"], p["week"] = float(s), bool(s >= 0.5), 0
    return train, test, smokers, w


def counts(test, key="result_a"):
    tp = sum(p[key] for p in test if p["virus"])
    fp = sum(p[key] for p in test if not p["virus"])
    return tp, fp


def tables(train, test, smokers, w):
    t = {}
    def desc(P):
        pos, neg = [p for p in P if p["virus"]], [p for p in P if not p["virus"]]
        return [len(pos), len(neg), f"{np.median([p['age'] for p in P]):.0f}", f"{100 * np.mean([p['sex'] == 'F' for p in P]):.0f}%",
                f"{sum(p['symptoms'] for p in pos)} of {len(pos)}", f"{sum(p['symptoms'] for p in neg)} of {len(neg)}"]
    t["samples"] = table("The samples of the training set and the test set.", ["Set", "Positive lab test", "Negative lab test", "Median age",
                         "Women", "Symptoms (positive)", "Symptoms (negative)"], [
        ["Training set, Oct 2021 to Jan 2022", *desc(train)], ["Test set, Feb to Mar 2022", *desc(test)],
        ["Extra samples from smokers, Mar 2022", *desc(smokers)]],
        "Symptoms: any of cough, sore throat, fever or tiredness on the day of the sample. Every sample came from a different person.",
        widths=[27, 11, 11, 10, 9, 16, 16])
    tp, fp = counts(test)
    pos, neg = 100, 300
    t["main"] = table("Results of the machine in the test set.", ["", "Positive lab test", "Negative lab test"], [
        ["Machine: virus signal", tp, fp], ["Machine: no virus signal", pos - tp, neg - fp], ["All", pos, neg],
        ["Share found (95% interval)", pct(tp, pos), ""], ["Share of false alarms (95% interval)", "", pct(fp, neg)]],
        "The lab test is the reference. The cut-off of the machine was fixed before the test set was measured.", widths=[40, 30, 30])
    rows = []
    for name, f in (("With symptoms", lambda p: p["symptoms"]), ("Without symptoms", lambda p: not p["symptoms"]),
                    ("Aged under 40", lambda p: p["age"] < 40), ("Aged 40 to 59", lambda p: 40 <= p["age"] < 60), ("Aged 60 and over", lambda p: p["age"] >= 60),
                    ("Women", lambda p: p["sex"] == "F"), ("Men", lambda p: p["sex"] == "M")):
        a = [p for p in test if p["virus"] and f(p)]
        b = [p for p in test if not p["virus"] and f(p)]
        rows.append([name, f"{sum(p['result_a'] for p in a)} of {len(a)}", pct(sum(p['result_a'] for p in a), len(a)),
                     f"{sum(p['result_a'] for p in b)} of {len(b)}", pct(sum(p['result_a'] for p in b), len(b))])
    t["groups"] = table("Results in groups of the test set.", ["Group", "Found (positive lab test)", "Per cent (95% interval)", "False alarms (negative lab test)",
                        "Per cent (95% interval)"], rows, "The groups are small; the table shows patterns, not firm differences.", widths=[20, 18, 22, 18, 22])
    rows = []
    for name, f in (("No symptoms", lambda p: not p["symptoms"]), ("1 or 2 days", lambda p: p["symptoms"] and p["days"] <= 2),
                    ("3 or 4 days", lambda p: p["symptoms"] and 3 <= p["days"] <= 4), ("5 or 6 days", lambda p: p["symptoms"] and p["days"] >= 5)):
        a = [p for p in test if p["virus"] and f(p)]
        rows.append([name, len(a), sum(p["result_a"] for p in a), f"{np.median([p['score_a'] for p in a]):.2f}"])
    t["days"] = table("Samples from people with the virus, by days since the first symptoms.", ["Days since the first symptoms", "Samples", "Found",
                      "Median score"], rows, "100 samples from people with a positive lab test in the test set.")
    sp = sum(p["result_a"] for p in smokers)
    t["smokers"] = table("False alarms in people who had smoked within the last hour.", ["Samples", "People", "False alarms", "Per cent (95% interval)"], [
        ["Test set, negative lab test, rules kept", 300, fp, pct(fp, 300)], ["Extra samples, negative lab test, smoked within the last hour", 30, sp, pct(sp, 30)]],
        "All 30 extra samples came from people with a negative lab test.", widths=[46, 12, 14, 28])
    rows = []
    for wk in range(1, 7):
        x = [p for p in test if p["week"] == wk]
        pa, na = [p for p in x if p["virus"]], [p for p in x if not p["virus"]]
        ra = sum(p["result_a"] != p["virus"] for p in x)
        rb = sum(p["result_b"] != p["virus"] for p in x)
        rows.append([str(wk), len(x), f"{sum(p['result_a'] for p in pa)} of {len(pa)}", f"{sum(p['result_a'] for p in na)} of {len(na)}", ra,
                     f"{sum(p['result_b'] for p in pa)} of {len(pa)}", f"{sum(p['result_b'] for p in na)} of {len(na)}", rb])
    t["drift"] = table("Machine A (set anew every week) and machine B (not set anew) on the same people, week by week.", ["Week", "Samples",
                       "A: found", "A: false alarms", "A: all mistakes", "B: found", "B: false alarms", "B: all mistakes"], rows,
                       "Each person blew two bags; one was measured on machine A and one on machine B. Both machines were set at the start of week 1.",
                       widths=[8, 10, 13, 14, 11, 13, 14, 11])
    rows = []
    for cut in (0.3, 0.4, 0.5, 0.6, 0.7):
        a = sum(p["score_a"] >= cut for p in test if p["virus"])
        b = sum(p["score_a"] >= cut for p in test if not p["virus"])
        rows.append([f"{cut:.1f}" + (" (fixed in advance)" if cut == 0.5 else ""), f"{a} of 100", f"{b} of 300", f"{100 * b / 300:.0f}%"])
    t["cuts"] = table("Other cut-offs of the machine's score in the test set.", ["Cut-off", "Found", "False alarms", "Share of false alarms"], rows,
                      "The machine gives a score between 0 and 1. A score at or above the cut-off is reported as a virus signal.")
    return t


def figures(train, test, smokers, w):
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    bins = np.linspace(0, 1, 21)
    ax.hist([p["score_a"] for p in test if not p["virus"]], bins=bins, color="#a9c1dc", label="Negative lab test (300)")
    ax.hist([p["score_a"] for p in test if p["virus"]], bins=bins, color=ACCENT, alpha=0.85, label="Positive lab test (100)")
    ax.axvline(0.5, color="#c0504d", ls="--", lw=1)
    ax.text(0.51, ax.get_ylim()[1] * 0.9, "cut-off", color="#c0504d", fontsize=8)
    ax.set_xlabel("Score of the machine")
    ax.set_ylabel("Samples")
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    cuts = np.linspace(0, 1, 201)
    found = [100 * np.mean([p["score_a"] >= c for p in test if p["virus"]]) for c in cuts]
    fa = [100 * np.mean([p["score_a"] >= c for p in test if not p["virus"]]) for c in cuts]
    ax.plot(fa, found, color=ACCENT)
    tp, fp = counts(test)
    ax.scatter([100 * fp / 300], [tp], color="#c0504d", zorder=3)
    ax.annotate("fixed cut-off", (100 * fp / 300, tp), xytext=(10, -14), textcoords="offset points", fontsize=8)
    ax.set_xlabel("False alarms (per cent)")
    ax.set_ylabel("Found (per cent)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 101)
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    wk = range(1, 7)
    ax.plot(wk, [sum(p["result_a"] != p["virus"] for p in test if p["week"] == k) for k in wk], "o-", color=ACCENT, label="Machine A, set anew every week")
    ax.plot(wk, [sum(p["result_b"] != p["virus"] for p in test if p["week"] == k) for k in wk], "s--", color="#c0504d", label="Machine B, not set anew")
    ax.set_xlabel("Week of the test")
    ax.set_ylabel("Mistakes")
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=8)
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    x = np.arange(1, 17)
    ax.bar(x, w, color=[ACCENT if v > 0 else "#a9c1dc" for v in w])
    ax.axhline(0, color=DARK, lw=0.8)
    ax.set_xticks(x)
    ax.set_xlabel("Sensor")
    ax.set_ylabel("Weight in the program")
    save_figure(fig, HERE, "fig4.png")


def main():
    train, test, smokers, w = make()
    with open(HERE / "samples.csv", "w", newline="", encoding="utf-8") as f:
        keys = ["id", "set", "virus", "age", "sex", "symptoms", "days", "week", "score_a", "result_a", "score_b", "result_b"]
        wr = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        for p in train + test + smokers:
            wr.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()})
    save_tables(HERE, tables(train, test, smokers, w))
    figures(train, test, smokers, w)
    return train, test, smokers, w


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        for s in range(200):
            tr, te, sm, _ = make(s, 0)
            if counts(te) == (88, 27):
                print("seed", s)
        for s in range(60):
            _, _, sm, _ = make(SEED, s)
            if sum(p["result_a"] for p in sm) == 12:
                print("smoke seed", s)
        sys.exit()
    train, test, smokers, w = main()
    import json
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name, tb in t.items():
        print(f"\n== {name}: {tb['caption']}")
        print(" | ".join(tb["header"]))
        for row in tb["rows"]:
            print(" | ".join(str(c) for c in row))
    tp, fp = counts([p for p in train])
    print("\ntraining set, own fit: found", tp, "of 400; false alarms", fp, "of 800")
    print("weights:", np.round(w, 2))
    print("push of each sensor on the smokers' scores:", EXTRA["smoke_push"], "largest:", np.argsort(-EXTRA["smoke_push"])[:3] + 1)
