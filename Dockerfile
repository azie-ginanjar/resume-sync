# ============================================================
# Stage 1: Build the React/Vite frontend
# ============================================================
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

# Install dependencies first for layer caching
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci

# Copy source and build the static bundle
COPY frontend/ .
RUN npm run build

# ============================================================
# Stage 2: Production Python image
# ============================================================
FROM python:3.12-slim AS production

WORKDIR /app

# Install system dependencies required by WeasyPrint
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libharfbuzz0b \
    libffi-dev \
    libcairo2 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the backend application source
COPY backend/src ./src

# Copy the compiled frontend bundle from Stage 1 to be served by FastAPI
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Expose the application port
EXPOSE 8000

# Run the FastAPI app via Uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
