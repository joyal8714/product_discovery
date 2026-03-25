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
Return ONLY a JSON object with these keys: "budget", "metal", "stone", "occasion".
If a preference is not mentioned or not visible, set its value to null.

Based on the image, guess the metal (e.g., gold, silver, platinum, rose gold) and the stone (e.g., diamond, emerald, ruby, sapphire) if applicable.

User query: "{query}"

Return ONLY the JSON object, no other text."""
        try:
            extraction = generate_vision_extraction(extraction_prompt, image_data)
        except Exception:
            extraction = "{}"
    else:
        extraction_prompt = f"""You are a jewelry shopping assistant. Extract the following preferences from the user's query.
Return ONLY a JSON object with these keys: "budget", "metal", "stone", "occasion".
If a preference is not mentioned, set its value to null.

Examples:
- "gold ring under 50000" → {{"budget": "50000", "metal": "gold", "stone": null, "occasion": null}}
- "diamond necklace for wedding" → {{"budget": null, "metal": null, "stone": "diamond", "occasion": "wedding"}}
- "I want to buy a necklace" → {{"budget": null, "metal": null, "stone": null, "occasion": null}}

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
        extracted = {"budget": None, "metal": None, "stone": None, "occasion": None}

    # Merge: prioritize newly extracted values, fallback to existing state values
    budget = extracted.get("budget") if extracted.get("budget") else state.get("budget")
    metal = extracted.get("metal") if extracted.get("metal") else state.get("metal")
    stone = extracted.get("stone") if extracted.get("stone") else state.get("stone")
    occasion = extracted.get("occasion") if extracted.get("occasion") else state.get("occasion")

    # Check what's still missing
    missing = []
    if not budget:
        missing.append("budget range (e.g., under ₹50,000)")
    if not metal:
        missing.append("preferred metal (e.g., gold, silver, platinum)")
    if not stone:
        missing.append("stone preference (e.g., diamond, emerald, or no stone)")
    if not occasion:
        missing.append("occasion (e.g., wedding, daily wear, gift)")

    update = {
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
            f"Detect the language of the user's query and translate the following message into that exact same language.\n"
            f"Return ONLY the translated message, with no extra commentary.\n\n"
            f"Message to translate:\n{english_msg}"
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