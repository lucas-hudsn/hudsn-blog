from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

# Mount the static directory to serve CSS
app.mount("/static", StaticFiles(directory="static"), name="static")

# Point to the templates folder
templates = Jinja2Templates(directory="templates")

# Mock data (In a real app, this comes from a database)
posts = [
    {"title": "COMING SOON", "date": "Dec 31, 2025", "excerpt": "New Blog in 2026!!!!"},
    ]
@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "posts": posts})
