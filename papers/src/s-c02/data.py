"""Made-up data of the comment on the head-band study (s-c02). Every number here is invented for the game Proof, Please!

src/make_papers.py runs this file. It reads the made-up student data of s-c01 (students.csv; it runs that study's
data.py first if the file is missing), repeats its main calculations, adds checks of how much single students move
the result, codes 31 made-up news reports, and writes reports.csv, tables.json and the figures next to it.
"""
import csv
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "s-c01"

# the 31 reports of the first month: (kind, how many)
KINDS = [("Newspaper article", 9), ("News website", 8), ("Radio or television", 5), ("Post on a social network", 6), ("School or parents' newsletter", 3)]


def students():
    f = SOURCE / "students.csv"
    if not f.exists():
        runpy.run_path(str(SOURCE / "data.py"))["main"]()
    with f.open(encoding="utf-8") as fh:
        return [{"student": r["student"], "group": r["group"], "pre": int(r["pre"]), "post": int(r["post"]),
                 "school": int(r["school"]), "try_first": r["try_first"] == "True", "signal": float(r["signal_mean"])} for r in csv.DictReader(fh)]


def regress(y, X):
    X = np.column_stack([np.ones(len(y)), *X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = resid @ resid / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return beta, se


def ci(m, lo, hi, d=2):
    return f"{m:.{d}f} ({lo:.{d}f} to {hi:.{d}f})"


def reports(rng):
    """Code the 31 made-up reports. Counts are fixed by the comment; who gets which feature is drawn by lot."""
    rows = []
    for kind, n in KINDS:
        rows += [{"kind": kind} for _ in range(n)]
    order = rng.permutation(len(rows))
    rows = [rows[i] for i in order]
    for i, r in enumerate(rows, 1):
        r["report"] = f"R{i:02d}"
        r["week"] = int(rng.choice([1, 2, 3, 4], p=[0.45, 0.25, 0.18, 0.12]))
    # 19 reports used "damage", "harm" or "rot"; posts and websites more often than newsletters
    w = np.array([{"Newspaper article": 1.0, "News website": 1.6, "Radio or television": 1.0, "Post on a social network": 2.4,
                   "School or parents' newsletter": 0.4}[r["kind"]] for r in rows])
    words = set(rng.choice(len(rows), 19, replace=False, p=w / w.sum()))
    for i, r in enumerate(rows):
        r["words"] = []
        if i in words:
            k = rng.choice(["rot", "harm", "damage", "rot+harm", "damage+harm", "rot+damage"], p=[0.3, 0.22, 0.18, 0.12, 0.1, 0.08])
            r["words"] = k.split("+")
        r["headline"] = bool(r["words"]) and rng.random() < 0.7
    # four reports gave the size of the groups: two newspapers, one website, one newsletter
    def pick(n, ok):
        idx = [i for i, r in enumerate(rows) if ok(r)]
        return set(rng.choice(idx, n, replace=False))
    size = pick(2, lambda r: r["kind"] == "Newspaper article") | pick(1, lambda r: r["kind"] == "News website") | \
        pick(1, lambda r: r["kind"] == "School or parents' newsletter")
    test = pick(5, lambda r: r["kind"] in ("Newspaper article", "News website", "School or parents' newsletter"))
    tf = pick(3, lambda r: r["kind"] in ("Newspaper article", "Radio or television", "School or parents' newsletter"))
    denial = pick(4, lambda r: r["kind"] in ("Newspaper article", "Radio or television", "News website"))
    link = pick(11, lambda r: r["kind"] != "Radio or television")
    for i, r in enumerate(rows):
        r["size"], r["test"], r["tryfirst"], r["denial"], r["link"] = i in size, i in test, i in tf, i in denial, i in link
    return rows


def main():
    rng = np.random.default_rng(1025)
    S = students()
    A = [s for s in S if s["group"] == "assistant"]
    B = [s for s in S if s["group"] == "alone"]
    pa, pb = np.array([s["post"] for s in A], float), np.array([s["post"] for s in B], float)
    t, out = {}, {}

    # 1. repeat of the main results
    d = diff_ci(pa, pb)
    y = np.array([s["post"] for s in S], float)
    g = np.array([s["group"] == "assistant" for s in S], float)
    pre = np.array([s["pre"] for s in S], float)
    sch = np.array([s["school"] == 2 for s in S], float)
    b1, se1 = regress(y, [g, pre])
    b2, se2 = regress(y, [g, pre, sch])
    adj = (b1[1], b1[1] - 1.96 * se1[1], b1[1] + 1.96 * se1[1])
    adj2 = (b2[1], b2[1] - 1.96 * se2[1], b2[1] + 1.96 * se2[1])
    out.update(meanA=pa.mean(), meanB=pb.mean(), diff=d, adj=adj, adj2=adj2)
    t["repeat"] = table("The main results of the head-band study: as reported, and as we calculated them again from the data tables.",
                        ["Result", "Reported in the study", "Our calculation"], [
                            ["Final test, assistant group, mean (of 20)", "9.00", f"{pa.mean():.2f}"],
                            ["Final test, alone group, mean (of 20)", "14.00", f"{pb.mean():.2f}"],
                            ["Difference with 95% interval", "-5.00 (-7.21 to -2.79)", ci(*d)],
                            ["Difference adjusted for the pre-test", "-4.61 (-5.92 to -3.30)", ci(*adj)],
                            ["Adjusted for the pre-test and school", "-4.61 (-5.89 to -3.33)", ci(*adj2)],
                            ["Medians", "9.5 and 14", f"{np.median(pa):g} and {np.median(pb):g}"]],
                        "Our calculation uses the table of all 40 students that the authors made available.")

    # 2. how much single students move the result
    sa, sb = np.sort(pa), np.sort(pb)
    rows2, drops = [], {}
    for k in range(0, 6):
        a_wo = sa[k:]
        b_wo = sb[:len(sb) - k] if k else sb
        both_a, both_b = sa[k:], sb[k:] if k else sb
        drops[k] = (sb.mean() - a_wo.mean(), b_wo.mean() - sa.mean(), both_b.mean() - both_a.mean())
        rows2.append([str(k), f"{a_wo.mean():.2f}", f"{drops[k][0]:.1f}", f"{drops[k][1]:.1f}", f"{drops[k][2]:.1f}"])
    out["drops"] = drops
    t["drops"] = table("How the difference in the final test changes when the weakest or strongest students are left out.",
                       ["Students left out (k)", "Assistant group without its k weakest: mean", "Difference: k weakest of the assistant group left out",
                        "Difference: k strongest of the alone group left out", "Difference: k lowest of each group left out"], rows2,
                       "Difference: alone group minus assistant group, in problems of 20. k = 0 is the full data. "
                       "The last column is the check that the authors reported for k = 3.")
    # leave one out
    loo = []
    for i in range(len(S)):
        rest = [s for j, s in enumerate(S) if j != i]
        loo.append(np.mean([s["post"] for s in rest if s["group"] == "alone"]) - np.mean([s["post"] for s in rest if s["group"] == "assistant"]))
    out["loo"] = (min(loo), max(loo))
    # permutation and bootstrap
    allp = np.concatenate([pa, pb])
    obs = pb.mean() - pa.mean()
    perm = np.empty(100_000)
    for i in range(len(perm)):
        x = rng.permutation(allp)
        perm[i] = x[20:].mean() - x[:20].mean()
    p_perm = (np.sum(perm >= obs) + 1) / (len(perm) + 1)
    boot = np.empty(20_000)
    for i in range(len(boot)):
        boot[i] = rng.choice(pb, 20).mean() - rng.choice(pa, 20).mean()
    blo, bhi = np.percentile(boot, [2.5, 97.5])
    beat = np.mean([1.0 if b > a else 0.5 if b == a else 0.0 for a in pa for b in pb])
    out.update(p_perm=p_perm, perm_max=perm.max(), boot=(blo, bhi), beat=beat)
    # without the three weakest, with an interval
    d3 = diff_ci(sb, sa[3:])
    out["d3"] = d3
    t["checks"] = table("Further checks of the main result.", ["Check", "Result"], [
        ["Difference, all 40 students", f"{obs:.2f} problems"],
        ["Smallest and largest difference when any one student is left out", f"{min(loo):.2f} and {max(loo):.2f}"],
        ["Without the three weakest students of the assistant group", ci(*d3, 1)],
        ["Reshufflings (of 100,000) that gave a difference at least this large", f"{int(np.sum(perm >= obs - 1e-9))}"],
        ["Largest difference among the 100,000 reshufflings", f"{perm.max():.2f}"],
        ["95% interval of the difference from 20,000 resamplings", f"{blo:.2f} to {bhi:.2f}"],
        ["Chance that a student of the alone group scored higher than a student of the assistant group (a tie counts as half)", f"{100 * beat:.0f}%"]],
        "Differences: alone group minus assistant group. Reshuffling: the 40 scores were divided at random into two groups of 20, "
        "100,000 times. Resampling: 20 scores were drawn with replacement from each group, 20,000 times.")

    # does the signal add anything beyond the pre-test?
    rows5 = []
    for name, grp in (("Assistant group", A), ("Alone group", B)):
        yy = np.array([s["post"] for s in grp], float)
        pp = np.array([s["pre"] for s in grp], float)
        ss = np.array([s["signal"] for s in grp], float)
        r_sig = np.corrcoef(ss, yy)[0, 1]
        r_pre = np.corrcoef(pp, yy)[0, 1]
        r_sp = np.corrcoef(ss, pp)[0, 1]
        bb, se = regress(yy, [pp, ss])
        out[f"sig_{name[:3]}"] = (r_sig, r_pre, r_sp, bb[2], bb[2] - 1.96 * se[2], bb[2] + 1.96 * se[2])
        rows5.append([name, f"{r_sig:.2f}", f"{r_pre:.2f}", f"{r_sp:.2f}", ci(bb[2] * 10, (bb[2] - 1.96 * se[2]) * 10, (bb[2] + 1.96 * se[2]) * 10)])
    t["signal"] = table("Effort signal, pre-test and final test within each group of the head-band study.",
                        ["Group (20 students each)", "Signal and final test: correlation", "Pre-test and final test: correlation",
                         "Signal and pre-test: correlation", "Final test per 10 points of signal, with the pre-test held equal"], rows5,
                        "Signal: each student's mean effort signal over the sessions. Last column: estimate with 95% interval from a linear model "
                        "of the final test on the pre-test and the signal, within the group.")

    # the six who tried first
    tf = np.array([s["post"] for s in A if s["try_first"]], float)
    ot = np.array([s["post"] for s in A if not s["try_first"]], float)
    out["tf"] = (len(tf), mean_ci(tf), diff_ci(tf, pb), len(ot), mean_ci(ot), diff_ci(ot, pb))
    out["tf_pre"] = (np.mean([s["pre"] for s in A if s["try_first"]]), np.mean([s["pre"] for s in A if not s["try_first"]]))

    # 3. what a repeat would need
    sd = np.sqrt((pa.var(ddof=1) + pb.var(ddof=1)) / 2)
    out["sd"] = sd
    rows3 = []
    for n in (20, 50, 100, 150, 200):
        hw = 1.96 * sd * np.sqrt(2 / n)
        rows3.append([str(n), str(2 * n), f"{hw:.2f}"])
        out[f"hw{n}"] = hw
    t["size"] = table("How precisely a difference in the final test can be estimated with groups of different size.",
                      ["Students per group", "Students in all", "95% interval: plus or minus (problems)"], rows3,
                      f"Assuming the spread of the head-band study: a standard deviation of {sd:.2f} problems within each group.")

    # 4. the 31 reports
    R = reports(rng)
    with (HERE / "reports.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["report", "kind", "week", "words", "in_headline", "gave_group_size", "said_test_after_one_week", "mentioned_try_first",
                    "quoted_no_damage", "linked_to_study"])
        for r in R:
            w.writerow([r["report"], r["kind"], r["week"], "+".join(r["words"]), r["headline"], r["size"], r["test"], r["tryfirst"],
                        r["denial"], r["link"]])
    n = len(R)
    feats = [("Used the words \"damage\", \"harm\" or \"rot\"", lambda r: bool(r["words"])),
             ("... in the headline or first sentence", lambda r: r["headline"]),
             ("Said that the study did not measure damage", lambda r: r["denial"]),
             ("Gave the size of the groups", lambda r: r["size"]),
             ("Said that the test came one week after the sessions", lambda r: r["test"]),
             ("Mentioned the students who tried first", lambda r: r["tryfirst"]),
             ("Linked to or named the study", lambda r: r["link"])]
    out["feats"] = {name: sum(f(r) for r in R) for name, f in feats}
    rows4 = []
    for kind, k in KINDS:
        mine = [r for r in R if r["kind"] == kind]
        rows4.append([kind, str(k)] + [str(sum(f(r) for r in mine)) for _, f in feats[:1] + feats[2:5]])
    rows4.append(["All reports", str(n)] + [f"{sum(f(r) for r in R)} ({100 * sum(f(r) for r in R) / n:.0f}%)" for _, f in feats[:1] + feats[2:5]])
    t["reports"] = table("The 31 reports of the first month, by kind.", ["Kind of report", "Reports", "Used damage, harm or rot",
                                                                         "Said damage was not measured", "Gave group size", "Said one week"],
                         rows4, "A report is counted once in each column if it did the thing at least once.")
    wd = {x: sum(x in r["words"] for r in R) for x in ("rot", "harm", "damage")}
    out["words"] = wd
    both = sum(len(r["words"]) > 1 for r in R)
    out["both"] = both
    out["words_and_denial"] = sum(bool(r["words"]) and r["denial"] for r in R)
    out["denial_words_headline"] = sum(r["denial"] and r["headline"] for r in R)
    # agreement of the two coders: the second coder's codes differ now and then from the settled ones
    codes = [(r["report"], k) for r in R for k in ("words", "headline", "denial", "size", "test", "tryfirst", "link")]
    flip = rng.random(len(codes)) < np.array([0.09 if k == "denial" else 0.03 for _, k in codes])
    out["coding"] = (len(codes), int(flip.sum()), sum(int(f) for f, (_, k) in zip(flip, codes) if k == "denial"))
    out["by_week"] = {k: (sum(r["week"] == k for r in R), sum(r["week"] == k and bool(r["words"]) for r in R)) for k in (1, 2, 3, 4)}
    t["reportlist"] = table("All 31 reports as we coded them.", ["Report", "Kind", "Week", "Words used", "Headline", "Size", "One week",
                                                                  "Tried first", "No damage", "Link"],
                            [[r["report"], r["kind"], str(r["week"]), ", ".join(r["words"]) or "none", *("yes" if r[k] else "-" for k in
                              ("headline", "size", "test", "tryfirst", "denial", "link"))] for r in R],
                            "Week: week after the study appeared. Headline: one of the words in the headline or first sentence. "
                            "Size: gave the size of the groups. One week: said that the test came one week after the sessions. "
                            "Tried first: mentioned the six students who tried first. No damage: said that the study did not measure damage. "
                            "Link: linked to or named the study.", small=True, widths=[8, 22, 7, 13, 9, 7, 8, 8, 9, 7])

    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    for row, (vals, name) in enumerate(((pa, "Assistant group"), (pb, "Alone group"))):
        v = np.sort(vals)
        jit = (np.arange(len(v)) % 4 - 1.5) * 0.06
        cols = [SHADES[5] if (row == 0 and i < 3) else (ACCENT if row == 0 else DARK) for i in range(len(v))]
        ax.scatter(v, row + jit, c=cols, s=22, zorder=3)
        ax.plot([vals.mean()] * 2, [row - 0.3, row + 0.3], color=DARK, lw=1)
    ax.plot([sa[3:].mean()] * 2, [-0.3, 0.3], color=SHADES[5], lw=1, ls="--")
    ax.set_yticks([0, 1], ["Assistant group", "Alone group"])
    ax.set_xlabel("Final test: problems solved of 20")
    ax.set_xlim(0, 20)
    ax.set_ylim(-0.6, 1.6)
    save_figure(fig, HERE, "fig1.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    ks = list(range(6))
    ax.plot(ks, [drops[k][0] for k in ks], "o-", color=SHADES[5], ms=4, label="Weakest of the assistant group left out")
    ax.plot(ks, [drops[k][1] for k in ks], "s-", color=DARK, ms=4, label="Strongest of the alone group left out")
    ax.plot(ks, [drops[k][2] for k in ks], "^-", color=ACCENT, ms=4, label="Lowest of each group left out")
    ax.set_xlabel("Number of students left out (k)")
    ax.set_ylabel("Difference in the final test\n(problems, alone minus assistant)")
    ax.set_ylim(0, 6)
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    save_figure(fig, HERE, "fig2.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    names = [f[0] for f in feats]
    vals = [out["feats"][nm] for nm in names]
    ax.barh(range(len(names)), vals, color=[SHADES[5] if i < 2 else ACCENT for i in range(len(names))], height=0.6)
    for i, v in enumerate(vals):
        ax.text(v + 0.3, i, str(v), va="center", fontsize=8)
    ax.set_yticks(range(len(names)), [nm.replace('"', "") for nm in names], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 31)
    ax.set_xlabel("Reports (of 31)")
    save_figure(fig, HERE, "fig3.png")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    nn = np.arange(10, 201)
    ax.plot(nn, 1.96 * sd * np.sqrt(2 / nn), color=ACCENT)
    for n0, lab in ((20, "head-band study"), (100, "proposed repeat")):
        h = 1.96 * sd * np.sqrt(2 / n0)
        ax.plot([n0], [h], "o", color=SHADES[5])
        ax.annotate(f"{lab}: {2 * n0} students,\nplus or minus {h:.1f}", (n0, h), xytext=(n0 + 12, h + 0.35), fontsize=7.5)
    ax.set_xlabel("Students per group")
    ax.set_ylabel("95% interval of the difference:\nplus or minus (problems)")
    ax.set_ylim(0, 3.5)
    save_figure(fig, HERE, "fig4.png")

    save_tables(HERE, t)
    return t, out


if __name__ == "__main__":
    t, out = main()
    for name, tab in t.items():
        if name == "reportlist":
            continue
        print(f"\n== {name}: {tab['caption']}")
        print(" | ".join(tab["header"]))
        for r in tab["rows"]:
            print(" | ".join(r))
    for k, v in out.items():
        print(k, v)
