# Stage 1: Build React frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

# Stage 2: Python backend runtime
FROM python:3.12-slim
WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

# Place built frontend where main.py expects it
# main.py resolves: __file__(=/app/app/main.py) + ../.. = / → /frontend/dist
COPY --from=frontend-builder /build/dist /frontend/dist

RUN mkdir -p data

EXPOSE 8000

# Seed default NP user, then start server
CMD ["sh", "-c", "python seed.py && python seed_demo.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
