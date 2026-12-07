"""The graph is one embedded Relate file: data/proof.rl (PROOF_STORE overrides it, for tests)."""
import os
from pathlib import Path

import relate

ROOT = Path(__file__).resolve().parents[1]
STORE = Path(os.environ.get("PROOF_STORE", ROOT / "data" / "proof.rl"))


def connect(read_only: bool = False):
    return relate.connect(str(STORE), read_only=read_only)


def run(conn, cypher: str, **params) -> list[dict]:
    return conn.execute(cypher, params).fetchall()
