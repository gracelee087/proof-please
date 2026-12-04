"""Look up who wrote each paper, where it was published and which of our papers it cites. Run once, after fetch_papers.py.

The data comes from OpenAlex (CC0). The result is kept in content/paper_links.json.
"""
import json
import time
import urllib.error
import urllib.request

from store import ROOT

FIELDS = "id,authorships,referenced_works,primary_topic,locations"


def look_up(id: str) -> dict | None:
    name = f"pmcid:{id}" if id.startswith("PMC") else f"doi:10.48550/arxiv.{id}"
    time.sleep(.12)
    try:
        with urllib.request.urlopen(f"https://api.openalex.org/works/{name}?select={FIELDS}", timeout=40) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise


def journal(work: dict) -> str | None:
    """The journal that published it, if OpenAlex knows one. A paper that is only on arXiv has none."""
    for place in work["locations"]:
        source = place["source"] or {}
        if source.get("type") == "journal" and place["version"] == "publishedVersion":
            return source["display_name"]


if __name__ == "__main__":
    ids = [id for case in json.loads((ROOT / "content" / "library.json").read_text(encoding="utf-8"))["papers"].values() for id in case]
    works = {id: w for id in ids if (w := look_up(id))}
    ours = {w["id"]: id for id, w in works.items()}
    links = {id: {"author": w["authorships"][0]["author"]["display_name"] if w["authorships"] else None, "authors": len(w["authorships"]), "journal": journal(w),
                  "topic": (w["primary_topic"] or {}).get("display_name"), "cites": sorted(ours[r] for r in w["referenced_works"] if r in ours and ours[r] != id)}
             for id, w in works.items()}
    (ROOT / "content" / "paper_links.json").write_text(json.dumps(links, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(links), "of", len(ids), "papers found,", sum(len(v["cites"]) for v in links.values()), "citations between them,", sum(bool(v["journal"]) for v in links.values()), "in a journal")
