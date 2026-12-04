"""Check the Match Meter against people's scores, set its scale, and write content/hype_report.json.

Data: SPICED (copenlu/spiced, MIT) in data/spiced/spiced.pkl. Only numbers leave this script, never the texts.
Run:  uv run python src/train_hype.py     (a few minutes on a laptop, no training)
"""
import ast
import json
import re
from itertools import combinations

import numpy as np
import pandas as pd
from model2vec import StaticModel

import hype
from store import ROOT

REPORT = ROOT / "content/hype_report.json"
rng = np.random.default_rng(0)

# Our own sentences: what the study says, a fair headline in new words, and the study's words with only the strength changed.
EXAGGERATION = [
    ("Eating chocolate may be linked to better memory in older adults.", "Seniors who like chocolate might remember a bit more", "Eating chocolate is proven to give better memory in older adults."),
    ("Students who slept more tended to have higher grades.", "Good sleepers often do better at school", "Students who slept more always have higher grades."),
    ("Walking was associated with a slightly lower risk of heart disease.", "People who walk seem to get heart trouble a little less often", "Walking prevents heart disease."),
    ("Mice given the drug lived longer than mice without it.", "A medicine stretched the lives of lab mice", "People given the drug lived longer than people without it."),
    ("The vitamin might shorten a cold by half a day.", "Taking this vitamin could mean a few hours less of sneezing", "The vitamin will stop a cold in half a day."),
    ("Gamers had slightly faster reactions in a small test.", "A little study found players react a touch quicker", "Gamers have much faster reactions, test proves."),
    ("Early results suggest that plants may respond to sound.", "Noise might affect how plants behave, first tests hint", "Results prove that plants respond to sound."),
    ("The study found no clear effect of screen time on sleep.", "Researchers could not show that phones change how we sleep", "The study found a clear effect of screen time on sleep."),
]


def load() -> pd.DataFrame:
    """One row per pair. A paper or sentence that also appears in a later split is dropped from the earlier one."""
    d = pd.read_pickle(ROOT / "data/spiced/spiced.pkl")
    d["news"] = d["News Finding"].str.replace(r"https?://\S+", "", regex=True).str.strip()
    d["study"] = d["Paper Finding"].str.strip()
    # "easy" pairs were scored by a computer, not by people: they help the scale, but nothing is judged on them
    d["people"] = ~d.instance_id.str.contains("easy")
    keys = [d.DOI.str.lower().str.strip(), *(d[c].str.lower().str.replace(r"\W+", " ", regex=True).str.strip() for c in ("news", "study"))]
    drop = pd.Series(False, index=d.index)
    for split, later in (("train", ["val", "test"]), ("val", ["test"])):
        for k in keys:
            drop |= (d.split == split) & k.isin(set(k[d.split.isin(later)]))
    print("dropped because they share a paper or sentence with a later split:", drop.sum())
    d.attrs["dropped"] = int(drop.sum())
    return d[~drop].reset_index(drop=True)


def words(text: str) -> set:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def overlap(news: str, study: str) -> float:
    a, b = words(news), words(study)
    return len(a & b) / max(1, len(a | b))


def similarity(d: pd.DataFrame, embed) -> np.ndarray:
    def vectors(texts: list) -> np.ndarray:
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        rows = np.concatenate([embed([texts[i] for i in order[k:k + 32]]) for k in range(0, len(texts), 32)])
        return rows[np.argsort(order)]
    a, b = vectors(d.news.tolist()), vectors(d.study.tolist())
    return (a * b).sum(1) / np.linalg.norm(a, axis=1).clip(1e-9) / np.linalg.norm(b, axis=1).clip(1e-9)


