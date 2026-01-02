# LucasHudsn Digital Blog

A retro-futuristic, digital/lofi blog application built with FastAPI and SQLite. Features a custom "Digital" design system with CRT effects, scanlines, and a consistent Lime Green aesthetic.

## Features

### 🎨 Digital/Lofi Aesthetic
- **Visuals**: CRT monitor effects, scanlines, screen flicker, and text glow.
- **Theme**: Consistent Lime Green (`#32cd32`) on Black (`#0d0d0d`).
- **Typography**: Monospace fonts (`Courier New`) for that authentic terminal feel.
- **Responsive**: Fully responsive grid layout that works on desktop and mobile.

### 🛠 Backend Functionality
- **FastAPI**: High-performance async python framework.
- **SQLite Database**: Self-contained, file-based database.
- **Authentication**: Simple session-based admin login.
- **CRUD Operations**: Create, Read, Update, and Delete blog posts.
- **Image Management**: Upload and manage images for your posts.

## Tech Stack

- **Python 3.11+**
- **FastAPI**
- **SQLAlchemy**
- **Jinja2 Templates**
- **Docker & Docker Compose**
- **UV** (Python package manager)

## Quick Start (Docker)

The easiest way to run the blog is using Docker.

1.  **Build and Run**:
    ```bash
    docker-compose up --build
    ```

2.  **Access the Application**:
    -   **Homepage**: [http://localhost:8000](http://localhost:8000)
    -   **Admin Dashboard**: [http://localhost:8000/admin/dashboard](http://localhost:8000/admin/dashboard)

3.  **Admin Credentials**:
    -   **Username**: `admin`
    -   **Password**: `admin`

## Development Setup (Manual)

If you prefer running without Docker:

1.  **Install `uv`** (if not installed):
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **Install Dependencies**:
    ```bash
    uv sync
    ```

3.  **Run Server**:
    ```bash
    uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    ```

## Project Structure

```
/app
├── main.py              # Application entry point and routes
├── database.py          # Database models and connection logic
├── templates/           # HTML templates (Jinja2)
│   ├── index.html       # Homepage
│   ├── post.html        # Single post view
│   └── admin/           # Admin dashboard templates
├── static/
│   └── digital-theme.css # Core styles (CRT effects, layout)
├── uploads/             # Directory for user-uploaded images
├── blog.db              # SQLite database file
├── Dockerfile           # Docker build instructions
└── docker-compose.yml   # Docker services configuration
```

## Customization

-   **Theme Colors**: Edit `static/digital-theme.css` variables (e.g., `--primary`, `--bg-dark`).
-   **Secret Key**: Change `lucashudsn-blog-secret-key` in `main.py` for production use.
-   **Database**: The app defaults to SQLite (`blog.db`). To use PostgreSQL, update `database.py`.

## License

MIT
