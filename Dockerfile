FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy the uv binary
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies explicitly to avoid setuptools/build issues
# We use --system to install into the container's python environment
RUN uv pip install --system \
    "fastapi[standard]>=0.128.0" \
    "sqlalchemy>=2.0.0" \
    "python-multipart>=0.0.6" \
    "bcrypt>=5.0.0" \
    "itsdangerous>=2.2.0"

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]