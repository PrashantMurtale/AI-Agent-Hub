import os
from typing import Dict, List
from .agents.search_agent import SearchAgent
from .agents.knowledge_agent import KnowledgeAgent
from .agents.task_agent import TaskAgent


class Orchestrator:
    """
    The main router responsible for:
    - Determining intent
    - Calling the right agent(s)
    - Combining responses
    """

    def __init__(self):
        self.search = SearchAgent()
        self.knowledge = KnowledgeAgent(docs_path="data/docs")
        self.task = TaskAgent(use_gemini=(os.getenv("USE_GEMINI", "1") == "1"))

    def _detect_intent(self, query: str) -> str:
        """
        Basic rule-based intent detection.
        """
        q = query.lower()

        if any(k in q for k in ["search", "news", "latest", "google", "find", "web"]):
            return "search"

        if any(k in q for k in ["document", "kb", "knowledge", "pdf", "note"]):
            return "knowledge"

        return "task"

    def handle_query(self, query: str) -> Dict:
        """
        Main execution flow:
        1. Detect intent
        2. Call appropriate agent
        3. Summarize with Gemini
        """
        intent = self._detect_intent(query)
        sources: List[str] = []
        text: str = ""

        if intent == "search":
            sources = self.search.search(query)
            text = "\n".join(sources)

        elif intent == "knowledge":
            text, sources = self.knowledge.answer(query)

        else:
            text = query  # direct task

        answer = (
            self.task.summarize(text) if text else "No content available."
        )

        return {"intent": intent, "sources": sources, "answer": answer}
