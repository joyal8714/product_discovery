from typing import TypedDict, List, Optional

class ProductDiscoveryState(TypedDict):
    query: str
    image_data: Optional[str]
    core_product: Optional[str]
    budget: Optional[str]
    metal: Optional[str]
    stone: Optional[str]
    occasion: Optional[str]
    needs_clarification: Optional[bool]
    search_results: Optional[List]
    show_cards: Optional[bool]
    response: Optional[str]