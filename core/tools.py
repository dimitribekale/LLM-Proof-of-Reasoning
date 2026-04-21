import requests

_HEADERS = {"User-Agent": "PoR-Research-Bot/1.0 (academic research; contact: research@example.com)"}
_WIKI_SEARCH  = "https://en.wikipedia.org/w/api.php"
_WIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary"

def web_search(query, max_results=3):
    try:
        r = requests.get(_WIKI_SEARCH, timeout=15, headers=_HEADERS, params={
            "action": "query", "list": "search", "srsearch": query,
            "format": "json", "srlimit": max_results,
        })
        hits = r.json()["query"]["search"]
        if not hits:
            return "[search unavailable]"

        snippets = []
        for hit in hits[:max_results]:
            title = hit["title"]
            s = requests.get(f"{_WIKI_SUMMARY}/{requests.utils.quote(title)}",
                             timeout=10, headers=_HEADERS)
            if s.ok:
                data = s.json()
                snippets.append(f"{data['title']}: {data.get('extract', '')[:400]}")
        return "\n\n".join(snippets) if snippets else "[search unavailable]"
    except Exception as e:
        return f"[search unavailable: {e}]"
