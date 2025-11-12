# How to Start the Backend Server and View Swagger UI

## Step 1: Install Dependencies

First, you need to install Python dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Or if you're using a virtual environment (recommended):

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

## Step 2: Setup Database

Make sure PostgreSQL is running, then run migrations:

```bash
alembic upgrade head
```

## Step 3: (Optional) Seed Template Data

```bash
python -m app.seed_templates
```

## Step 4: Start the Server

```bash
uvicorn app.main:app --reload
```

You should see output like:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## Step 5: Open Swagger UI

Open your browser and go to:

**http://localhost:8000/docs**

## What You'll See in Swagger UI

You'll see all your API endpoints organized by tags:

### 📋 Cards
- POST `/api/cards/generate` - Create a new wedding card
- GET `/api/cards/{card_id}` - Get a wedding card
- PUT `/api/cards/{card_id}` - Update a wedding card
- DELETE `/api/cards/{card_id}` - Delete a wedding card
- GET `/api/cards/{card_id}/schedules` - Get event schedules

### 📤 Upload
- POST `/api/upload/background` - Upload background image
- POST `/api/upload/couple-image` - Upload couple image

### ✉️ RSVP
- POST `/api/rsvp` - Submit RSVP
- GET `/api/rsvp/{card_id}` - Get RSVP responses
- GET `/api/rsvp/{card_id}/export` - Export RSVPs as CSV

### 💬 Wishes
- POST `/api/wishes` - Submit a wish
- GET `/api/wishes/{card_id}` - Get wishes (paginated)

### 🎨 Templates
- GET `/api/templates/backgrounds` - Get background templates
- GET `/api/templates/themes` - Get color themes

## Testing in Swagger UI

1. Click on any endpoint to expand it
2. Click "Try it out" button
3. Fill in the required parameters
4. Click "Execute"
5. See the response below

### Example: Create a Wedding Card

1. Expand `POST /api/cards/generate`
2. Click "Try it out"
3. Use this sample JSON:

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
  "enable_wishes": true,
  "enable_doa": false,
  "enable_schedule": false
}
```

4. Click "Execute"
5. You'll get back a response with `card_id` and `shareable_url`

## Alternative: ReDoc Documentation

For a different view of the API docs:

**http://localhost:8000/redoc**

## Troubleshooting

### "uvicorn: command not found"
- Make sure you installed dependencies: `pip install -r requirements.txt`
- Activate your virtual environment if using one

### Database connection error
- Check if PostgreSQL is running
- Verify `.env` file has correct DATABASE_URL
- Create database if needed: `createdb wedding_cards`

### Port already in use
- Stop other processes using port 8000
- Or use a different port: `uvicorn app.main:app --reload --port 8001`

## Quick Health Check

Once server is running, test it:

```bash
curl http://localhost:8000/health
```

Should return:
```json
{"status": "healthy"}
```
