"""
Startup script for Wedding Card Generator Backend
This script checks dependencies, runs migrations, and starts the server
"""

import subprocess
import sys
import os

def check_env_file():
    """Check if .env file exists"""
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("📝 Please copy .env.example to .env and configure it")
        print("   cp .env.example .env")
        return False
    print("✅ .env file found")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import alembic
        import pydantic
        print("✅ All dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("📦 Please install dependencies:")
        print("   pip install -r requirements-windows.txt")
        return False

def run_migrations():
    """Run database migrations"""
    print("\n🔄 Running database migrations...")
    try:
        from alembic.config import Config
        from alembic import command
        
        alembic_cfg = Config("alembic.ini")
        command.upgrade(alembic_cfg, "head")
        print("✅ Migrations completed")
        return True
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        print("\n💡 Make sure:")
        print("   1. PostgreSQL is running")
        print("   2. Database 'wedding_cards' exists")
        print("   3. DATABASE_URL in .env is correct")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n🚀 Starting server...")
    print("📖 Swagger UI will be available at: http://localhost:8000/docs")
    print("🔗 API will be available at: http://localhost:8000")
    print("\n⏹️  Press CTRL+C to stop the server\n")
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")

def main():
    """Main startup sequence"""
    print("=" * 50)
    print("Wedding Card Generator - Backend Startup")
    print("=" * 50)
    print()
    
    # Check environment file
    if not check_env_file():
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        print("\n⚠️  Continuing without migrations...")
        print("   You can run migrations manually later")
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
