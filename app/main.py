import os
import httpx
import base64
from urllib.parse import unquote
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from app.graph import app_graph

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=frontend_dir, html=True), name="static")


@app.get("/")
def home():
    return RedirectResponse(url="/static/index.html")


@app.get("/proxy-image")
async def proxy_image(url: str):
    """Proxy external product images to bypass CDN hotlinking restrictions."""
    import logging
    logger = logging.getLogger("uvicorn.error")
    
    # Build the origin domain from the image URL for a convincing Referer
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
    except Exception:
        origin = "https://www.google.com"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Referer": origin + "/",
        "Origin": origin,
        "Sec-Ch-Ua": '"Not_A Brand";v="8", "Chromium";v="120"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Sec-Fetch-Dest": "image",
        "Sec-Fetch-Mode": "no-cors",
        "Sec-Fetch-Site": "same-origin",
        "Connection": "keep-alive",
    }
    
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0, verify=False) as client:
            # First attempt: pretend to be same-site
            resp = await client.get(url, headers=headers)
            logger.info(f"Proxy image fetch: {url[:80]}... -> Status: {resp.status_code}, Size: {len(resp.content)} bytes")
            
            if resp.status_code == 200 and len(resp.content) > 100:
                content_type = resp.headers.get("content-type", "image/jpeg")
                return Response(
                    content=resp.content, 
                    media_type=content_type,
                    headers={"Cache-Control": "public, max-age=86400"}
                )
            
            # Second attempt: try with minimal headers (some CDNs are stricter with too many headers)
            if resp.status_code == 403:
                logger.info(f"Retrying with minimal headers for: {url[:80]}")
                resp2 = await client.get(url, headers={
                    "User-Agent": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
                    "Accept": "*/*",
                })
                if resp2.status_code == 200 and len(resp2.content) > 100:
                    content_type = resp2.headers.get("content-type", "image/jpeg")
                    return Response(
                        content=resp2.content,
                        media_type=content_type,
                        headers={"Cache-Control": "public, max-age=86400"}
                    )
                logger.warning(f"Retry also failed: Status {resp2.status_code} for {url[:80]}")
    except Exception as e:
        logger.error(f"Proxy image error: {e} for {url[:80]}")
    
    # Return a transparent 1x1 pixel as fallback
    pixel = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVQI12NgAAIABQABNjN9GQAAAAlwSFlzAAAWJQAAFiUBSVIk8AAAABl0RVh0U29mdHdhcmUAcGFpbnQubmV0IDQuMC4xNkREMV4AAAANSURBVBhXY2BgYPgPAAEEAQBBuMl/AAAAAElFTkSuQmCC")
    return Response(content=pixel, media_type="image/png")


class ChatRequest(BaseModel):
    query: str
    image_data: str | None = None

@app.post("/chat")
async def chat(request: ChatRequest, thread_id: str = "default_thread"):
    config = {"configurable": {"thread_id": thread_id}}
    result = app_graph.invoke({
        "query": request.query,
        "image_data": request.image_data
    }, config=config)

    return result