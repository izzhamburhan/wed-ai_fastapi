# Configuration Checklist

Use this checklist to track your setup progress. Check off each item as you complete it.

## Prerequisites
- [ ] Python 3.11+ installed
- [ ] pip installed
- [ ] Git installed

## Step-by-Step Setup

### 1. Environment File
- [ ] Copy `.env.example` to `.env`
  ```bash
  cp .env.example .env
  ```

### 2. Database (Choose One)

#### Option A: Docker (Easiest for local dev)
- [ ] Install Docker Desktop
- [ ] Run PostgreSQL container:
  ```bash
  docker run --name wedding-cards-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=wedding_cards -p 5432:5432 -d postgres:15
  ```
- [ ] Update `.env`:
  ```
  DATABASE_URL=postgresql://postgres:postgres@localhost:5432/wedding_cards
  ```

#### Option B: Cloud Database
- [ ] Sign up for Supabase (https://supabase.com/) or Neon (https://neon.tech/)
- [ ] Create new project
- [ ] Copy connection string
- [ ] Update `DATABASE_URL` in `.env`

### 3. OpenAI API
- [ ] Go to https://platform.openai.com/api-keys
- [ ] Create new API key
- [ ] Copy key (starts with `sk-proj-` or `sk-`)
- [ ] Update `OPENAI_API_KEY` in `.env`

### 4. AWS S3 (Image Storage)
- [ ] Create AWS account (https://aws.amazon.com/)
- [ ] Create S3 bucket (name: `wedding-cards-uploads` or similar)
- [ ] Set bucket to allow public read access
- [ ] Add bucket policy (see SETUP_GUIDE.md)
- [ ] Create IAM user with S3 access
- [ ] Generate access keys
- [ ] Update in `.env`:
  - `AWS_ACCESS_KEY_ID`
  - `AWS_SECRET_ACCESS_KEY`
  - `AWS_BUCKET_NAME`
  - `AWS_REGION`

### 5. SendGrid (Email)
- [ ] Sign up at https://sendgrid.com/ (free tier: 100 emails/day)
- [ ] Verify sender email
- [ ] Create API key
- [ ] Update in `.env`:
  - `SENDGRID_API_KEY`
  - `FROM_EMAIL` (your verified email)

### 6. Security
- [ ] Generate secret key:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(32))"
  ```
- [ ] Update `SECRET_KEY` in `.env`

### 7. Optional: Redis (Caching)
- [ ] Install Redis locally OR sign up for Redis Cloud
- [ ] Update `REDIS_URL` in `.env`
- [ ] Set `REDIS_ENABLED=True` in `.env`

### 8. Install & Run
- [ ] Install Python dependencies:
  ```bash
  pip install -r requirements.txt
  ```
- [ ] Run database migrations:
  ```bash
  alembic upgrade head
  ```
- [ ] Start the server:
  ```bash
  uvicorn app.main:app --reload
  ```
- [ ] Test API at http://localhost:8000/docs

## Verification

Test each service:

- [ ] **Database**: Can connect and migrations run successfully
- [ ] **API**: Server starts without errors
- [ ] **OpenAI**: Can make test API call (will test in app)
- [ ] **S3**: Can upload test image (will test in app)
- [ ] **SendGrid**: Can send test email (will test in app)

## Your Configuration Summary

Fill this in as you go:

```
Database Provider: _________________ (Docker/Supabase/Neon)
Database URL: postgresql://...

OpenAI API Key: sk-proj-...

AWS S3 Bucket: _________________
AWS Region: _________________

SendGrid From Email: _________________

Redis: _________________ (Enabled/Disabled)
```

## Need Help?

- See `SETUP_GUIDE.md` for detailed instructions
- Check `backend/app/config.py` for all available settings
- Review `.env.example` for configuration format

## Common Issues

**Database connection fails:**
- Check PostgreSQL is running
- Verify credentials in DATABASE_URL
- Ensure database exists

**OpenAI API errors:**
- Verify API key is correct
- Check you have credits/billing set up

**S3 upload fails:**
- Verify IAM user has S3 permissions
- Check bucket policy allows public read
- Ensure bucket name matches

**SendGrid emails not sending:**
- Verify sender email is authenticated
- Check API key permissions
- Ensure within free tier limits
