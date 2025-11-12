#!/usr/bin/env python3
"""
Configuration Validator
Run this script to check if your .env file is properly configured.

Usage:
    python validate_config.py
"""

import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists"""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found!")
        print("   Run: cp .env.example .env")
        return False
    print("✓ .env file exists")
    return True

def validate_config():
    """Validate configuration settings"""
    try:
        from app.config import settings
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return False
    
    issues = []
    warnings = []
    
    # Check Database
    if "user:password@localhost" in settings.DATABASE_URL or "postgres:postgres@localhost" in settings.DATABASE_URL:
        warnings.append("⚠️  Using default database credentials (OK for local dev)")
    print(f"✓ Database URL configured: {settings.DATABASE_URL[:30]}...")
    
    # Check OpenAI
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "":
        issues.append("❌ OPENAI_API_KEY not set")
    elif settings.OPENAI_API_KEY.startswith("sk-"):
        print(f"✓ OpenAI API key configured: {settings.OPENAI_API_KEY[:15]}...")
    else:
        issues.append("❌ OPENAI_API_KEY format looks incorrect (should start with 'sk-')")
    
    # Check AWS S3
    if settings.STORAGE_PROVIDER == "s3":
        if not settings.AWS_ACCESS_KEY_ID or settings.AWS_ACCESS_KEY_ID == "":
            issues.append("❌ AWS_ACCESS_KEY_ID not set")
        else:
            print(f"✓ AWS Access Key configured: {settings.AWS_ACCESS_KEY_ID[:10]}...")
        
        if not settings.AWS_SECRET_ACCESS_KEY or settings.AWS_SECRET_ACCESS_KEY == "":
            issues.append("❌ AWS_SECRET_ACCESS_KEY not set")
        else:
            print(f"✓ AWS Secret Key configured: ***")
        
        if not settings.AWS_BUCKET_NAME or settings.AWS_BUCKET_NAME == "wedding-cards-uploads":
            warnings.append("⚠️  Using default S3 bucket name (make sure it exists)")
        print(f"✓ S3 Bucket: {settings.AWS_BUCKET_NAME}")
    
    # Check Email
    if settings.EMAIL_PROVIDER == "sendgrid":
        if not settings.SENDGRID_API_KEY or settings.SENDGRID_API_KEY == "":
            issues.append("❌ SENDGRID_API_KEY not set")
        elif settings.SENDGRID_API_KEY.startswith("SG."):
            print(f"✓ SendGrid API key configured: {settings.SENDGRID_API_KEY[:10]}...")
        else:
            issues.append("❌ SENDGRID_API_KEY format looks incorrect (should start with 'SG.')")
        
        if "noreply@weddingcards.com" in settings.FROM_EMAIL:
            warnings.append("⚠️  Using default FROM_EMAIL (update with your verified email)")
        print(f"✓ From Email: {settings.FROM_EMAIL}")
    
    # Check Security
    if settings.SECRET_KEY == "your-secret-key-change-in-production":
        issues.append("❌ SECRET_KEY is still the default value - MUST change for security!")
    else:
        print(f"✓ Secret key configured: {settings.SECRET_KEY[:10]}...")
    
    # Print summary
    print("\n" + "="*60)
    if issues:
        print("\n🔴 ISSUES FOUND (must fix):")
        for issue in issues:
            print(f"  {issue}")
    
    if warnings:
        print("\n🟡 WARNINGS (review):")
        for warning in warnings:
            print(f"  {warning}")
    
    if not issues and not warnings:
        print("\n✅ All configuration looks good!")
        print("\nNext steps:")
        print("  1. Run migrations: alembic upgrade head")
        print("  2. Start server: uvicorn app.main:app --reload")
        print("  3. Visit: http://localhost:8000/docs")
        return True
    elif not issues:
        print("\n✅ Configuration is valid (with warnings)")
        print("\nYou can proceed, but review the warnings above.")
        return True
    else:
        print("\n❌ Please fix the issues above before running the application.")
        print("\nSee SETUP_GUIDE.md for detailed setup instructions.")
        return False

def test_database_connection():
    """Test database connection"""
    try:
        from app.database import engine
        with engine.connect() as conn:
            print("\n✓ Database connection successful!")
            return True
    except Exception as e:
        print(f"\n❌ Database connection failed: {e}")
        print("   Make sure PostgreSQL is running and credentials are correct.")
        return False

if __name__ == "__main__":
    print("="*60)
    print("Wedding Card Generator - Configuration Validator")
    print("="*60 + "\n")
    
    if not check_env_file():
        sys.exit(1)
    
    print("\nValidating configuration...\n")
    
    config_valid = validate_config()
    
    if config_valid:
        print("\n" + "="*60)
        print("Testing database connection...")
        print("="*60)
        test_database_connection()
    
    print("\n" + "="*60)
    sys.exit(0 if config_valid else 1)
