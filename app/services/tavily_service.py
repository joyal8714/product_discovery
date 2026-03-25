from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def search_web(query, include_domains=None):
    kwargs = {
        "query": query,
        "search_depth": "advanced",
        "max_results": 5,
        "include_images": True,
        "include_answer": False,
    }
    if include_domains:
        kwargs["include_domains"] = include_domains

    response = client.search(**kwargs)

    # Attach image to first result if available
    results = response.get("results", [])
    images = response.get("images", [])

    # Try to pair images with results
    for i, result in enumerate(results):
        if i < len(images):
            result["image"] = images[i]

    return results