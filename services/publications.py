from services.calendar_pl import get_today
import json
from datetime import timedelta
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
import re
from html import unescape

# Crossref wyszukuje publikacje przede wszystkim na podstawie angielskich metadanych.
CATEGORY_QUERIES = {
    "Psychologia": "psychology",
    "Filozofia": "philosophy",
    "Biologia": "biology",
    "Medycyna": "medicine",
    "Astronomia": "astronomy",
    "Technologia": "technology",
    "Sztuczna inteligencja": "artificial intelligence",
    "Historia": "history",
    "Sztuka": "art",
    "Literatura": "literature",
    "Kultura": "culture",
    "Nauki społeczne": "social sciences",
    "Ekologia": "ecology",
    "Fizyka": "physics",
    "Matematyka": "mathematics",
}


def get_latest_publications(category, limit=3):
    today = get_today()
    start = today - timedelta(days=180)

    # Ograniczamy wyniki do artykułów z ostatnich 180 dni.
    params = {
        "query": CATEGORY_QUERIES[category],
        "rows": limit,
        "filter": (
            f"type:journal-article,from-pub-date:{start.isoformat()},"
            f"until-pub-date:{today.isoformat()}"
        ),
    }

    request = Request(
        "https://api.crossref.org/works?" + urlencode(params),
        headers={"User-Agent": "MyTulpa/0.1", "Accept": "application/json"},
    )

    with urlopen(request, timeout=15) as response:
        data = json.load(response)

    materials = []
    seen = set()

    for item in data["message"]["items"]:
        doi = item.get("DOI")
        titles = item.get("title") or []
        if not doi or not titles or not titles[0].strip() or doi.lower() in seen:
            continue

        seen.add(doi.lower())
        journals = item.get("container-title") or []
        materials.append({
            "category": category,
            "title": titles[0],
            "description": "Publikacja z ostatnich 180 dni.",
            "source": journals[0] if journals else "Crossref",
            "url": "https://doi.org/" + quote(doi, safe="/"),
            "abstract": unescape(
                re.sub(r"<[^>]+>", " ", item.get("abstract") or "")
            ).strip(),
        })

    return materials
