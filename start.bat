@echo off
echo ╔══════════════════════════════════════╗
echo ║      HU Generator - Iniciando...     ║
echo ╚══════════════════════════════════════╝

echo.
echo [1/2] Iniciando backend (FastAPI)...
cd backend
start cmd /k "python -m pip install -r requirements.txt -q && python -m uvicorn main:app --reload --port 8000"

echo.
echo [2/2] Iniciando frontend (React)...
cd ../frontend
start cmd /k "npm install && npm run dev"

echo.
echo Abre http://localhost:5173 en tu navegador
pause
