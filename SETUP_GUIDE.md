# Backend Setup Guide

This guide will help you configure all the required services for the Wedding Card Generator backend.

## Quick Start

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Follow the sections below to configure each service

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run database migrations:
   ```bash
   alembic upgrade head
   ```

5. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

---

## 1. Database Setup (PostgreSQL)

### Option A: Local Development with Docker (Recommended)

1. Install Docker Desktop from https://www.docker.com/products/docker-desktop

2. Run PostgreSQL container:
   ```bash
   docker run --name wedding-cards-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=wedding_cards -p 5432:5432 -d postgres:15
   ```

3. Update `.env`:
   ```
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/wedding_cards
   ```

### Option B: Cloud Database (Production)

**Supabase (Free tier available):**
1. Go to https://supabase.com/
2. Create new project
3. Go to Settings > Database
4. Copy the connection string (URI format)
5. Update `.env` with your connection string

**Neon (Free tier available):**
1. Go to https://neon.tech/
2. Create new project
3. Copy the connection string
4. Update `.env` with your connection string

---

## 2. OpenAI API Setup

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Click on your profile (top right) > "View API keys"
4. Click "Create new secret key"
5. Give it a name (e.g., "Wedding Cards Dev")
6. Copy the key (starts with `sk-proj-` or `sk-`)
7. Update `.env`:
   ```
   OPENAI_API_KEY=sk-proj-your-actual-key-here
   ```

**Cost Estimate:** ~$0.002 per card generation (using GPT-3.5-turbo)

---

## 3. AWS S3 Setup (Image Storage)

### Step 1: Create AWS Account
1. Go to https://aws.amazon.com/
2. Sign up for free tier (includes 5GB S3 storage free for 12 months)

### Step 2: Create S3 Bucket
1. Go to AWS Console > S3
2. Click "Create bucket"
3. Bucket name: `wedding-cards-uploads` (must be globally unique)
4. Region: Choose closest to your users (e.g., `us-east-1`)
5. Uncheck "Block all public access" (we need public read for images)
6. Click "Create bucket"

### Step 3: Configure Bucket Policy
1. Click on your bucket
2. Go to "Permissions" tab
3. Scroll to "Bucket policy" > Click "Edit"
4. Paste this policy (replace `YOUR-BUCKET-NAME`):

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::YOUR-BUCKET-NAME/*"
        }
    ]
}
```

### Step 4: Create IAM User
1. Go to AWS Console > IAM > Users
2. Click "Create user"
3. Username: `wedding-cards-uploader`
4. Click "Next"
5. Select "Attach policies directly"
6. Search and select: `AmazonS3FullAccess`
7. Click "Next" > "Create user"

### Step 5: Create Access Keys
1. Click on the user you just created
2. Go to "Security credentials" tab
3. Scroll to "Access keys" > Click "Create access key"
4. Select "Application running outside AWS"
5. Click "Next" > "Create access key"
6. **IMPORTANT:** Copy both keys immediately (you won't see the secret again)

### Step 6: Update .env
```
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCY
AWS_BUCKET_NAME=wedding-cards-uploads
AWS_REGION=us-east-1
```

---

## 4. SendGrid Email Setup

### Step 1: Create SendGrid Account
1. Go to https://sendgrid.com/
2. Sign up for free (100 emails/day free forever)

### Step 2: Verify Sender Identity
1. Go to Settings > Sender Authentication
2. Click "Verify a Single Sender"
3. Fill in your email details
4. Check your email and click verification link

### Step 3: Create API Key
1. Go to Settings > API Keys
2. Click "Create API Key"
3. Name: "Wedding Cards Backend"
4. Select "Full Access" (or "Mail Send" for restricted access)
5. Click "Create & View"
6. **IMPORTANT:** Copy the API key (starts with `SG.`)

### Step 4: Update .env
```
SENDGRID_API_KEY=SG.your-actual-api-key-here
FROM_EMAIL=your-verified-email@domain.com
```

---

## 5. Redis Setup (Optional - for caching)

### Option A: Local Development
1. Install Redis:
   - **Windows:** Download from https://github.com/microsoftarchive/redis/releases
   - **Mac:** `brew install redis`
   - **Linux:** `sudo apt-get install redis-server`

2. Start Redis:
   ```bash
   redis-server
   ```

3. Update `.env`:
   ```
   REDIS_URL=redis://localhost:6379
   ```

### Option B: Cloud Redis (Production)
1. Go to https://redis.com/try-free/ or https://upstash.com/
2. Create free database
3. Copy connection URL
4. Update `.env` with your connection URL

---

## 6. Security Configuration

### Generate Secret Key

**Option 1: Using Python**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Option 2: Using OpenSSL**
```bash
openssl rand -base64 32
```

**Option 3: Online Generator**
Go to https://randomkeygen.com/ and copy a "CodeIgniter Encryption Key"

Update `.env`:
```
SECRET_KEY=your-generated-secret-key-here
```

---

## Testing Your Configuration

1. Create `.env` file with all your credentials

2. Test database connection:
   ```bash
   python -c "from app.database import engine; engine.connect(); print('✓ Database connected')"
   ```

3. Run migrations:
   ```bash
   alembic upgrade head
   ```

4. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Visit http://localhost:8000/docs to see the API documentation

---

## Environment Variables Summary

Here's what you need to fill in `.env`:

```bash
# Required
DATABASE_URL=postgresql://...           # From Supabase/Neon/Docker
OPENAI_API_KEY=sk-proj-...             # From OpenAI
AWS_ACCESS_KEY_ID=AKIA...              # From AWS IAM
AWS_SECRET_ACCESS_KEY=...              # From AWS IAM
AWS_BUCKET_NAME=wedding-cards-uploads  # Your S3 bucket name
SENDGRID_API_KEY=SG....                # From SendGrid
FROM_EMAIL=your-email@domain.com       # Your verified email
SECRET_KEY=...                         # Generated random key

# Optional (use defaults)
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000
AWS_REGION=us-east-1
REDIS_URL=redis://localhost:6379
```

---

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check username/password are correct
- Verify database name exists
- Check firewall allows port 5432

### AWS S3 Upload Fails
- Verify IAM user has S3 permissions
- Check bucket policy allows public read
- Ensure bucket name is correct
- Verify region matches

### SendGrid Emails Not Sending
- Verify sender email is authenticated
- Check API key has Mail Send permission
- Ensure you haven't exceeded free tier limit (100/day)

### OpenAI API Errors
- Verify API key is valid
- Check you have credits/billing set up
- Ensure key has proper permissions

---

## Cost Estimates (Monthly)

- **Database (Supabase/Neon):** Free tier sufficient for development
- **AWS S3:** ~$0.023 per GB stored + $0.09 per GB transferred
- **SendGrid:** Free (100 emails/day) or $15/month (40k emails)
- **OpenAI:** ~$0.002 per card generation (GPT-3.5-turbo)
- **Redis (Upstash):** Free tier: 10k commands/day

**Total for small app:** ~$0-5/month

---

## Next Steps

After configuration:
1. Run `alembic upgrade head` to create database tables
2. Start the backend: `uvicorn app.main:app --reload`
3. Test API at http://localhost:8000/docs
4. Configure the frontend to connect to your backend
