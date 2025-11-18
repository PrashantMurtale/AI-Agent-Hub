import os
from typing import List
import google.generativeai as genai
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np


class TaskAgent:
    """
    Uses Gemini for:
    - summarization
    - email drafting
    - project plan generation

    Falls back to TF-IDF if Gemini not available.
    """

    def __init__(self, use_gemini: bool = True):
        self.use_gemini = use_gemini and bool(os.getenv("GEMINI_API_KEY"))
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

        if self.use_gemini:
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            self.model = genai.GenerativeModel(self.model_name)

    def _tfidf_summary(self, text: str, max_sentences: int = 3) -> str:
        """Fallback summarization when Gemini is disabled."""
        sentences = [
            s.strip() for s in text.replace("\n", " ").split(".") if s.strip()
        ]

        if len(sentences) <= max_sentences:
            return ". ".join(sentences)

        vec = TfidfVectorizer(stop_words="english").fit_transform(sentences)
        scores = np.asarray(vec.sum(axis=1)).ravel()
        idx = scores.argsort()[::-1][:max_sentences]
        chosen = [sentences[i] for i in sorted(idx)]
        return ". ".join(chosen)

    def summarize(self, text: str, max_tokens: int = 300) -> str:
        """Summarize with Gemini."""
        if not text:
            return "No content provided."

        if not self.use_gemini:
            return self._tfidf_summary(text)

        prompt = f"""
Summarize the following text into a clean, factual paragraph or bullet points.
Limit to ~{max_tokens} tokens.
CONTENT:
{text}
"""

        try:
            resp = self.model.generate_content(prompt)
            return resp.text.strip()
        except Exception:
            return self._tfidf_summary(text)

    def email(self, subject: str, bullets: List[str]) -> str:
        """Gemini email generator."""
        if not self.use_gemini:
            body = "\n".join(f"- {b}" for b in bullets)
            return f"Subject: {subject}\n\n{body}"

        prompt = f"Write a short email with subject '{subject}', covering these points: {bullets}"

        try:
            resp = self.model.generate_content(prompt)
            return resp.text.strip()
        except Exception:
            return f"Subject: {subject}\n" + "\n".join(f"- {b}" for b in bullets)

    def project_plan(self, goal: str, steps: List[str]) -> str:
        """Gemini project planner."""
        if not self.use_gemini:
            numbered = "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps))
            return f"Project Goal: {goal}\n\n{numbered}"

        prompt = (
            f"Create a concise project plan to achieve: {goal}. "
            f"Include the following steps: {steps}"
        )

        try:
            resp = self.model.generate_content(prompt)
            return resp.text.strip()
        except Exception:
            numbered = "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps))
            return f"Project Goal: {goal}\n\n{numbered}"
