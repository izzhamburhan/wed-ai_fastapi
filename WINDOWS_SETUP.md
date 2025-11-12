# Windows Setup Guide (Without Docker)

You're on the right track! Here's how to get everything running on Windows with your local PostgreSQL.

## Current Status
✅ Virtual environment activated (venv)  
✅ PostgreSQL running (pgAdmin open)  
❌ Dependencies not installed yet  

## Step-by-Step Setup

### 1. Install All Dependencies

In your terminal (with venv activated), run:

```bash
pip install -r requirements.txt
```

This will install:
- FastAPI & Uvicorn (web server)
- SQLAlchemy & psycopg2 (database)
- Alembic (migrations)
- Pydantic (validation)
- Boto3 (AWS S3)
- And more...

**Note:** If `psycopg2-binary` fails to install, that's okay for now - we can fix it later.

### 2. Verify Alembic is Installed

After installation, check:

```bash
alembic --version
```

You should see something like: `alembic 1.13.1`

### 3. Configure Database Connection

Make sure your `.env` file has the correct PostgreSQL connection:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/wedding_cards
```

Replace `your_password` with your actual PostgreSQL password.

### 4. Create Database (if needed)

In pgAdmin or psql, create the database:

```sql
CREATE DATABASE wedding_cards;
```

Or from command line:

```bash
createdb wedding_cards
```

### 5. Run Database Migrations

Now this should work:

```bash
alembic upgrade head
```

This creates all the tables (wedding_cards, rsvp_responses, guest_wishes, etc.)

### 6. (Optional) Seed Template Data

```bash
python -m app.seed_templates
```

### 7. Start the Server

```bash
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Application startup complete.
```

### 8. Open Swagger UI

Go to your browser:

**http://localhost:8000/docs**

🎉 You should see all your API endpoints!

---

## Quick Setup Script

Or just run this batch file:

```bash
setup_and_run.bat
```

It does all the steps above automatically!

---

## Common Issues & Solutions

### Issue: "psycopg2-binary failed to install"

**Solution:** Install Visual C++ Build Tools or use this alternative:

```bash
pip install psycopg2-binary --only-binary :all:
```

Or install PostgreSQL development libraries.

### Issue: "alembic: command not found" (after pip install)

**Solution:** Your venv might not be activated properly. Try:

```bash
deactivate
venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: "Database connection failed"

**Solutions:**
1. Check PostgreSQL is running (you can see it in pgAdmin)
2. Verify password in `.env` file
3. Make sure database `wedding_cards` exists
4. Check if port 5432 is correct

### Issue: "Port 8000 already in use"

**Solution:** Use a different port:

```bash
uvicorn app.main:app --reload --port 8001
```

Then access: http://localhost:8001/docs

---

## Verify Everything Works

### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

Should return: `{"status":"healthy"}`

### Test 2: Get Themes

```bash
curl http://localhost:8000/api/templates/themes
```

Should return a list of 5 themes.

### Test 3: Create a Wedding Card

In Swagger UI (http://localhost:8000/docs):

1. Find `POST /api/cards/generate`
2. Click "Try it out"
3. Use this JSON:

```json
{
  "groom_name": "Ahmad",
  "bride_name": "Siti",
  "wedding_date": "2025-12-25T14:00:00Z",
  "wedding_time": "14:00",
  "venue": "Grand Ballroom",
  "location": "Kuala Lumpur",
  "theme": "elegant",
  "enable_rsvp": true,
  "enable_countdown": true,
  "enable_wishes": true
}
```

4. Click "Execute"
5. You should get a `card_id` and `shareable_url` back!

---

## What You'll See in Swagger

All your endpoints organized by category:

- **cards** - Create, read, update, delete wedding cards
- **upload** - Upload background and couple images
- **rsvp** - Submit and view RSVP responses
- **wishes** - Submit and view guest wishes
- **templates** - Get backgrounds and themes

Each endpoint shows:
- Request body schema
- Response schema
- Try it out button (interactive testing)
- Example values

---

## Next Steps After Setup

1. Test all endpoints in Swagger UI
2. Check database tables in pgAdmin
3. Try uploading an image (needs AWS S3 configured)
4. Export RSVP data as CSV
5. Move to frontend development

---

## Need Help?

If you're still stuck, share:
1. The exact error message
2. Your Python version: `python --version`
3. Your PostgreSQL version (from pgAdmin)
4. Contents of your `.env` file (hide passwords!)
