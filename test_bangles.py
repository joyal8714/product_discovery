from app.services.tavily_service import search_web
TRUSTED_DOMAINS = ["tanishq.co.in", "bluestone.com", "caratlane.com", "miabytanishq.com", "kalyanjewellers.net", "malabargoldanddiamonds.com", "giva.co"]
results = search_web("buy no stone gold bangles under ₹50,000 for wedding jewelry online shop", include_domains=TRUSTED_DOMAINS)
print(f"Results found: {len(results)}")
for r in results:
    print(r.get("title"))
    print(r.get("content"))
