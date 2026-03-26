import json
from app.services.llm_service import generate_response_raw

def filtration_node(state):
    """Filters search results based on user preferences and budget."""
    results = state.get("search_results") or []
    if not results:
        return {"search_results": []}
        
    # If this is a comparison query (show_cards is False), do NOT filter anything out!
    if state.get("show_cards") is False:
        return {"search_results": results}
        
    budget = state.get("budget", "Not specified")
    metal = state.get("metal", "Not specified")
    stone = state.get("stone", "Not specified")
    occasion = state.get("occasion", "Not specified")

    
    prompt = f"""You are a strict jewelry shopping filter.
The user's constraints are:
- Budget: {budget}
- Metal: {metal}
- Stone: {stone}
- Occasion: {occasion}

Below is a list of search results. Filter OUT any results that:
1. Violate the user's budget constraint. Pay close attention to currency! 
   - If the user's budget includes '$' or 'USD', compare directly with USD prices in the snippets.
   - If the user's budget includes 'Rupees', 'INR', '₹', or doesn't specify currency, assume it is INR.
   - IF the price of an item is MISSING, UNCLEAR, or NOT LISTED in the snippet text, DO NOT filter it out! Give it the benefit of the doubt and assume it fits the budget!
   - If the user's budget includes 'Rupees', 'INR', '₹', or doesn't specify currency, assume it is INR. Mentally convert INR to USD ($1 USD ≈ 83 INR) before comparing against USD prices in the snippets (e.g., 50,000 INR is roughly $600 USD).
   Note the budget constraint type! If it says "under X", exclude prices greater than X. If it says "above X", exclude prices LESS than X.
   CRITICAL RANGE RULE: If a search result mentions a category price range (e.g., "Rs. 20,000 to Rs. 2,50,000"), DO NOT filter it out if the MINIMUM price satisfies the user's "under X" budget! Only exclude it if the ENTIRE range fails the criteria.
2. Are clearly the wrong metal (e.g., they want silver but the item is gold).
3. Are clearly the wrong stone.
   
DO NOT filter out items just because they seem "untraditional" for the occasion (e.g. if they want a silver emerald wedding ring, don't filter it out for being a "fashion ring").

Return ONLY a JSON list of the INDICES of the items that PASS the filter (0-indexed).
Example: [0, 2, 4]
If none pass, return [].
Do not return any other text.

Search Results:
"""
    for i, r in enumerate(results):
        prompt += f"\n[{i}] Title: {r.get('title')}\nSnippet: {r.get('content')}\n"
        
    try:
        response = generate_response_raw(prompt)
        # Parse response
        clean = response.strip()
        if clean.startswith("```"):
            clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        valid_indices = json.loads(clean)
        
        if not isinstance(valid_indices, list):
            valid_indices = []
            
        filtered_results = [results[i] for i in valid_indices if isinstance(i, int) and 0 <= i < len(results)]
    except Exception as e:
        # If parsing fails, fall back to returning everything to preserve flow
        filtered_results = results
        
    return {"search_results": filtered_results}
