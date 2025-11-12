# Troubleshooting Guide

## Your Current Issue: "alembic: command not found"

This means `alembic` isn't installed in your virtual environment yet.

### ✅ Quick Fix:

```bash
# Make sure you're in the backend folder with venv activated
pip install alembic

# Or install everything at once
pip install -r requirements.txt
```

After this, `alembic upgrade head` should work!

---

## Common Setup Issues

### 1. Dependencies Won't Install

**Symptom:** `pip install -r requirements.txt` fails

**Solutions:**

a) **If psycopg2-binary fails:**
```bash
# Try installing without binary
pip install psycopg2

# Or skip it for now and install others
pip install fastapi uvicorn sqlalchemy alembic pydantic pydantic-settings boto3
```

b) **If you get "metadata-generation-failed":**
```bash
# Update pip first
python -m pip install --upgrade pip

# Then try again
pip install -r requirements.txt
```

c) **If you need Visual C++ Build Tools:**
- Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- Or use pre-built wheels: `pip install --only-binary :all: psycopg2-binary`

### 2. Virtual Environment Issues

**Symptom:** Commands not found even after pip install

**Solution:**
```bash
# Deactivate and reactivate
deactivate
venv\Scripts\activate

# Verify you're in venv (you should see (venv) in prompt)
where python
# Should show: C:\...\backend\venv\Scripts\python.exe
```

### 3. Database Connection Errors

**Symptom:** `sqlalchemy.exc.OperationalError` or "could not connect to server"

**Checklist:**
- [ ] PostgreSQL is running (check pgAdmin)
- [ ] Database `wedding_cards` exists
- [ ] Password in `.env` is correct
- [ ] Port is 5432 (default)
- [ ] Host is localhost

**Test connection:**
```bash
# In pgAdmin, run this query:
SELECT version();
```

**Fix .env file:**
```env
# Format: postgresql://username:password@host:port/database
DATABASE_URL=postgresql://postgres:root@localhost:5432/wedding_cards
```

### 4. Alembic Migration Errors

**Symptom:** `alembic upgrade head` fails

**Solutions:**

a) **If "alembic: command not found":**
```bash
pip install alembic
```

b) **If "Can't locate revision identified by 'head'":**
```bash
# Check alembic versions
alembic current

# If empty, initialize:
alembic stamp head
```

c) **If "Target database is not up to date":**
```bash
# Reset and rerun
alembic downgrade base
alembic upgrade head
```

d) **If tables already exist:**
```bash
# Stamp current state
alembic stamp head
```

### 5. Port Already in Use

**Symptom:** `Address already in use` when starting uvicorn

**Solutions:**

a) **Use different port:**
```bash
uvicorn app.main:app --reload --port 8001
```

b) **Find and kill process using port 8000:**
```bash
# Find process
netstat -ano | findstr :8000

# Kill it (replace PID with actual number)
taskkill /PID <PID> /F
```

### 6. Import Errors

**Symptom:** `ModuleNotFoundError: No module named 'app'`

**Solution:**
```bash
# Make sure you're in the backend folder
cd backend

# Run from backend folder
uvicorn app.main:app --reload
```

### 7. AWS S3 Upload Errors

**Symptom:** File upload fails with AWS error

**Solutions:**

a) **For testing without S3:**
- Comment out S3 upload in `storage_service.py`
- Or use mock URLs

b) **To fix S3 credentials:**
```env
# In .env file
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
AWS_BUCKET_NAME=your_bucket_name
AWS_REGION=ap-southeast-1
```

c) **Test AWS credentials:**
```bash
python -c "import boto3; print(boto3.client('s3').list_buckets())"
```

---

## Verification Checklist

Before starting the server, verify:

- [ ] Virtual environment is activated `(venv)`
- [ ] Dependencies installed: `pip list | findstr fastapi`
- [ ] PostgreSQL is running (check pgAdmin)
- [ ] Database exists: `wedding_cards`
- [ ] `.env` file configured
- [ ] Migrations run: `alembic upgrade head`

---

## Quick Diagnostic Commands

```bash
# Check Python version
python --version

# Check if in virtual environment
where python

# Check installed packages
pip list

# Check if FastAPI is installed
python -c "import fastapi; print(fastapi.__version__)"

# Check if database connection works
python -c "from app.database import engine; print(engine.url)"

# Check if alembic is installed
alembic --version

# Test database connection
python -c "from app.database import SessionLocal; db = SessionLocal(); print('Connected!')"
```

---

## Still Not Working?

### Minimal Test Setup

Try this minimal approach:

1. **Install only essentials:**
```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic pydantic pydantic-settings
```

2. **Skip migrations for now:**
```bash
# Just start the server
uvicorn app.main:app --reload
```

3. **Test basic endpoints:**
```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl http://localhost:8000/api/templates/themes
```

The themes endpoint should work without database!

---

## Get More Help

If you're still stuck, provide:

1. **Error message** (full text)
2. **Python version:** `python --version`
3. **Pip list:** `pip list`
4. **Environment:** `where python`
5. **Database status:** Can you connect in pgAdmin?

This helps diagnose the exact issue!
