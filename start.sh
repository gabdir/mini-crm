#!/bin/bash

set -e

echo "Starting Mini CRM Application..."
echo ""

if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.example .env
fi

if [ ! -d "venv" ]; then
    echo "Creating virtual environment with Python 3.13..."
    python3.13 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install --upgrade pip -q
    pip install -q -r requirements.txt
fi

echo "Starting PostgreSQL database..."
docker-compose up -d

echo "Waiting for database to be ready..."
sleep 5

until docker-compose exec -T db pg_isready -U crm_user > /dev/null 2>&1; do
    echo "   Waiting for PostgreSQL..."
    sleep 2
done

echo "Database is ready!"

echo "Applying database migrations..."
alembic upgrade head

echo ""
echo "Starting FastAPI server..."
echo "Server will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo "Press CTRL+C to stop"
echo ""

python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

