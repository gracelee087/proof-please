"""The Match Meter: how close is the meaning of a headline to the meaning of a study?

It compares meaning. It does not know what is true, and it misses exaggeration.
The model is all-MiniLM-L6-v2 (Apache 2.0), kept in content/ so that it runs offline.
src/train_hype.py checks it against people's scores and writes the scale.
"""
import json
from functools import cache

import numpy as np

from store import ROOT

LABELS = ["Completely different", "Mostly different", "Somewhat similar", "Mostly the same", "Completely the same"]


@cache
def model():
    import onnxruntime
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(ROOT / "content/hype_tokenizer.json"))
    tokenizer.enable_truncation(128)
    tokenizer.enable_padding()
    return tokenizer, onnxruntime.InferenceSession(str(ROOT / "content/hype_model.onnx"), providers=["CPUExecutionProvider"])


def embed(texts: list[str]) -> np.ndarray:
    tokenizer, session = model()
    rows = tokenizer.encode_batch(texts)
    ids, mask = (np.array([getattr(r, k) for r in rows], dtype=np.int64) for k in ("ids", "attention_mask"))
    words = session.run(None, {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)})[0]
    mean = (words * mask[..., None]).sum(1)
    return mean / np.linalg.norm(mean, axis=1, keepdims=True)


@cache
def scale() -> dict:
    return json.loads((ROOT / "content/hype_report.json").read_text(encoding="utf-8"))["scale"]


def score(news: str, study: str) -> dict:
    """{"score": 0 to 100, where 100 = same meaning, "percent": the same number (web/game.js reads it), "label": one of LABELS}"""
    a, b = embed([news, study])
    points = round(float(np.interp(a @ b, scale()["similarity"], scale()["score"])), 1)
    percent = round((points - 1) * 25)
    return {"score": percent, "percent": percent, "label": LABELS[int(points - 0.5)]}
