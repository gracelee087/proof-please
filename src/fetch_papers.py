"""Collect titles and abstracts for the paper search in the game. Run once; the result is kept in content/papers.json.

robots and brain: arXiv. breath: PubMed Central, only papers with a CC BY licence.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from html import unescape

from store import ROOT

ARXIV = {  # words that must all be in the abstract, and how many papers
    "robots": [(("AI agents", "labor automation"), 10), (("large language models", "labor market"), 40), (("generative AI", "productivity", "experiment"), 30),
    (("AI", "automation", "jobs"), 40), (("AI", "occupations", "exposure"), 30), (("AI", "radiologists"), 20), (("robots", "workers"), 20), (("AI tutor", "students"), 20)],
    "brain": [(("cognitive load during essay writing",), 1), (("cognitive debt",), 15), (("ChatGPT", "critical thinking"), 30), (("ChatGPT", "learning outcomes"), 25), (("generative AI", "cognitive offloading"), 25), (("ChatGPT", "essay", "students"), 20),
              (("generative AI", "learning", "randomized"), 25), (("Your Brain on ChatGPT",), 10), (("AI", "overreliance", "students"), 15)],
}
PMC = ['"breath-holding"[Title] AND COVID-19[Title]', "COVID-19[Title] AND (breathing[Title] OR breath[Title])", "COVID-19[Title] AND misinformation[Title]", "COVID-19[Title] AND (cough[Title] OR smell[Title])"]
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def get(url: str, **query) -> str:
    time.sleep(3.5)  # arXiv asks for a pause between requests
    request = urllib.request.Request(f"{url}?{urllib.parse.urlencode(query)}", headers={"User-Agent": "paper-lookup/1.0"})
    for wait in (20, 60, 0):  # connections sometimes drop
        try:
            return urllib.request.urlopen(request, timeout=60).read().decode("utf-8")
        except OSError:
            if not wait:
                raise
            time.sleep(wait)


def pick(xml: str, tag: str) -> str:
    found = re.search(rf"(?s)<{tag}[ >].*?</{tag}>", xml)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", found.group(0)))).strip() if found else ""


if __name__ == "__main__":
    papers = {}
    for shelf, words, limit in ((shelf, *search) for shelf, searches in ARXIV.items() for search in searches):
        feed = get("https://export.arxiv.org/api/query", search_query=" AND ".join(f'abs:"{w}"' for w in words), max_results=limit)
        for e in feed.split("<entry>")[1:]:
            id = re.sub(r"v\d+$", "", pick(e, "id").split("/abs/")[1])
            papers.setdefault(id, {"id": id, "shelf": shelf, "year": int(pick(e, "published")[:4]), "title": pick(e, "title"), "abstract": pick(e, "summary")})
    for term in PMC:
        ids = json.loads(get(EUTILS + "esearch.fcgi", db="pmc", term=f'({term}) AND "cc by license"[filter] NOT vaccination[Title]', retmode="json", retmax=25, sort="relevance"))["esearchresult"]["idlist"]
        for e in get(EUTILS + "efetch.fcgi", db="pmc", id=",".join(ids), retmode="xml").split("<article ")[1:]:
            id, abstract = "PMC" + re.search(r'pub-id-type="pmc(?:id|aid)?">(?:PMC)?(\d+)', e).group(1), pick(e, "abstract")
            if abstract and "creativecommons.org/licenses/by/4.0" in e:
                papers[id] = {"id": id, "shelf": "breath", "year": int(pick(e, "year")), "title": pick(e, "article-title"), "abstract": abstract}
    (ROOT / "content" / "papers.json").write_text(json.dumps(list(papers.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(papers), "papers saved")
