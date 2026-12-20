import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools.tavily_search import TavilySearchResults

from .state import AgentState

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2
) if os.environ.get("GOOGLE_API_KEY") else None

search_tool = TavilySearchResults(max_results=5, api_key=os.environ.get("TAVILY_API_KEY")) if os.environ.get("TAVILY_API_KEY") else None

def archeologist_search_node(state: AgentState) -> dict:
    print(f"\n[Archeologist Agent]: Hunting for deleted or cached listings for '{state['job_title']}' at '{state['company_name']}'...")

    if not os.environ.get("GOOGLE_API_KEY"):
        raise RuntimeError("Missing GOOGLE_API_KEY. Add it to your .env file before running the app.")
    if not os.environ.get("TAVILY_API_KEY"):
        raise RuntimeError("Missing TAVILY_API_KEY. Add it to your .env file before running the app.")

    search_generation_prompt = f"""
    You are a precise data scraper connector. Generate a single search engine query string to find the job description for a {state['job_title']} at {state['company_name']}.
    Target job boards like Greenhouse, Lever, or LinkedIn caches.

    Rule: Output ONLY the raw query string. Do not include introductory text, explanations, or markdown code blocks.
    """

    ai_search_query = llm.invoke(search_generation_prompt).content.strip()

    ai_search_query = ai_search_query.replace("```", "").replace("`", "")
    print(f"[Archeologist Agent] Cleaned Query: {ai_search_query}")

    results = search_tool.invoke({"query": ai_search_query})
    fragments = [
        f"Source: {item.get('url', '')}\nContent: {item['content']}"
        for item in (results if isinstance(results, list) else [])
        if isinstance(item, dict) and item.get("content")
    ]
    if not fragments:
        raise RuntimeError("No usable search results. Check the search service or try a broader role.")
    return {"raw_search_results": fragments, "next_step": "reconstruct"}
