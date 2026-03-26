import json
from app.services.llm_service import generate_response_raw, generate_vision_extraction


def clarification_node(state):
    query = state["query"]
    image_data = state.get("image_data")
    already_asked = state.get("needs_clarification", False)

    # Use LLM to extract preferences from the user's query
    if image_data:
        extraction_prompt = f"""You are a jewelry shopping assistant. The user uploaded an image.
Analyze the image AND the query to extract the following preferences.
Return ONLY a JSON object with these keys: "core_product", "budget", "metal", "stone", "occasion".
If a preference is not mentioned or not visible, set its value to null.

CRITICAL RULE FOR BUDGET: If the user provides a budget number without a currency (e.g., $, ₹, USD, INR), you MUST set "budget" to null.
CRITICAL RULE FOR CORE PRODUCT: Extract the exact type of jewelry (e.g., "ring", "necklace", "bangles", "earrings", "bracelet"). Correct any spelling mistakes (e.g., "bankels" -> "bangles").

Based on the image, guess the metal (e.g., gold, silver, platinum, rose gold) and the stone (e.g., diamond, emerald, ruby, sapphire) if applicable.

User query: "{query}"

Return ONLY the JSON object, no other text."""
        try:
            extraction = generate_vision_extraction(extraction_prompt, image_data)
        except Exception:
            extraction = "{}"
    else:
        extraction_prompt = f"""You are a jewelry shopping assistant. Extract the following preferences from the user's query.
Return ONLY a JSON object with these keys: "core_product", "budget", "metal", "stone", "occasion".
If a preference is not mentioned, set its value to null.

CRITICAL RULE FOR BUDGET: If the user provides a budget number but NEVER specifies the currency (like $, ₹, USD, INR, Rupees), you MUST set "budget" to null so we can ask them for it explicitly.
CRITICAL RULE FOR CORE PRODUCT: Extract the exact type of jewelry (e.g., "ring", "necklace", "bangles", "earrings"). 
CRITICAL RULE FOR TYPOS: Aggressively and automatically correct ALL spelling mistakes in any field (e.g., "bankels" -> "bangles", "stome" -> "stone", "dimond" -> "diamond", "neckless" -> "necklace").

Examples:
- "gold ring under 50000" → {{"core_product": "ring", "budget": null, "metal": "gold", "stone": null, "occasion": null}}
- "gold ring under 50000 inr" → {{"core_product": "ring", "budget": "under 50000 INR", "metal": "gold", "stone": null, "occasion": null}}
- "diamond necklace above $500 for wedding" → {{"core_product": "necklace", "budget": "above $500", "metal": null, "stone": "diamond", "occasion": "wedding"}}
- "I want to buy a necklace" → {{"core_product": "necklace", "budget": null, "metal": null, "stone": null, "occasion": null}}

User query: "{query}"

Return ONLY the JSON object, no other text."""
        try:
            extraction = generate_response_raw(extraction_prompt)
        except Exception:
            extraction = "{}"

    try:
        # Parse the JSON from LLM response
        clean = extraction.strip()
        if clean.startswith("```"):
            clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        extracted = json.loads(clean)
    except (json.JSONDecodeError, Exception):
        extracted = {"core_product": None, "budget": None, "metal": None, "stone": None, "occasion": None}

    # Identify if the user is starting a search for a completely new product type
    new_product_requested = extracted.get("core_product") and state.get("core_product") and extracted.get("core_product") != state.get("core_product")

    # Merge: prioritize newly extracted values, fallback to existing state values (unless starting a new product search)
    core_product = extracted.get("core_product") if extracted.get("core_product") else state.get("core_product", "jewelry")
    budget = extracted.get("budget") if extracted.get("budget") else (None if new_product_requested else state.get("budget"))
    metal = extracted.get("metal") if extracted.get("metal") else (None if new_product_requested else state.get("metal"))
    stone = extracted.get("stone") if extracted.get("stone") else (None if new_product_requested else state.get("stone"))
    occasion = extracted.get("occasion") if extracted.get("occasion") else (None if new_product_requested else state.get("occasion"))

    # If the user started a new product search, force a re-clarification by resetting already_asked
    already_asked = False if new_product_requested else state.get("needs_clarification", False)

    # Check what's still missing
    missing = []
    if not budget:
        missing.append("budget range AND currency (e.g., under $500 or ₹50,000)")
    if not metal:
        missing.append("preferred metal (e.g., gold, silver, platinum)")
    if not stone:
        missing.append("stone preference (e.g., diamond, emerald, or no stone)")
    if not occasion:
        missing.append("occasion (e.g., wedding, daily wear, gift)")

    update = {
        "core_product": core_product,
        "budget": budget,
        "metal": metal,
        "stone": stone,
        "occasion": occasion,
    }

    if missing and not already_asked:
        # Build a friendly clarification response in English
        missing_str = "\n".join(f"  • {m}" for m in missing)
        english_msg = (
            f"I'd love to help you find the perfect piece! "
            f"To give you the best results, could you share a few more details?\n\n"
            f"{missing_str}\n\n"
            f"Feel free to share as much or as little as you'd like, "
            f"and I'll find the best options for you! 💎"
        )
        
        # Auto-detect language and translate
        translation_prompt = (
            f"You are a helpful jewelry shopping assistant.\n"
            f"The user wrote this query: '{query}'\n\n"
            f"Detect the spoken language of the user's query (e.g., English, Spanish, French, Hindi).\n"
            f"CRITICAL: Do not guess the language based on currencies (like INR) or locations. Base it ONLY on the words actually written.\n"
            f"If the text is written in English (even if it contains 'INR' or 'Rupees'), you MUST reply with the exact English message below, with NO translation.\n"
            f"If and ONLY if the text is clearly written in a non-English language, translate the message below into that language.\n"
            f"Return ONLY the final message, with no extra commentary.\n\n"
            f"Message:\n{english_msg}"
        )
        try:
            localized_msg = generate_response_raw(translation_prompt)
        except Exception:
            localized_msg = english_msg

        update["needs_clarification"] = True
        update["response"] = localized_msg
    else:
        update["needs_clarification"] = False

    return update