@echo off
echo ========================================
echo Wedding Card Generator - Backend Setup
echo ========================================
echo.

echo Step 1: Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

echo Step 2: Running database migrations...
alembic upgrade head
if %errorlevel% neq 0 (
    echo ERROR: Database migration failed
    echo Make sure PostgreSQL is running and .env is configured correctly
    pause
    exit /b 1
)
echo Database migrations completed!
echo.

echo Step 3: Seeding template data (optional)...
python -m app.seed_templates
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Starting the server...
echo You can access Swagger UI at: http://localhost:8000/docs
echo.
uvicorn app.main:app --reload
