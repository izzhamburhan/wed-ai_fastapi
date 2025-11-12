# Quick Start Guide - Backend API

## Prerequisites

- Python 3.11+
- PostgreSQL database running
- AWS S3 bucket (or update config for local storage)

## Setup

1. **Install dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   - Copy `.env.example` to `.env`
   - Update database URL and AWS credentials in `.env`

3. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

4. **Seed template data (optional):**
   ```bash
   python -m app.seed_templates
   ```

5. **Start the server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Testing the API

### Using Swagger UI (Recommended)

1. Open browser: http://localhost:8000/docs
2. Explore and test all endpoints interactively
3. View request/response schemas

### Using curl

**Create a wedding card:**
```bash
curl -X POST "http://localhost:8000/api/cards/generate" \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

**Get a wedding card:**
```bash
curl "http://localhost:8000/api/cards/{card_id}"
```

**Submit RSVP:**
```bash
curl -X POST "http://localhost:8000/api/rsvp" \
  -H "Content-Type: application/json" \
  -d '{
    "card_id": "{card_id}",
    "guest_name": "John Doe",
    "attendance": "attending",
    "message": "Congratulations!"
  }'
```

**Submit wish:**
```bash
curl -X POST "http://localhost:8000/api/wishes" \
  -H "Content-Type: application/json" \
  -d '{
    "card_id": "{card_id}",
    "guest_name": "Jane Smith",
    "message": "Wishing you both happiness!"
  }'
```

**Upload image:**
```bash
curl -X POST "http://localhost:8000/api/upload/background" \
  -F "file=@/path/to/image.jpg"
```

**Get templates:**
```bash
curl "http://localhost:8000/api/templates/backgrounds"
curl "http://localhost:8000/api/templates/themes"
```

## Verify Installation

Check if the server is running:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

## Common Issues

### Database Connection Error
- Verify PostgreSQL is running
- Check DATABASE_URL in `.env`
- Ensure database exists: `createdb wedding_cards`

### AWS S3 Upload Error
- Verify AWS credentials in `.env`
- Check bucket name and region
- Ensure bucket has public read permissions

### Module Not Found
- Activate virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## Development

**Run with auto-reload:**
```bash
uvicorn app.main:app --reload
```

**Run tests:**
```bash
pytest
```

**Run with coverage:**
```bash
pytest --cov=app tests/
```

**Format code:**
```bash
black app/
```

**Lint code:**
```bash
flake8 app/
```

## Next Steps

After verifying the backend works:
1. Test all endpoints using Swagger UI
2. Verify database records are created correctly
3. Test file uploads to S3
4. Export RSVP data as CSV
5. Move to frontend implementation (Task 6+)
