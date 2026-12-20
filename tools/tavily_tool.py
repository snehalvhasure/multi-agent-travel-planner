from tavily import TavilyClient
import os
from dotenv import load_dotenv
load_dotenv()

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
def tavily_search(query):
    """Search the web and return the top 5 results as plain text."""
    try:
        response = client.search(query=query, max_results=5) # query = user question
    except Exception:
        return "Hotel search failed. Please try again later."

    results = []
    
    # i = will take index and r = will take the result
    for i, r in enumerate(response["results"], 1):
        title = r.get("title", "Unknown")
        url = r.get("url", "Unknown")
        snippet = r.get("content", "Unknown").strip()

        if len(snippet) > 300:
            snippet = snippet[ : 300]

        results.append(f"{i}. title: {title}\nURL: {url}\nSnippet: {snippet}\n")
        return "\n\n".join(results)