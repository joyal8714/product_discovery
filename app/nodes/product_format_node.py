from urllib.parse import urlparse


def product_format_node(state):
    results = state.get("search_results") or []
    formatted = []

    for item in results[:5]:
        # Extract domain name as source retailer
        domain = item.get('url', '').split('/')[2] if 'url' in item else 'Unknown'
        
        # Clean and truncate long Tavily scraped content
        raw_snippet = item.get('content', '')[:120].strip() + ("..." if len(item.get('content', '')) > 120 else "")

        formatted_product = {
            "title": item.get("title", "Product"),
            "price": "Visit retailer for price",
            "link": item.get("url"),
            "source": domain,
            "snippet": raw_snippet,
            "image": item.get("image")
        }
        formatted.append(formatted_product)

    return {
        "search_results": formatted
    }