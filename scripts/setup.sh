#!/bin/bash
set -e

echo "=== Trading News Analyzer - Setup ==="

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "Docker not found. Please install Docker."
    exit 1
fi

# Check Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "Docker Compose not found. Please install Docker Compose."
    exit 1
fi

# Copy .env if not exists
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "Generated secret key..."
fi

echo "Building and starting services..."
docker compose up --build -d

echo ""
echo "=== Services Starting ==="
echo "Frontend: http://localhost:3000"
echo "Backend API: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Waiting for services..."
sleep 10

echo "=== Setup Complete ==="
echo "Open http://localhost:3000 in your browser"
