from duckduckgo_search import DDGS
import logging

class SearchService:
    def __init__(self):
        self.ddgs = DDGS()

    def search_career_resources(self, query: str) -> str:
        """
        Performs a web search to get context for the exploration endpoint.
        """
        try:
            # Search for trends and learning paths
            results = self.ddgs.text(f"{query} career learning path trends 2025", max_results=3)
            context = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
            return context
        except Exception as e:
            logging.error(f"Search failed: {e}")
            return "No specific web results available. Use general knowledge."