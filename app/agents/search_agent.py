import os
import requests
from typing import List


class SearchAgent:
    """
    Search Agent:
    - Mock mode (default)
    - Google Custom Search (CSE) when enabled
    """

    def __init__(self):
        self.mock = os.getenv("ENABLE_MOCK_SEARCH", "1") == "1"
        self.key = os.getenv("GOOGLE_CSE_KEY")
        self.cx = os.getenv("GOOGLE_CSE_CX")
        self.timeout = float(os.getenv("SEARCH_TIMEOUT", "6"))

    def _mock_results(self, query: str) -> List[str]:
        """Fallback results when search API disabled."""
        return [
            f"{query} — Efficiency and multimodal AI updates released.",
            f"{query} — Developer tools improved for better workflow.",
            f"{query} — Safety, retrieval and reasoning advancements announced.",
        ]

    def _google_cse(self, query: str) -> List[str]:
        """Google Custom Search API integration."""
        if not (self.key and self.cx):
            return self._mock_results(query)

        url = "https://www.googleapis.com/customsearch/v1"
        params = {"key": self.key, "cx": self.cx, "q": query, "num": 5}

        try:
            r = requests.get(url, params=params, timeout=self.timeout)
            r.raise_for_status()
            items = r.json().get("items", [])
            return [f"{it.get('title')}: {it.get('link')}" for it in items]

        except Exception:
            return self._mock_results(query)

    def search(self, query: str) -> List[str]:
        """Main entrypoint."""
        if self.mock:
            return self._mock_results(query)
        return self._google_cse(query)
