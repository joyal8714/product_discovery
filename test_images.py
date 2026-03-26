from app.services.tavily_service import search_web
TRUSTED_DOMAINS = ["tanishq.co.in", "bluestone.com", "caratlane.com", "miabytanishq.com", "kalyanjewellers.net", "malabargoldanddiamonds.com", "giva.co"]
results = search_web("buy diamond gold ring under 50000 INR for wedding jewelry online shop", include_domains=TRUSTED_DOMAINS)
for r in results:
    print(r.get("title"), "\nImage:", r.get("image"))
