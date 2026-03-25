import json
from app.services.llm_service import generate_response, generate_response_raw


def response_node(state):
    products = state.get("search_results") or []

    if products:
        # Format products as structured text for the LLM to present
        product_text = ""
        for i, p in enumerate(products, 1):
            product_text += f"\nProduct {i}:\n"
            product_text += f"  Title: {p.get('title', 'Unknown')}\n"
            product_text += f"  Retailer: {p.get('source', 'Unknown')}\n"
            product_text += f"  Price: {p.get('price', 'Check retailer')}\n"
            product_text += f"  Link: {p.get('link', 'N/A')}\n"
            product_text += f"  Description: {p.get('snippet', 'No description')}\n"

        response = generate_response(
            query=state["query"],
            products=product_text
        )
    else:
        # General query (not product search) — no search results
        response = generate_response(
            query=state["query"],
            products="None"
        )

    return {
        "response": response
    }