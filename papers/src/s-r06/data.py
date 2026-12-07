"""Made-up data of the second look at trainee contracts (s-r06). Every firm, answer and number here is invented for the game Proof, Please!

src/make_papers.py runs main(). It reads the public register of trainee contracts (../s-r05/register.csv, as made for the study s-r05),
adds the made-up answers of the survey of firms, and writes survey.csv, tables.json and the figures next to this file.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import *  # noqa: E402,F403

SEED = 606
REGISTER = HERE.parent / "s-r05" / "register.csv"
MONTHS = [f"{y}-{m:02d}" for y in range(2019, 2026) for m in range(1, 13)]
BASE_YEARS = ("2019", "2021")          # 2020 left out: a weaker year in all trades
LOAN = {"2022-09": 2.5, "2022-10": 3.5, "2022-11": 4.5}   # cost of loans of the city bank from the first day of the month; 1.0 before
SIZES = ["1 to 9", "10 to 49", "50 to 249", "250 or more"]
N_SENT, N_ANSWER, N_AI = 1000, 410, 236
TARGET = {True: -12, False: -10}


def loan_rate(month):
    rate = 1.0
    for k, v in LOAN.items():
        if month >= k:
            rate = v
    return rate


def load():
    rows = list(csv.DictReader(open(REGISTER, encoding="utf-8")))
    for r in rows:
        r["year"] = int(r["month"][:4])
    return rows


def index(rows, sel, base_years=BASE_YEARS):
    """Contracts in each month as a share of the mean of the same calendar month in 2019 and 2021 (= 100)."""
    c = defaultdict(int)
    for r in rows:
        if sel(r):
            c[r["month"]] += 1
    base = {m: np.mean([c[f"{y}-{m:02d}"] for y in base_years]) for m in range(1, 13)}
    raw = np.array([100 * c[mo] / base[int(mo[5:])] for mo in MONTHS])
    smooth = np.array([raw[max(0, i - 2):i + 1].mean() for i in range(len(raw))])   # mean of the month and the two months before
    return raw, smooth, c


def timing(smooth, limit=99):
    i22 = MONTHS.index("2022-01")
    after = smooth[MONTHS.index("2024-01"):].mean()
    fall = 100 - after
    start = None
    for i in range(i22, len(MONTHS)):
        if all(smooth[j] < limit for j in range(i, len(MONTHS))):
            start = MONTHS[i]
            break
    share = {m: (100 - smooth[MONTHS.index(m)]) / fall for m in ("2022-12", "2023-04", "2023-09")}
    return start, after, fall, share


def season_gap(rows):
    share = {}
    for y in ("2019", "2020", "2021"):
        c = defaultdict(int)
        for r in rows:
            if r["month"][:4] == y:
                c[int(r["month"][5:])] += 1
        n = sum(c.values())
        share[y] = [100 * c[m] / n for m in range(1, 13)]
    return max(max(share[a][m] for a in share) - min(share[a][m] for a in share) for m in range(12))


def firm_counts(rows):
    cnt = defaultdict(lambda: [0, 0])
    info = {}
    for r in rows:
        if r["group"] != "office":
            continue
        cnt[r["firm"]][0 if r["year"] <= 2022 else 1] += 1
        info[r["firm"]] = r["firm_size"]
    return cnt, info


def change(firms, cnt):
    b = sum(cnt[f][0] for f in firms) / 4
    a = sum(cnt[f][1] for f in firms) / 3
    return 100 * (a / b - 1)


def survey(rows):
    rng = np.random.default_rng(SEED)
    cnt, size = firm_counts(rows)
    firms = sorted(cnt)
    sent = list(rng.choice(firms, N_SENT, replace=False))
    p_ans = np.array([{"1 to 9": 0.33, "10 to 49": 0.40, "50 to 249": 0.47, "250 or more": 0.55}[size[f]] for f in sent])
    answered = list(np.array(sent)[rng.choice(N_SENT, N_ANSWER, replace=False, p=p_ans / p_ans.sum())])
    p_ai = np.array([{"1 to 9": 0.45, "10 to 49": 0.55, "50 to 249": 0.65, "250 or more": 0.75}[size[f]] for f in answered])
    ai = set(np.array(answered)[rng.choice(N_ANSWER, N_AI, replace=False, p=p_ai / p_ai.sum())].tolist())
    # the made-up answers: swap firms of the same size between answered and not answered, then between with and without AI,
    # until the rounded changes match the design of the study and the two groups moved alike before 2023
    def pre(fs):
        b = sum(pre_cnt[f][0] for f in fs)
        a = sum(pre_cnt[f][1] for f in fs)
        return 100 * (a / b - 1) if b else 0.0
    pre_cnt = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["group"] == "office" and r["year"] <= 2022:
            pre_cnt[r["firm"]][0 if r["year"] <= 2020 else 1] += 1
    nonresp = [f for f in sent if f not in set(answered)]
    for _ in range(40000):
        c = change(answered, cnt)
        if -11.7 <= c <= -11.2:
            break
        i, j = int(rng.integers(len(answered))), int(rng.integers(len(nonresp)))
        if size[answered[i]] != size[nonresp[j]]:
            continue
        new = answered[:i] + [nonresp[j]] + answered[i + 1:]
        if abs(change(new, cnt) + 11.45) < abs(c + 11.45):
            if answered[i] in ai:
                ai = (ai - {answered[i]}) | {nonresp[j]}
            nonresp[j], answered[i] = answered[i], nonresp[j]
    def cost(ai_set):
        A = [f for f in answered if f in ai_set]
        N = [f for f in answered if f not in ai_set]
        return abs(change(A, cnt) - TARGET[True]) + abs(change(N, cnt) - TARGET[False]) + 0.2 * max(0, abs(pre(A) - pre(N)) - 4)
    best = cost(ai)
    for _ in range(40000):
        A = [f for f in answered if f in ai]
        N = [f for f in answered if f not in ai]
        if round(change(A, cnt)) == TARGET[True] and round(change(N, cnt)) == TARGET[False] and abs(pre(A) - pre(N)) <= 4:
            break
        x, y = A[int(rng.integers(len(A)))], N[int(rng.integers(len(N)))]
        if size[x] != size[y]:
            continue
        new = (ai - {x}) | {y}
        cst = cost(new)
        if cst < best:
            ai, best = new, cst
    return cnt, size, sent, answered, ai


def boot_diff(a_set, n_set, cnt, rng, n=2000):
    out = []
    a_set, n_set = np.array(a_set), np.array(n_set)
    for _ in range(n):
        A = a_set[rng.integers(0, len(a_set), len(a_set))]
        B = n_set[rng.integers(0, len(n_set), len(n_set))]
        out.append(change(A, cnt) - change(B, cnt))
    return np.percentile(out, [2.5, 97.5])


def tables(rows, cnt, size, sent, answered, ai):
    T, S = {}, {}
    off_raw, off, oc = index(rows, lambda r: r["group"] == "office")
    han_raw, han, hc = index(rows, lambda r: r["group"] == "hands-on")
    S["off"], S["han"], S["off_raw"] = off, han, off_raw
    start, after, fall, share = timing(off)
    S.update(start=start, after=after, fall=fall, share=share)
    h_start, h_after, h_fall, _ = timing(han)
    # quarter table
    rws = []
    for y in (2022, 2023, 2024, 2025):
        for q in range(4):
            ms = [f"{y}-{3 * q + k + 1:02d}" for k in range(3)]
            i = [MONTHS.index(m) for m in ms]
            rws.append([f"{y} Q{q + 1}", f"{sum(oc[m] for m in ms):,}", f"{off_raw[i].mean():.1f}", f"{sum(hc[m] for m in ms):,}", f"{han_raw[i].mean():.1f}",
                        f"{loan_rate(ms[-1]):.1f}%"])
    T["quarters"] = table("New trainee contracts by quarter, 2022 to 2025, against the same months of 2019 and 2021, and the cost of loans.",
                          ["Quarter", "Office: contracts", "Office: index", "Hands-on: contracts", "Hands-on: index", "Cost of loans at the end of the quarter"], rws,
                          "Index: contracts in each month as a share of the mean of the same month in 2019 and 2021 (= 100), averaged over the three months of the quarter. "
                          "Cost of loans: the rate of the city bank; 1.0% from 2019 until August 2022.")
    T["timing"] = table("When the fall in office trades happened.", ["", "Office trades", "Hands-on trades"],
                        [["Mean index, January 2024 to December 2025", f"{after:.1f}", f"{h_after:.1f}"],
                         ["Size of the whole fall (points below 100)", f"{fall:.1f}", "no fall"],
                         ["First month from which the index stayed below 99", start, "-"],
                         ["Share of the whole fall reached by December 2022", f"{100 * share['2022-12']:.0f}%", "-"],
                         ["Share of the whole fall reached by April 2023", f"{100 * share['2023-04']:.0f}%", "-"],
                         ["Share of the whole fall reached by September 2023", f"{100 * share['2023-09']:.0f}%", "-"]],
                        "Index smoothed over the month and the two months before. We call the month in the third row the start of the fall. "
                        f"Season: in 2019 to 2021, the share of a year's contracts signed in any calendar month differed between the years by at most {season_gap(rows):.1f} points.")
    # trades: start and share by April 2023, for the four largest office trades
    rws = []
    for tr in ["Office clerk", "Wholesale clerk", "Legal office clerk", "Media designer", "Bank clerk"]:
        raw, sm, _ = index(rows, lambda r, tr=tr: r["trade"] == tr)
        st, af, fl, sh = timing(sm)
        rws.append([tr, f"{af:.1f}", f"{fl:.1f}" if fl > 3 else "no clear fall", st if fl > 3 and st else "-", f"{100 * sh['2023-04']:.0f}%" if fl > 3 else "-"])
    T["trades"] = table("Timing of the fall in single office trades.", ["Trade", "Mean index 2024 to 2025", "Size of the fall", "Start of the fall",
                                                                         "Share of the fall reached by April 2023"], rws,
                        "Same method as Table 2, for each trade alone. Single trades have fewer contracts per month, so their timing is less certain.")
    # survey
    rws = []
    for s in SIZES:
        sn = [f for f in sent if size[f] == s]
        an = [f for f in answered if size[f] == s]
        rws.append([s, str(len(sn)), f"{len(an)} ({100 * len(an) / len(sn):.0f}%)", f"{sum(1 for f in an if f in ai)} ({100 * sum(1 for f in an if f in ai) / len(an):.0f}%)"])
    rws.append(["All", str(len(sent)), f"{len(answered)} ({100 * len(answered) / len(sent):.0f}%)", f"{len(ai)} ({100 * len(ai) / len(answered):.0f}%)"])
    T["survey"] = table("The survey of firms that train office workers.", ["Workers in the firm", "Firms asked", "Firms that answered", "Answered: AI used weekly"], rws,
                        "Firms drawn by lot from the 1,560 firms that signed at least one office trainee contract from 2019 to 2025. Size from the register of trainee contracts.")
    rng = np.random.default_rng(SEED + 1)
    a_set = [f for f in answered if f in ai]
    n_set = [f for f in answered if f not in ai]
    lo, hi = boot_diff(a_set, n_set, cnt, rng)
    ca, cn = change(a_set, cnt), change(n_set, cnt)
    nonresp = [f for f in sent if f not in answered]
    notsent = [f for f in cnt if f not in sent]
    S.update(ca=ca, cn=cn, lo=lo, hi=hi)
    rws = []
    for lab, fs in (("Firms with AI used weekly", a_set), ("Firms without", n_set), ("All firms that answered", answered), ("Firms that did not answer", nonresp),
                    ("Firms not asked", notsent)):
        rws.append([lab, str(len(fs)), f"{sum(cnt[f][0] for f in fs) / 4:,.0f}", f"{sum(cnt[f][1] for f in fs) / 3:,.0f}", f"{change(fs, cnt):+.1f}%"])
    rws.append(["Difference, with AI minus without (95% interval)", "", "", "", f"{ca - cn:+.1f} points ({lo:+.1f} to {hi:+.1f})"])
    T["ai"] = table("New office trainee contracts per year before and after spring 2023, by the firms' answer.",
                    ["Firms", "Firms", "Per year, 2019 to 2022", "Per year, 2023 to 2025", "Change"], rws,
                    "Interval: from 2,000 new draws of firms with replacement within each group (bootstrap).")
    # checks
    def ch(fs):
        return change(fs, cnt) if fs and sum(cnt[f][0] for f in fs) else float("nan")
    rws = []
    for s in SIZES:
        A = [f for f in a_set if size[f] == s]
        N = [f for f in n_set if size[f] == s]
        rws.append([f"Firms with {s} workers", f"{len(A)} / {len(N)}", f"{ch(A):+.0f}%", f"{ch(N):+.0f}%"])
    big = sorted(answered, key=lambda f: -cnt[f][0])[:10]
    A = [f for f in a_set if f not in big]
    N = [f for f in n_set if f not in big]
    rws.append(["Without the 10 firms with the most contracts before", f"{len(A)} / {len(N)}", f"{ch(A):+.0f}%", f"{ch(N):+.0f}%"])
    def ch22(fs):
        b = sum(1 for r in rows if r["group"] == "office" and r["firm"] in set(fs) and r["year"] == 2022)
        a = sum(cnt[f][1] for f in fs) / 3
        return 100 * (a / b - 1)
    rws.append(["Only 2022 as the year before", f"{len(a_set)} / {len(n_set)}", f"{ch22(a_set):+.0f}%", f"{ch22(n_set):+.0f}%"])
    def pre(fs):
        b = sum(1 for r in rows if r["group"] == "office" and r["firm"] in set(fs) and r["year"] in (2019, 2020))
        a = sum(1 for r in rows if r["group"] == "office" and r["firm"] in set(fs) and r["year"] in (2021, 2022))
        return 100 * (a / b - 1)
    S["pre"] = (pre(a_set), pre(n_set))
    rws.append(["Before only: 2021 and 2022 against 2019 and 2020", f"{len(a_set)} / {len(n_set)}", f"{pre(a_set):+.0f}%", f"{pre(n_set):+.0f}%"])
    T["checks"] = table("Change in new office trainee contracts, firms with and without AI used weekly, under other choices.",
                        ["Choice", "Firms with / without AI", "With AI", "Without AI"], rws,
                        "The last row compares two periods before chat assistants became common; a large difference there would point to groups that differed already before.")
    # the start of the fall under other choices
    office = lambda r: r["group"] == "office"  # noqa: E731
    rws = []
    for lab, base, lim in (("Main choice: base 2019 and 2021, stays below 99", BASE_YEARS, 99), ("Stays below 98", BASE_YEARS, 98), ("Stays below 97", BASE_YEARS, 97),
                           ("Base 2019, 2020 and 2021", ("2019", "2020", "2021"), 99), ("Base 2021 only", ("2021",), 99), ("Base 2019 only", ("2019",), 99)):
        raw, sm, _ = index(rows, office, base)
        st, af, fl, sh = timing(sm, lim)
        rws.append([lab, st or "-", f"{100 * sh['2023-04']:.0f}%"])
    T["start"] = table("The start of the fall in office trades, and the share of the fall reached by April 2023, under other choices.",
                       ["Choice", "Start of the fall", "Share of the fall by April 2023"], rws)
    district = {}
    for r in rows:
        district[r["firm"]] = r["district"]
    rws = []
    for d in ["Neon School", "Arcade Harbor", "Flood Street", "Lantern Hill", "Old Mill", "Tin Roof"]:
        sn = [f for f in sent if district[f] == d]
        an = [f for f in answered if district[f] == d]
        rws.append([d, str(len(sn)), f"{len(an)} ({100 * len(an) / len(sn):.0f}%)", f"{sum(1 for f in an if f in ai)} ({100 * sum(1 for f in an if f in ai) / len(an):.0f}%)"])
    T["districts"] = table("The survey by district of the firm.", ["District", "Firms asked", "Firms that answered", "Answered: AI used weekly"], rws)
    T["stories"] = table("What each story expects, and what we found.", ["Question", "If AI is the main cause", "If dearer loans are the main cause", "What we found"],
                         [["When did the fall begin?", "In spring 2023 or later", "In autumn 2022", f"{start}; {100 * share['2023-04']:.0f}% of the fall by April 2023"],
                          ["Did office and hands-on trades move apart?", "Yes", "Not necessarily; both depend on loans", "Yes: office index 86.5, hands-on 102.1 in 2024 and 2025"],
                          ["Did firms with AI cut more?", "Yes, clearly", "No", f"A little: {ca:.1f}% against {cn:.1f}%, interval of the difference {lo:+.1f} to {hi:+.1f} points"],
                          ["Did experienced staff stay?", "Yes", "Yes", "Yes, as found by the City Work Office"]],
                         "The last row is taken from the study of the City Work Office; all other rows from this study.")
    # monthly index, appendix
    rws = []
    for i, m in enumerate(MONTHS):
        if m >= "2019-01":
            rws.append([m, f"{oc[m]}", f"{off_raw[i]:.1f}", f"{off[i]:.1f}", f"{hc[m]}", f"{han[i]:.1f}"])
    T["months"] = table("New trainee contracts by month, 2019 to 2025.", ["Month", "Office: contracts", "Office: index", "Office: index, smoothed", "Hands-on: contracts",
                                                                         "Hands-on: index, smoothed"], rws,
                        "Index: share of the mean of the same month in 2019 and 2021 (= 100). Smoothed: mean of the month and the two months before.", small=True)
    S["sizes_ai"] = {s: (sum(1 for f in answered if size[f] == s and f in ai), sum(1 for f in answered if size[f] == s)) for s in SIZES}
    return T, S


def figures(S):
    x = np.arange(len(MONTHS))
    ticks = [MONTHS.index(f"{y}-01") for y in range(2019, 2026)]
    i23, i22 = MONTHS.index("2023-04"), MONTHS.index("2022-10")
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    ax.plot(x, S["off_raw"], color="#a9c1dc", lw=0.8, label="Office trades, each month")
    ax.plot(x, S["off"], color=ACCENT, lw=1.6, label="Office trades, smoothed")
    ax.axvline(i22, color="#c0504d", lw=0.9, ls="--")
    ax.axvline(i23, color="#666666", lw=0.9, ls=":")
    ax.text(i22 - 1, 113, "autumn 2022:\nloans dearer", ha="right", fontsize=6.5, color="#c0504d", va="top")
    ax.text(i23 + 1, 113, "spring 2023:\nchat assistants\ncommon", ha="left", fontsize=6.5, color="#666666", va="top")
    ax.axhline(100, color="#999999", lw=0.6)
    ax.set_xticks(ticks, [str(y) for y in range(2019, 2026)])
    ax.set_ylim(75, 115)
    ax.set_ylabel("Index (same month of\n2019 and 2021 = 100)")
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.plot(x, S["off"], color=ACCENT, lw=1.4, label="Office trades")
    ax.plot(x, S["han"], color="#8c8c8c", lw=1.4, label="Hands-on trades")
    ax2 = ax.twinx()
    ax2.step(x, [loan_rate(m) for m in MONTHS], where="post", color="#c0504d", lw=1, ls="--", label="Cost of loans (right)")
    ax2.set_ylim(0, 9)
    ax2.set_ylabel("Cost of loans (per cent)", fontsize=8, color="#c0504d")
    ax.set_xticks(ticks, [str(y) for y in range(2019, 2026)])
    ax.set_ylim(80, 112)
    ax.set_ylabel("Index, smoothed")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7, frameon=False, loc="lower left")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    labs = ["Firms with AI\nused weekly", "Firms without"]
    vals = [S["ca"], S["cn"]]
    ax.bar([0, 1], vals, 0.5, color=[ACCENT, "#a9c1dc"])
    for i, v in enumerate(vals):
        ax.text(i, v - 0.6, f"{v:.0f}%", ha="center", va="top", fontsize=8)
    ax.set_xticks([0, 1], labs, fontsize=8)
    ax.set_ylim(-16, 0)
    ax.set_ylabel("Change in office trainee\ncontracts per year (per cent)")
    save_figure(fig, HERE, "fig3.png")


def share_figure(S):
    x = np.arange(len(MONTHS))
    i0, i1 = MONTHS.index("2022-06"), MONTHS.index("2024-06")
    sh = [(100 - S["off"][i]) / S["fall"] * 100 for i in range(i0, i1 + 1)]
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    ax.plot(x[i0:i1 + 1], sh, color=ACCENT, lw=1.5)
    ax.axhline(50, color="#999999", lw=0.7, ls=":")
    ax.axvline(MONTHS.index("2023-04"), color="#666666", lw=0.9, ls=":")
    ax.axvline(MONTHS.index("2022-10"), color="#c0504d", lw=0.9, ls="--")
    ticks = [MONTHS.index(m) for m in ("2022-07", "2023-01", "2023-07", "2024-01")]
    ax.set_xticks(ticks, ["Jul 2022", "Jan 2023", "Jul 2023", "Jan 2024"], fontsize=8)
    ax.set_ylim(-20, 120)
    ax.set_ylabel("Share of the whole fall\nreached (per cent)", fontsize=8)
    save_figure(fig, HERE, "fig4.png")


def main():
    rows = load()
    cnt, size, sent, answered, ai = survey(rows)
    T, S = tables(rows, cnt, size, sent, answered, ai)
    save_tables(HERE, T)
    figures(S)
    share_figure(S)
    with open(HERE / "survey.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["firm", "firm_size", "answered", "ai_weekly"])
        for f in sent:
            w.writerow([f, size[f], f in answered, (f in ai) if f in answered else ""])
    return S


if __name__ == "__main__":
    S = main()
    import json as _j
    T = _j.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for k, t in T.items():
        if k == "months":
            continue
        print(f"\n== {k}: {t['caption']}\n" + " | ".join(t["header"]))
        for row in t["rows"]:
            print(" | ".join(row))
    print({k: v for k, v in S.items() if k not in ("off", "han", "off_raw")})
