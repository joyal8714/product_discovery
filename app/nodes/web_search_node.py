from app.services.tavily_service import search_web


def web_search_node(state):
    """Build a search query targeting actual product listings from retailers."""
    parts = ["buy"]

    if state.get('stone'):
        parts.append(state['stone'])
    if state.get('metal'):
        parts.append(state['metal'])

    # Add the core product from the user's query
    parts.append(state['query'])

    if state.get('budget'):
        parts.append(f"under {state['budget']}")
    if state.get('occasion'):
        parts.append(f"for {state['occasion']}")

    parts.append("jewelry online shop")

    # Only search within trusted jewelry domains for hallucination and domain guardrails
    TRUSTED_DOMAINS = [
        "zales.com", "kay.com", "jared.com", "jamesallen.com", "bluenile.com",
        "brilliantearth.com", "tiffany.com", "cartier.com", "vancleefarpels.com",
        "harrywinston.com", "bulgari.com", "graff.com", "davidyurman.com",
        "mikimoto.com", "chopard.com", "boucheron.com", "gia.edu",
        "morganjewelers.com", "brillianteers.com", "macys.com", "nordstrom.com",
        "helzberg.com", "saksfifthavenue.com"
    ]

    query = " ".join(parts)
    results = search_web(query, include_domains=TRUSTED_DOMAINS)
    
    # Do not show native product cards if a comparison table is requested
    show_cards = True
    if any(word in query.lower() for word in ["compare", "vs", "which is cheaper", "value"]):
        show_cards = False
        
    return {
        "search_results": results,
        "show_cards": show_cards
    }