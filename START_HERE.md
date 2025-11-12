# 🚀 Start Here - Quick Setup

## ✅ What You've Done So Far

1. ✅ Created virtual environment
2. ✅ Installed dependencies
3. ✅ Fixed `.env` file (CORS_ORIGINS format)

## 🎯 Next Steps

### Option 1: Use the Startup Script (Easiest)

Just run this in your terminal (with venv activated):

```bash
python start.py
```

This will:
- Check your .env file
- Check dependencies
- Run database migrations
- Start the server
- Open Swagger UI at http://localhost:8000/docs

### Option 2: Manual Steps

If you prefer to do it step by step:

```bash
# 1. Make sure you're in the backend folder with venv activated
cd backend
venv\Scripts\activate

# 2. Run migrations
alembic upgrade head

# 3. Start server
uvicorn app.main:app --reload
```

## 🌐 Access Your API

Once the server starts, open your browser:

- **Swagger UI (Interactive API Docs):** http://localhost:8000/docs
- **ReDoc (Alternative Docs):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

## 🎨 Test Your First Endpoint

In Swagger UI:

1. Find **GET /api/templates/themes**
2. Click "Try it out"
3. Click "Execute"
4. You should see 5 color themes! 🎉

This endpoint works without a database, so it's perfect for testing.

## 📝 Create Your First Wedding Card

In Swagger UI:

1. Find **POST /api/cards/generate**
2. Click "Try it out"
3. Paste this JSON:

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
5. You'll get back a `card_id` and `shareable_url`!

## ❓ Troubleshooting

### "alembic: command not found"

Your venv might not be activated. Try:

```bash
# Activate venv
venv\Scripts\activate

# You should see (venv) in your prompt
```

### Database connection error

Make sure:
1. PostgreSQL is running (check pgAdmin)
2. Database `wedding_cards` exists
3. `.env` has correct DATABASE_URL

Create database if needed:
```sql
CREATE DATABASE wedding_cards;
```

### Port 8000 already in use

Use a different port:
```bash
uvicorn app.main:app --reload --port 8001
```

Then access: http://localhost:8001/docs

## 📚 What's Next?

After the API is running:

1. ✅ Test all endpoints in Swagger UI
2. ✅ Create a wedding card
3. ✅ Submit an RSVP
4. ✅ Add a guest wish
5. ✅ Export RSVP data as CSV
6. 🎨 Move to frontend development

## 🆘 Need Help?

Check these files:
- `WINDOWS_SETUP.md` - Detailed Windows setup
- `PYTHON_313_FIX.md` - Python 3.13 specific issues
- `TROUBLESHOOTING.md` - Common problems and solutions
- `API_ENDPOINTS.md` - Complete API documentation

---

## 🎉 You're Almost There!

Just run:

```bash
python start.py
```

And open: **http://localhost:8000/docs**

Enjoy! 🚀
