# Stage 1: Build the React frontend
FROM node:18-alpine AS build
WORKDIR /app/frontend
# Copy frontend first (.dockerignore excludes node_modules so we don't overwrite)
COPY frontend/ ./
# Install all deps including devDependencies (typescript, vite, etc.) for the build
RUN npm install --include=dev
RUN npm run build

# Stage 2: Build the FastAPI backend
FROM python:3.9-slim
WORKDIR /app
COPY --from=build /app/frontend/dist ./frontend/dist
COPY backend/ /app/backend/
RUN pip install --no-cache-dir -r /app/backend/requirements.txt
EXPOSE 8080
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
