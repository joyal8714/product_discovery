from app.services.tavily_service import search_web


def web_search_node(state):
    """Build a search query targeting actual product listings from retailers."""
    parts = ["buy"]

    if state.get('stone'):
        parts.append(state['stone'])
    if state.get('metal'):
        parts.append(state['metal'])

    # Add the core product extracted by the LLM instead of the whole paragraph
    parts.append(state.get('core_product', 'jewelry'))

    if state.get('budget'):
        # Only inject budget to the literal search if it's the highly SEO-optimized "under X" string
        if "under " in state['budget'].lower():
            parts.append(state['budget'])
            
    # Do NOT inject occasion (like "for wedding" or "for party") directly into the keyword string
    # because it ruins matches on literal e-commerce category pages (e.g., "Diamond Necklaces").
    # The AI filtration_node already filters by occasion robustly!

    parts.append("jewelry online shop")

    # Only search within trusted jewelry domains for hallucination and domain guardrails
    TRUSTED_DOMAINS = [
        "zales.com", "kay.com", "jared.com", "jamesallen.com", "bluenile.com",
        "brilliantearth.com", "tiffany.com", "cartier.com", "vancleefarpels.com",
        "harrywinston.com", "bulgari.com", "graff.com", "davidyurman.com",
        "mikimoto.com", "chopard.com", "boucheron.com", "gia.edu",
        "morganjewelers.com", "brillianteers.com", "macys.com", "nordstrom.com",
        "helzberg.com", "saksfifthavenue.com",
        "tanishq.co.in", "bluestone.com", "caratlane.com", 
        "miabytanishq.com", "kalyanjewellers.net", "malabargoldanddiamonds.com", "giva.co"
    ]

    query = " ".join(parts)
    results = search_web(query, include_domains=TRUSTED_DOMAINS)
    
    # Do not show native product cards if a comparison table is requested
    show_cards = True
    if any(word in state.get('query', '').lower() for word in ["compare", "vs", "which is cheaper", "value", "difference", "comparisan"]):
        show_cards = False
        
    return {
        "search_results": results,
        "show_cards": show_cards
    }