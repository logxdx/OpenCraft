@echo off
cd /d "%~dp0"

REM =======================================
REM Create venv if not exists
REM =======================================
if not exist backend\venv (
    echo Creating Python virtual environment...
    uv venv backend\venv
)

REM Activate venv
call backend\venv\Scripts\activate

REM =======================================
REM Install backend dependencies
REM =======================================
if exist backend\requirements.txt (
    echo Installing backend dependencies...
    uv pip install --upgrade pip
    uv pip install -r backend\requirements.txt
)

REM =======================================
REM Install frontend dependencies
REM =======================================
if exist frontend\package.json (
    echo Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

REM =======================================
REM Start backend in new terminal
REM =======================================
cd backend
start cmd /k "call venv\Scripts\activate && uvicorn app:app --host 0.0.0.0 --port 3000 --reload"

REM =======================================
REM Start frontend in new terminal
REM =======================================
cd ../frontend
start cmd /k "npm run dev"

REM Keep main window open
pause
