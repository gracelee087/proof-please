"""Made-up data of the bookkeeper experiment (s-r08). Every person, shop and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes accounts.csv, tables.json and the figures next to this file.
The seed was chosen once by a search (see find_seed) so that the made-up data match the design numbers of the study.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

SEED = 24
N_BK, N_ACC = 32, 6
SHOP_KINDS = ["bakery", "bike shop", "book shop", "cafe", "florist", "hardware shop", "hair salon", "pet shop", "tailor", "toy shop", "kiosk", "shoe shop"]
MISTAKES = {"with": {"Entry in the wrong account": 61, "Wrong amount": 28, "Missing entry": 39, "Entry made twice": 22, "Entry in the wrong month": 34},
            "without": {"Entry in the wrong account": 52, "Wrong amount": 47, "Missing entry": 44, "Entry made twice": 12, "Entry in the wrong month": 45}}
SHARES = {"without": {"Typing entries": 41, "Reading receipts and bank papers": 27, "Matching the bank account": 18, "Final checks": 10, "Other": 4},
          "with": {"Typing entries": 15, "Reading and correcting the tool's entries": 24, "Writing requests to the tool and waiting": 9,
                   "Reading receipts and bank papers": 24, "Matching the bank account": 15, "Final checks": 9, "Other": 4}}


def generate(seed):
    rng = np.random.default_rng(seed)
    years = np.clip(np.round(rng.gamma(9, 1.6, N_BK)), 8, 34).astype(int)
    selective = set(rng.choice(N_BK, 5, replace=False).tolist())
    bk_eff = rng.normal(0, 0.14, N_BK)
    while True:      # the coins: 97 accounts with the tool, and every bookkeeper with at least one account of each kind
        coins = rng.random((N_BK, N_ACC)) < 0.5
        if coins.sum() == 97 and all(0 < c.sum() < N_ACC for c in coins):
            break
    rows = []
    for b in range(N_BK):
        for a in range(N_ACC):
            docs = int(rng.integers(90, 420))
            tool = bool(coins[b, a])
            effect = (-0.26 if b in selective else 0.07) + 0.012 * (2.5 - a) if tool else 0.0
            logt = 1.15 + 0.75 * np.log(docs) + bk_eff[b] + effect + rng.normal(0, 0.16)
            rows.append({"bk": b, "order": a + 1, "docs": docs, "tool": tool, "logt": logt, "shop": SHOP_KINDS[int(rng.integers(12))]})
    # set the spread and the tool estimate to the values of the study: scale the residuals, then shift the accounts with the tool
    beta, se, e = fit(rows)
    for r, ei in zip(rows, e):
        r["logt"] += ei * (0.0399 / se - 1)
    beta, se, e = fit(rows)
    for r in rows:
        if r["tool"]:
            r["logt"] += 0.0195 - beta[0]
    return rows, years, selective


def fit(rows):
    """log minutes on tool, log documents and one constant per bookkeeper; standard error clustered by bookkeeper."""
    y = np.array([r["logt"] for r in rows])
    X = np.column_stack([[r["tool"] for r in rows], [np.log(r["docs"]) for r in rows]] +
                        [[r["bk"] == b for r in rows] for b in range(N_BK)]).astype(float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    XtX = np.linalg.pinv(X.T @ X)
    meat = np.zeros((X.shape[1], X.shape[1]))
    for b in range(N_BK):
        idx = [i for i, r in enumerate(rows) if r["bk"] == b]
        s = X[idx].T @ e[idx]
        meat += np.outer(s, s)
    V = XtX @ meat @ XtX * N_BK / (N_BK - 1)
    return beta, sqrt(V[0, 0]), e


def per_person(rows, beta):
    """For each bookkeeper: mean of (log minutes minus the part explained by documents) with the tool minus without."""
    out = {}
    for b in range(N_BK):
        mine = [r for r in rows if r["bk"] == b]
        adj = lambda r: r["logt"] - beta[1] * np.log(r["docs"])  # noqa: E731
        w = [adj(r) for r in mine if r["tool"]]
        wo = [adj(r) for r in mine if not r["tool"]]
        out[b] = float(np.exp(np.mean(w) - np.mean(wo))) if w and wo else None
    return out


def summary(rows):
    beta, se, e = fit(rows)
    pp = per_person(rows, beta)
    minutes = lambda tool: float(np.mean([np.exp(r["logt"]) for r in rows if r["tool"] == tool]))  # noqa: E731
    return {"b": beta[0], "se": se, "ratio": np.exp(beta[0]), "lo": np.exp(beta[0] - 1.96 * se), "hi": np.exp(beta[0] + 1.96 * se),
            "with": minutes(True), "without": minutes(False), "n_with": sum(r["tool"] for r in rows), "pp": pp, "beta": beta}


def ok(S):
    return (S["n_with"] == 97 and None not in S["pp"].values() and round(S["with"] / S["without"] * 227) == 232
            and round(100 * (S["ratio"] - 1)) == 2 and round(100 * (1 - S["lo"])) == 6 and round(100 * (S["hi"] - 1)) == 10
            and sum(v < 0.85 for v in S["pp"].values()) == 5)


def find_seed(start=1, stop=20000):
    for seed in range(start, stop):
        rows, _, _ = generate(seed)
        if ok(summary(rows)):
            return seed
    return None


def make():
    rows, years, selective = generate(SEED)
    S = summary(rows)
    scale = 227 / S["without"]          # put the minutes on the scale of the study; this does not change any ratio
    for r in rows:
        r["minutes"] = float(np.exp(r["logt"]) * scale)
    rng = np.random.default_rng(SEED + 1)
    for tool, key in ((True, "with"), (False, "without")):
        mine = [r for r in rows if r["tool"] == tool]
        for r in mine:
            r["mistakes"] = {k: 0 for k in MISTAKES[key]}
        for kind, n in MISTAKES[key].items():
            weights = np.array([r["docs"] for r in mine], dtype=float)
            for r, k in zip(mine, rng.multinomial(n, weights / weights.sum())):
                r["mistakes"][kind] = int(k)
    S = summary(rows)
    S["with_min"], S["without_min"] = (float(np.mean([r["minutes"] for r in rows if r["tool"] == t])) for t in (True, False))
    return rows, years, selective, S


def hm(m):
    return f"{int(m // 60)} h {int(round(m % 60)):02d} min"


def tables(rows, years, selective, S):
    T = {}
    w = [r for r in rows if r["tool"]]
    wo = [r for r in rows if not r["tool"]]
    T["people"] = table("The 32 bookkeepers and their 192 accounts.", ["", "Value"],
                        [["Bookkeepers", "32"], ["Years in the job: median (range)", f"{int(np.median(years))} ({years.min()} to {years.max()})"],
                         ["Accounts closed", "192 (6 per bookkeeper)"], ["Accounts with the AI tool (by coin)", str(len(w))],
                         ["Accounts without the tool", str(len(wo))],
                         ["Documents per account: median (range)", f"{int(np.median([r['docs'] for r in rows]))} ({min(r['docs'] for r in rows)} to {max(r['docs'] for r in rows)})"],
                         ["Bookkeepers with 1 to 5 accounts with the tool", f"{sum(1 for b in range(N_BK) if 0 < sum(r['tool'] for r in rows if r['bk'] == b) < 6)} of 32"]],
                        "Documents: receipts, invoices and bank lines in the month's papers of the shop.")
    mw = sum(sum(r["mistakes"].values()) for r in w)
    mwo = sum(sum(r["mistakes"].values()) for r in wo)
    T["main"] = table("Time and mistakes per account.", ["", "With the tool", "Without the tool", "Comparison (95% interval)"],
                      [["Accounts", str(len(w)), str(len(wo)), ""],
                       ["Mean time per account", hm(S["with_min"]), hm(S["without_min"]), ""],
                       ["Mean time in minutes", f"{S['with_min']:.0f}", f"{S['without_min']:.0f}", ""],
                       ["Time with the tool in per cent of time without, same bookkeeper and size of account", "", "",
                        f"{100 * (S['ratio'] - 1):+.0f}% ({100 * (S['lo'] - 1):+.0f}% to {100 * (S['hi'] - 1):+.0f}%)"],
                       ["Mistakes found by the auditor, in all", str(mw), str(mwo), ""],
                       ["Mistakes per account", f"{mw / len(w):.1f}", f"{mwo / len(wo):.1f}", f"{mw / len(w) - mwo / len(wo):+.1f}"]],
                      "Comparison of time: a model of log minutes with the tool, the number of documents and one constant for each bookkeeper; "
                      "interval clustered by bookkeeper. A positive value means slower with the tool.")
    T["mistakes"] = table("Kinds of mistakes found by the auditor.", ["Kind of mistake", "With the tool (97 accounts)", "Without the tool (95 accounts)"],
                          [[k, str(MISTAKES["with"][k]), str(MISTAKES["without"][k])] for k in MISTAKES["with"]] +
                          [["All", str(mw), str(mwo)]], "The auditor did not know which accounts were closed with the tool.")
    keys = ["Typing entries", "Reading and correcting the tool's entries", "Writing requests to the tool and waiting", "Reading receipts and bank papers",
            "Matching the bank account", "Final checks", "Other"]
    T["shares"] = table("How the bookkeepers spent their time, from the screen recordings (per cent of the time per account).",
                        ["Activity", "With the tool", "Without the tool"],
                        [[k, f"{SHARES['with'].get(k, 0)}%", f"{SHARES['without'][k]}%" if k in SHARES["without"] else "-"] for k in keys] +
                        [["All", "100%", "100%"]], "Two research assistants coded every recording in steps of 30 seconds.")
    rws = []
    for b in range(N_BK):
        mine = [r for r in rows if r["bk"] == b]
        rws.append([f"K{b + 1:02d}", str(years[b]), str(sum(r["tool"] for r in mine)), f"{np.mean([r['minutes'] for r in mine if r['tool']]):.0f}",
                    f"{np.mean([r['minutes'] for r in mine if not r['tool']]):.0f}", f"{100 * (S['pp'][b] - 1):+.0f}%"])
    T["persons"] = table("Each bookkeeper: accounts with the tool, mean minutes, and time with the tool compared with time without.",
                         ["Bookkeeper", "Years in job", "Accounts with tool (of 6)", "Mean minutes with tool", "Mean minutes without", "With vs without, same size of account"],
                         rws, "Last column: from the same model as Table 2, for each bookkeeper alone. With so few accounts per person, single values carry much chance.",
                         small=True)
    # the tool effect in two groups at once: one model with tool, tool x group, log documents and bookkeeper constants
    def split(flag):
        y = np.array([r["logt"] for r in rows])
        X = np.column_stack([[r["tool"] and not flag(r) for r in rows], [r["tool"] and flag(r) for r in rows], [flag(r) for r in rows],
                             [np.log(r["docs"]) for r in rows]] + [[r["bk"] == b for r in rows] for b in range(N_BK)]).astype(float)
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        e = y - X @ beta
        XtX = np.linalg.pinv(X.T @ X)
        meat = np.zeros((X.shape[1], X.shape[1]))
        for b in range(N_BK):
            idx = [i for i, r in enumerate(rows) if r["bk"] == b]
            s_ = X[idx].T @ e[idx]
            meat += np.outer(s_, s_)
        V = XtX @ meat @ XtX * N_BK / (N_BK - 1)
        out = []
        for j in (0, 1):
            se = sqrt(V[j, j])
            out.append(f"{100 * (np.exp(beta[j]) - 1):+.0f}% ({100 * (np.exp(beta[j] - 1.96 * se) - 1):+.0f}% to {100 * (np.exp(beta[j] + 1.96 * se) - 1):+.0f}%)".replace("-0% (", "0% ("))
        return out
    med = np.median([r["docs"] for r in rows])
    big = split(lambda r: r["docs"] > med)
    yrs = split(lambda r: years[r["bk"]] >= 12)
    day = split(lambda r: r["order"] > 3)
    n = lambda f: (sum(1 for r in rows if f(r) and r["tool"]), sum(1 for r in rows if f(r) and not r["tool"]))  # noqa: E731
    T["groups"] = table("Time with the tool compared with time without, in groups of accounts and bookkeepers.",
                        ["Group", "Accounts with / without the tool", "With vs without (95% interval)"],
                        [[f"Accounts with up to {med:.0f} documents", "%d / %d" % n(lambda r: r["docs"] <= med), big[0]],
                         [f"Accounts with more than {med:.0f} documents", "%d / %d" % n(lambda r: r["docs"] > med), big[1]],
                         ["Bookkeepers with 8 to 11 years in the job", "%d / %d" % n(lambda r: years[r["bk"]] < 12), yrs[0]],
                         ["Bookkeepers with 12 years or more", "%d / %d" % n(lambda r: years[r["bk"]] >= 12), yrs[1]],
                         ["Accounts on the first day (1 to 3)", "%d / %d" % n(lambda r: r["order"] <= 3), day[0]],
                         ["Accounts on the second day (4 to 6)", "%d / %d" % n(lambda r: r["order"] > 3), day[1]]],
                        "Each pair of rows comes from one model with a separate tool result for each group, the number of documents and a constant per bookkeeper.")
    rws = []
    for kind in SHOP_KINDS:
        mine = [r for r in rows if r["shop"] == kind]
        if mine:
            rws.append([kind[0].upper() + kind[1:], str(sum(r["tool"] for r in mine)), str(sum(not r["tool"] for r in mine)),
                        str(int(np.median([r["docs"] for r in mine]))), f"{np.mean([r['minutes'] for r in mine]):.0f}"])
    T["shops"] = table("The 192 accounts by kind of shop.", ["Kind of shop", "With the tool", "Without the tool", "Documents (median)", "Mean minutes"], rws,
                       "Shop-months drawn by lot from the guild's archive.")
    T["suggestions"] = table("What happened to the tool's suggestions, from the program's log (accounts with the tool).",
                             ["", "The five faster bookkeepers", "The other 27 bookkeepers", "All"],
                             [["Accounts with the tool", "16", "81", "97"], ["Suggestions made per account (median)", "74", "241", "212"],
                              ["Accepted unchanged", "88%", "58%", "61%"], ["Changed by the bookkeeper", "8%", "25%", "23%"],
                              ["Deleted", "4%", "17%", "16%"], ["Entries typed by the bookkeeper per account (median)", "182", "41", "58"],
                              ["Requests written to the tool per account (median)", "2", "9", "8"]],
                             "Shares of all suggestions in the group. The five used the tool mainly for entries that repeat every month.")
    return T


def figures(rows, S):
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    pp = sorted(S["pp"].items(), key=lambda kv: kv[1])
    ax.bar(range(len(pp)), [100 * (v - 1) for _, v in pp], color=[ACCENT if v < 0.85 else "#a9c1dc" for _, v in pp])
    ax.axhline(0, color=DARK, lw=0.8)
    ax.axhline(-15, color="#999999", lw=0.8, ls="--")
    ax.set_xticks(range(len(pp)), [f"K{b + 1:02d}" for b, _ in pp], rotation=90, fontsize=6.5)
    ax.set_ylabel("Time with the tool vs\nwithout (per cent)")
    ax.text(len(pp) - 0.5, -17, "15% faster", ha="right", va="top", fontsize=7, color="#666666")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    for tool, color, label in ((False, DARK, "Without the tool"), (True, ACCENT, "With the tool")):
        mine = [r for r in rows if r["tool"] == tool]
        ax.scatter([r["docs"] for r in mine], [r["minutes"] for r in mine], s=10, color=color, alpha=0.75, label=label)
    ax.set_xlabel("Documents in the account")
    ax.set_ylabel("Minutes")
    ax.legend(fontsize=7.5, frameon=False)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    order = ["Typing entries", "Reading and correcting the tool's entries", "Writing requests to the tool and waiting", "Reading receipts and bank papers",
             "Matching the bank account", "Final checks", "Other"]
    shades = [ACCENT, "#c0504d", "#e3a19f", "#5b84b1", "#a9c1dc", "#d9d9d9", "#8c8c8c"]
    for i, key in enumerate(("with", "without")):
        left = 0
        for k, c in zip(order, shades):
            v = SHARES[key].get(k, 0)
            if v:
                ax.barh(i, v, left=left, color=c, height=0.55, label=k if i == 0 else None)
                if v >= 8:
                    ax.text(left + v / 2, i, f"{v}%", ha="center", va="center", fontsize=7, color="white" if c in (ACCENT, "#c0504d", "#5b84b1") else DARK)
                left += v
    ax.set_yticks([0, 1], ["With the tool", "Without the tool"])
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.legend(fontsize=6.5, ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.25))
    ax.set_xlabel("Per cent of the time per account")
    save_figure(fig, HERE, "fig3.png")


def mistake_figure():
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    kinds = list(MISTAKES["with"])
    pos = np.arange(len(kinds))
    ax.barh(pos - 0.2, [MISTAKES["without"][k] for k in kinds], 0.4, color="#a9c1dc", label="Without the tool (95 accounts)")
    ax.barh(pos + 0.2, [MISTAKES["with"][k] for k in kinds], 0.4, color=ACCENT, label="With the tool (97 accounts)")
    ax.set_yticks(pos, kinds, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Mistakes found by the auditor")
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.3), ncol=2)
    save_figure(fig, HERE, "fig4.png")


def main():
    rows, years, selective, S = make()
    T = tables(rows, years, selective, S)
    save_tables(HERE, T)
    figures(rows, S)
    mistake_figure()
    with open(HERE / "accounts.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["bookkeeper", "account_order", "shop_kind", "documents", "tool", "minutes", *MISTAKES["with"].keys()])
        for r in rows:
            wr.writerow([f"K{r['bk'] + 1:02d}", r["order"], r["shop"], r["docs"], int(r["tool"]), f"{r['minutes']:.1f}", *r["mistakes"].values()])
    return S


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        print("seed", find_seed())
        sys.exit()
    S = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
    print("\nratio", S["ratio"], S["lo"], S["hi"], "with/without min", S["with_min"], S["without_min"], "faster than 15%:",
          sorted(f"K{b + 1:02d}" for b, v in S["pp"].items() if v < 0.85))
