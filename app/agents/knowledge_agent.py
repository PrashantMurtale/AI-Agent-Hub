from typing import List, Tuple
import os
import glob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeAgent:
    """
    Loads .txt files from data/docs and performs semantic search
    using TF-IDF + cosine similarity.
    """

    def __init__(self, docs_path: str = "data/docs"):
        self.docs_path = docs_path
        os.makedirs(self.docs_path, exist_ok=True)

        self.doc_ids: List[str] = []
        self.texts: List[str] = []
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = None

        self._load()

    def _load(self):
        """Loads and indexes all text documents."""
        self.doc_ids, self.texts = [], []

        for p in glob.glob(os.path.join(self.docs_path, "*.txt")):
            self.doc_ids.append(os.path.basename(p))
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                self.texts.append(f.read())

        if self.texts:
            self.matrix = self.vectorizer.fit_transform(self.texts)

    def ingest_text(self, doc_id: str, content: str) -> int:
        """Add a new txt document to the knowledge base."""
        path = os.path.join(self.docs_path, f"{doc_id}.txt")

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        self._load()
        return len(content.split())

    def answer(self, query: str) -> Tuple[str, List[str]]:
        """Returns (best_snippet, sources)."""
        if not self.texts:
            return ("No documents indexed.", [])

        qv = self.vectorizer.transform([query])
        sims = cosine_similarity(qv, self.matrix).ravel()
        idx = sims.argsort()[::-1][:2]

        sources = [self.doc_ids[i] for i in idx]

        best_text = self.texts[idx[0]]
        sentences = [
            s.strip() for s in best_text.split("\n") if s.strip()
        ]
        snippet = " ".join(sentences[:3]) if sentences else best_text[:400]

        return snippet, sources
