from app.services.llm_service import generate_response_raw

def router_node(state):
    # This node passes state through but resets the show_cards flag
    """Node that passes state through — routing is handled by conditional edges."""
    return {"show_cards": False}


def route_decision(state):
    """Routing function for conditional edges."""
    if state.get("needs_clarification"):
        return "clarify"

    query = state["query"]
    
    # Fast zero-shot multilingual intent classification via LLM
    prompt = f"""Analyze the following user query and classify its intent into one of these EXACT categories:
    - "GUARDRAIL": If asking about styling, outfits, shipping, returns, or warranty.
    - "COMPARE": If asking to compare products, prices, materials, or which is better/cheaper.
    - "SHOP": If expressing intent to buy, browse, find, or search for jewelry (even implicitly).
    - "GENERAL": Any other non-shopping conversation (e.g., who is the president, what is the capital).
    
    Respond with ONLY ONE WORD from the 4 categories above. Do not include punctuation.
    User Query: "{query}"
    """
    
    try:
        intent = generate_response_raw(prompt).strip().upper()
    except Exception:
        intent = "GENERAL"
        
    if "GUARDRAIL" in intent:
        return "response"
    elif "COMPARE" in intent:
        # A new comparison request should search the web for new comparison data
        return "search"
    elif "SHOP" in intent:
        return "clarify"
    
    # Fallback to response for general queries
    return "response"