def judge(d: pd.DataFrame, x: np.ndarray, split: str) -> dict:
    """Correlation with people's scores, and the average squared error after fitting a line on the training pairs."""
    fit, use = (d.split == "train") & d.people, (d.split == split) & d.people
    line = np.polyfit(x[fit], d.final_score[fit], 1)
    return {"r": round(float(np.corrcoef(x[use], d.final_score[use])[0, 1]), 3), "mse": round(float(np.mean((np.polyval(line, x[use]) - d.final_score[use]) ** 2)), 3), "pairs": int(use.sum())}


def interval(groups: np.ndarray, value) -> list:
    """95% range, resampling whole papers, because pairs from one paper are alike."""
    index = [np.flatnonzero(groups == g) for g in np.unique(groups)]
    runs = [value(np.concatenate([index[i] for i in rng.integers(0, len(index), len(index))])) for _ in range(2000)]
    return [round(float(v), 3) for v in np.percentile(runs, [2.5, 97.5])]


def make_scale(d: pd.DataFrame, x: np.ndarray) -> dict:
    """From similarity to the 1-5 scale: the average score of the training pairs in each step."""
    train = d.split == "train"
    step = pd.cut(pd.Series(x[train]).clip(0, 1), np.linspace(0, 1, 11), labels=False, include_lowest=True).to_numpy()
    means = np.maximum.accumulate([d.final_score[train].to_numpy()[step == k].mean() for k in range(10)])
    return {"similarity": [round(.05 + .1 * k, 2) for k in range(10)] + [1.0], "score": [round(float(m), 2) for m in means] + [5.0]}


def readers(d: pd.DataFrame) -> dict:
    """How far apart are two readers who score the same pair?"""
    rows = d[d.people].copy()
    rows["all"] = rows.scores.map(ast.literal_eval)
    rows = rows[rows["all"].map(len) > 1]
    gaps = np.array([np.bincount([int(abs(a - b)) for a, b in combinations(s, 2)], minlength=5) / (len(s) * (len(s) - 1) / 2) for s in rows["all"]])
    papers = rows.DOI.to_numpy()
    return {
        "pairs": len(rows),
        "share_by_points_apart": [round(float(v), 3) for v in gaps.mean(0)],
        "range_by_points_apart": [interval(papers, lambda i, k=k: gaps[i, k].mean()) for k in range(5)],
        "share_2_or_more_apart": round(float(gaps[:, 2:].sum(1).mean()), 3),
        "range_2_or_more_apart": interval(papers, lambda i: gaps[i, 2:].sum(1).mean()),
    }


