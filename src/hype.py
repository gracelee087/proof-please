"""Text to meaning: the embedding model for the graph's vector indexes (studies, articles, chunks, passages, search words).

The model is all-MiniLM-L6-v2 (Apache 2.0), kept in content/ so that it runs offline. It compares meaning; it does not know what is true.
"""
from functools import cache

import numpy as np

from store import ROOT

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

