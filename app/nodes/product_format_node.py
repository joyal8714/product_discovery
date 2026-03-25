from urllib.parse import urlparse


def product_format_node(state):
    results = state.get("search_results") or []
    formatted = []

    for item in results[:5]:
        # Extract domain name as source retailer
        domain = urlparse(item.get("url", "")).netloc.replace("www.", "")
        formatted.append({
            "title": item.get("title", "Unknown Product"),
            "price": "Visit retailer for price",
            "link": item.get("url", ""),
            "source": domain,
            "snippet": item.get("content", ""),
            "image": item.get("image", ""),
        })

    return {
        "search_results": formatted
    }