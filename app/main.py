import os
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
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