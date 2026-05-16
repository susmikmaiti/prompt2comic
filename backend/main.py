from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# Import AI pipeline
from story import get_story
from prompts import get_prompts
from sd_generate import generate_all_images
from merge import merge_images_grid

import os
import json

app = FastAPI()
app.mount("/generated", StaticFiles(directory="comic_panels"), name="generated")
# --------------------------
# Enable CORS (needed for frontend)
# --------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# --------------------------
# Serve STATIC FILES (frontend)
# --------------------------
# Map: http://localhost:8000/static/*  →  frontend/*
app.mount(
    "/static",
    StaticFiles(directory="../frontend"),
    name="static"
)

# --------------------------
# Landing Page Route
# --------------------------
@app.get("/", response_class=HTMLResponse)
async def landing():
    landing_path = "../frontend/landingPage.html"
    return FileResponse(landing_path)

# --------------------------
# Chat Page Route
# --------------------------
@app.get("/chat", response_class=HTMLResponse)
async def chat():
    index_path = "../frontend/index.html"
    return FileResponse(index_path)

# --------------------------
# AI Endpoint — entire pipeline
# --------------------------
@app.post("/generate")
async def generate(data: dict):
    user_prompt = data["prompt"]

    # 1. Generate story JSON
    story = get_story(user_prompt)

    # 2. Convert story → image prompts
    prompts = get_prompts(story)

    # 3. Generate 6 SD images
    panel_paths = generate_all_images(prompts)

    # 4. Merge into final comic page (THIS MUST RUN)
    final_path = merge_images_grid(
        panel_paths,
        story,
        output_dir="comic_panels",
        output_file="comic_page.png"
    )

    # final_path will be something like: "comic_panels/comic_page.png"
    file_name = final_path.split("/")[-1]  # comic_page.png

    # 5. Return metadata + accessible URL
    return {
        "story": story,
        "prompts": prompts,
        "comic_url": f"/generated/{file_name}"
    }
