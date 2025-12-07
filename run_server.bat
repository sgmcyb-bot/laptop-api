@echo off
echo Starting Laptop API Server...
echo.
echo Attempting to start with 'py' launcher...
py -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
if %errorlevel% neq 0 (
    echo.
    echo 'py' command failed. Attempting to start with 'python'...
    python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
)

if %errorlevel% neq 0 (
    echo.
    echo Error: Could not start the server. Please ensure Python is installed and added to PATH.
    echo You may need to run: pip install -r requirements.txt
)
pause
