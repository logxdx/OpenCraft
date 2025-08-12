#!/bin/bash
cd "$(dirname "$0")" || exit

# =======================================
# Create venv if not exists
# =======================================
if [ ! -d "backend/venv" ]; then
    echo "Creating Python virtual environment..."
    uv venv backend/venv
fi

# Activate venv
source backend/venv/bin/activate

# =======================================
# Install backend dependencies
# =======================================
if [ -f "backend/requirements.txt" ]; then
    echo "Installing backend dependencies..."
    uv pip install --upgrade pip
    uv pip install -r backend/requirements.txt
fi

# =======================================
# Install frontend dependencies
# =======================================
if [ -f "frontend/package.json" ]; then
    echo "Installing frontend dependencies..."
    (cd frontend && npm install)
fi

# =======================================
# Start backend in new terminal
# =======================================
cd backend || exit
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    osascript -e 'tell app "Terminal" to do script "cd \"'"$(pwd)"'\" && source venv/bin/activate && uvicorn app:app --host 0.0.0.0 --port 3000 --reload"'
else
    # Linux
    gnome-terminal -- bash -c "cd \"$(pwd)\" && source venv/bin/activate && uvicorn app:app --host 0.0.0.0 --port 3000 --reload; exec bash"
fi

# =======================================
# Start frontend in new terminal
# =======================================
cd ../frontend || exit
if [[ "$OSTYPE" == "darwin"* ]]; then
    osascript -e 'tell app "Terminal" to do script "cd \"'"$(pwd)"'\" && npm start"'
else
    gnome-terminal -- bash -c "cd \"$(pwd)\" && npm run dev; exec bash"
fi
