@echo off
echo Installing dependencies for Chat With Docs...
cd backend
pip install -r requirements.txt
if %errorlevel% equ 0 (
    echo.
    echo Dependencies installed successfully!
    echo.
    echo To run the application:
    echo 1. Start the backend: uvicorn main:app --reload
    echo 2. Open your browser to http://localhost:8000
    echo.
) else (
    echo.
    echo Failed to install dependencies.
    echo Please check that you have Python and pip installed correctly.
    echo.
)
pause