if __name__ == "__main__":
    d = load()
    small = StaticModel.from_pretrained("minishlab/potion-base-8M")
    x = {
        "word overlap": np.array([overlap(a, b) for a, b in zip(d.news, d.study)]),
        "small embedding (potion-base-8M)": similarity(d, small.encode),
        "embedding (all-MiniLM-L6-v2), no training": similarity(d, hype.embed),
    }
    dev = {name: judge(d, v, "val") for name, v in x.items()}
    best = max(dev, key=lambda name: dev[name]["r"])
    print("dev:", json.dumps(dev, indent=1), "\nchosen on dev:", best)
    assert best.startswith("embedding")

    test = {name: judge(d, x[name], "test") for name in ("word overlap", best)}
    use = ((d.split == "test") & d.people).to_numpy()
    papers, y = d.DOI[use].to_numpy(), d.final_score[use].to_numpy()
    r = lambda name, i: np.corrcoef(x[name][use][i], y[i])[0, 1]
    for name in test:
        test[name]["r_range"] = interval(papers, lambda i: r(name, i))
    gain = interval(papers, lambda i: r(best, i) - r("word overlap", i))

    scale = make_scale(d, x[best])
    # hype.score reads the scale from the report, so it is written first and the rest is filled in below
    REPORT.write_text(json.dumps({"scale": scale}), encoding="utf-8")
    hype.scale.cache_clear()
    shown = np.interp(x[best][use], scale["similarity"], scale["score"])

    game = []
    for case in json.loads((ROOT / "content/cases.json").read_text(encoding="utf-8"))["cases"]:
        h = case["hype"]
        percents = [hype.score(text, h["source"])["score"] for text in h["headlines"]]
        game.append({"case": case["id"], "percents": percents, "closest": h["closest"], "closest_is_highest": percents[h["closest"]] == max(percents)})

    hype_test = [{"fair": hype.score(fair, study)["score"], "exaggerated": hype.score(big, study)["score"]} for study, fair, big in EXAGGERATION]

    report = {
        "what_it_measures": "How similar the meaning of two texts is, on the 1 to 5 scale people used. Not whether something is true.",
        "data": {
            "source": "SPICED, https://huggingface.co/datasets/copenlu/spiced, MIT. Wright et al., EMNLP 2022, arXiv 2210.13001",
            "pairs": len(d), "pairs_scored_by_people": int(d.people.sum()), "dropped_for_overlap_between_splits": d.attrs["dropped"],
        },
        "model": "all-MiniLM-L6-v2, 8-bit, run with onnxruntime. Used as it is: it is the embedding baseline.",
        "dev": dev,
        "tried_and_dropped_on_dev": "Training the last two layers on SPICED, stopped after 3 of 5 rounds: r 0.67 instead of 0.65 (95% range of the gain -0.01 to 0.05) and a growing error. Adding word overlap: r 0.657. Neither is clearly better. Other embeddings (L12, bge-small, gte-small, mpnet-base): r 0.63 to 0.65. All of them together with word and number overlap: r 0.66 (95% range of the gain -0.005 to 0.032). Their code is not kept.",
        "test": test,
        "test_gain_in_r_over_word_overlap_range": gain,
        "test_mse_of_the_score_shown": round(float(np.mean((shown - y) ** 2)), 3),
        "test_mse_if_we_always_guess_the_average": round(float(np.mean((d.final_score[(d.split == "train") & d.people].mean() - y) ** 2)), 3),
        "scale": scale,
        "game_headlines": game,
        "exaggeration": {
            "note": "Eight study sentences we wrote, each with a fair headline in new words and an exaggerated one that keeps the words of the study. A small check, not a benchmark. An easier first version, where the fair headline copied the study, gave 8 of 8, which mostly showed that copying scores high. The people who scored SPICED were told that a change in certainty can still be the same finding, so the data does not teach exaggeration.",
            "exaggerated_scored_lower": sum(e["exaggerated"] < e["fair"] for e in hype_test), "of": len(hype_test), "percents": hype_test,
        },
        # A result we measured once and dropped; its code is not kept.
        "word_rule_for_exaggeration": {
            "what": "A rule that warns when the headline uses sure words (proves, causes) and the study careful ones (may, linked). Tuned on 100 pairs, tested once on 563 (copenlu/scientific-exaggeration-detection).",
            "test": {"pairs": 563, "really_exaggerated": 122, "warnings": 30, "right_warnings": 13, "accuracy": 0.776, "always_saying_no_accuracy": 0.783, "gain_over_always_no_range": [-0.027, 0.011], "logistic_regression_accuracy": 0.714},
            "decision": "Left out: most of its warnings were wrong.",
        },
        "finding": {
            "question": "Do two people agree on whether a headline matches a study?",
            **readers(d),
            "limits": "About the pairs in SPICED only, which were picked to cover everything from unlike to very alike, so they include many hard ones. The authors removed some unreliable readers and corrected some scores.",
            "why_not_tweets_or_news": "The pairs were picked to fill equal steps of a model's similarity score, with a different model for tweets than for news. The average score of each group is a result of that choice, so it says nothing about whether tweets or news stay closer to studies.",
        },
    }
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("test", "test_gain_in_r_over_word_overlap_range", "test_mse_of_the_score_shown", "test_mse_if_we_always_guess_the_average", "scale", "game_headlines", "exaggeration", "finding")}, indent=1))
