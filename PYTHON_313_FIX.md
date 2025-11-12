# Python 3.13 Installation Fix

## The Problem

You're using Python 3.13, and `pydantic-core` (required by Pydantic 2.5.3) needs Rust to compile. This is a common issue on Windows with newer Python versions.

## ✅ Quick Solution (Recommended)

Use the updated requirements file I created for you:

```bash
pip install -r requirements-windows.txt
```

This uses newer versions of packages that have pre-built wheels for Python 3.13 on Windows.

## Alternative Solutions

### Option 1: Use Minimal Requirements (Fastest)

Install only what's needed to run the API:

```bash
pip install -r requirements-minimal.txt
```

This skips testing and code quality tools, but gets you running quickly.

### Option 2: Install Rust (If you want exact versions)

If you need the exact versions in `requirements.txt`:

1. **Install Rust:**
   - Download from: https://rustup.rs/
   - Or use: https://win.rustup.rs/x86_64
   - Run the installer and follow prompts
   - Restart your terminal

2. **Then install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

### Option 3: Downgrade Python (Not Recommended)

Use Python 3.11 or 3.12 instead:

```bash
# Create new venv with Python 3.11
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 🚀 Recommended Steps

Just run these commands:

```bash
# Update pip first
python -m pip install --upgrade pip

# Install using the Windows-compatible requirements
pip install -r requirements-windows.txt

# Verify installation
python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
python -c "import pydantic; print('Pydantic:', pydantic.__version__)"

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

## What Changed?

The `requirements-windows.txt` file uses:
- **Pydantic 2.10.3** instead of 2.5.3 (has pre-built wheels for Python 3.13)
- **FastAPI 0.115.0** instead of 0.109.0 (compatible with newer Pydantic)
- Updated versions of other packages for Python 3.13 compatibility

All functionality remains the same - just newer, compatible versions!

## Verify It Works

After installation:

```bash
# Check alembic is installed
alembic --version

# Check FastAPI is installed
python -c "from app.main import app; print('✅ Backend imports successful!')"

# Start the server
uvicorn app.main:app --reload
```

Then open: **http://localhost:8000/docs**

## Still Having Issues?

If `psycopg2-binary` fails to install:

```bash
# Skip it temporarily
pip install fastapi uvicorn sqlalchemy alembic pydantic pydantic-settings httpx python-dotenv boto3

# Try psycopg2-binary separately
pip install psycopg2-binary --only-binary :all:
```

You can run the API without PostgreSQL temporarily - the `/api/templates/themes` endpoint works without a database!
