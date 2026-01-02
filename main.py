import os
import uuid
import bcrypt
from datetime import datetime
from typing import List

from fastapi import FastAPI, Request, Depends, Form, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session

from database import BlogPost, create_tables, get_db, Image

# --- Application Setup ---
app = FastAPI(title="LucasHudsn Digital Blog")

# Security: In production, use a strong, env-based secret key
app.add_middleware(SessionMiddleware, secret_key="lucashudsn-blog-secret-key")

# Static & Media Files
app.mount("/static", StaticFiles(directory="static"), name="static")
if not os.path.exists("uploads"):
    os.makedirs("uploads")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Templates
templates = Jinja2Templates(directory="templates")

# Custom Filters
def nl2br(text):
    if not text: return ""
    return text.replace("\n", "<br>")
templates.env.filters["nl2br"] = nl2br

# Database Init
create_tables()


# --- Authentication Helpers ---
def check_auth(request: Request):
    """Verify if user is logged in via session."""
    return request.session.get("user") == "admin"


# --- Public Routes ---

@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request, db: Session = Depends(get_db)):
    """Homepage: List all blog posts."""
    posts = db.query(BlogPost).order_by(BlogPost.created_at.desc()).all()
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "posts": posts,
        "is_admin": check_auth(request)
    })

@app.get("/post/{post_id}", response_class=HTMLResponse)
async def read_post(request: Request, post_id: int, db: Session = Depends(get_db)):
    """Single post detail view."""
    post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return templates.TemplateResponse("post.html", {
        "request": request, 
        "post": post,
        "is_admin": check_auth(request)
    })


# --- Admin Auth Routes ---

@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    if check_auth(request):
        return RedirectResponse(url="/admin/dashboard", status_code=303)
    return templates.TemplateResponse("admin/login.html", {"request": request})

@app.post("/admin/login")
async def admin_login(request: Request, username: str = Form(...), password: str = Form(...)):
    # Simple hardcoded auth for demo (as requested originally)
    # In production: Verify against AdminUser in DB with bcrypt
    if username == "admin" and password == "admin":
        request.session["user"] = "admin"
        return RedirectResponse(url="/admin/dashboard", status_code=303)
    return templates.TemplateResponse("admin/login.html", {
        "request": request, 
        "error": "Access Denied: Invalid Credentials"
    })

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


# --- Admin Dashboard Routes ---

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    if not check_auth(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})

@app.get("/admin/posts", response_class=HTMLResponse)
async def admin_posts(request: Request, db: Session = Depends(get_db)):
    if not check_auth(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    posts = db.query(BlogPost).order_by(BlogPost.created_at.desc()).all()
    return templates.TemplateResponse("admin/posts.html", {
        "request": request, 
        "posts": posts
    })

@app.get("/admin/images", response_class=HTMLResponse)
async def admin_images(request: Request, db: Session = Depends(get_db)):
    if not check_auth(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    images = db.query(Image).order_by(Image.uploaded_at.desc()).all()
    return templates.TemplateResponse("admin/images.html", {
        "request": request, 
        "images": images
    })


# --- Admin Actions (Create, Update, Delete) ---

@app.post("/admin/create-post")
async def create_post(
    request: Request,
    title: str = Form(...),
    excerpt: str = Form(...),
    content: str = Form(""),
    db: Session = Depends(get_db)
):
    if not check_auth(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    new_post = BlogPost(
        title=title.strip(),
        excerpt=excerpt.strip(),
        content=content.strip(),
        date=datetime.now().strftime("%B %d, %Y")
    )
    db.add(new_post)
    db.commit()
    return RedirectResponse(url="/admin/posts", status_code=303)

@app.get("/admin/delete-post/{post_id}")
async def delete_post(request: Request, post_id: int, db: Session = Depends(get_db)):
    if not check_auth(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    
    post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if post:
        db.delete(post)
        db.commit()
    return RedirectResponse(url="/admin/posts", status_code=303)

@app.post("/admin/upload-image")
async def upload_image(
    request: Request,
    image: UploadFile = File(...),
    title: str = Form(None),
    db: Session = Depends(get_db)
):
    if not check_auth(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    file_ext = image.filename.split(".")[-1] if "." in image.filename else "jpg"
    unique_filename = f"{uuid.uuid4()}.{file_ext}"
    file_path = f"uploads/{unique_filename}"
    
    with open(file_path, "wb") as buffer:
        buffer.write(await image.read())
    
    db_image = Image(
        filename=unique_filename,
        filepath=file_path,
        original_filename=image.filename
    )
    db.add(db_image)
    db.commit()
    
    return RedirectResponse(url="/admin/images", status_code=303)


# --- JSON API (For JS Fetching if needed) ---

@app.get("/api/posts")
async def api_posts(db: Session = Depends(get_db)):
    posts = db.query(BlogPost).order_by(BlogPost.created_at.desc()).all()
    return [p.to_dict() for p in posts]
