import json
from app.nodes.filtration_node import filtration_node

test_state = {
    "search_results": [
        {"title": "18k Gold Ring", "content": "Price: $2,000. Beautiful diamond ring."},
        {"title": "Platinum Necklace", "content": "Price: $500. Elegant design."}
    ],
    "budget": "$50000",
    "metal": "gold",
    "stone": "no stone",
    "occasion": "engagement"
}

print("Running filtration...")
import logging
logging.basicConfig(level=logging.DEBUG)

res = filtration_node(test_state)
print("Result:")
print(res)
