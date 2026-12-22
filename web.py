"""Competitor research tool (Tavily)."""
import os
from langchain_core.tools import tool
from tavily import TavilyClient
from schemas import Hit, SearchResult

@tool
def search_competitors(query: str) -> str:
    """Search the public web about competing logistics companies (e.g. DHL, Aramex).
    Never put internal company or customer data in the query."""
    if not query.strip():
        return SearchResult(error="Empty query").model_dump_json()
    try:
        res = TavilyClient(api_key=os.environ["TAVILY_API_KEY"]).search(query, max_results=4)
        hits = [Hit(source=h["url"], text=h["content"][:600]) for h in res.get("results", [])]
    except Exception as e:
        return SearchResult(error=f"Web search failed ({type(e).__name__})").model_dump_json()
    return SearchResult(results=hits, error=None if hits else "No results").model_dump_json()
