from app.services.tavily_service import search_web
import json

TRUSTED_DOMAINS = ["tanishq.co.in", "bluestone.com", "caratlane.com", "miabytanishq.com", "kalyanjewellers.net", "malabargoldanddiamonds.com", "giva.co"]
results = search_web("buy diamond gold ring jewelry online shop", include_domains=TRUSTED_DOMAINS)

for i, r in enumerate(results):
    print(f"\n--- Result {i} ---")
    print(f"Title: {r.get('title')}")
    print(f"URL: {r.get('url')}")
    print(f"Image (paired): {r.get('image')}")
    # Check for images array from result itself
    print(f"Images array: {r.get('images')}")
