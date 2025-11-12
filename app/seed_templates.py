"""
Script to seed the database with initial template data.

Run this script after database migrations to populate template backgrounds.
"""

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.template import Template
from app.database import Base
import uuid


def seed_templates():
    """Seed the database with initial background templates"""
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if templates already exist
        existing_count = db.query(Template).count()
        if existing_count > 0:
            print(f"Templates already exist ({existing_count} found). Skipping seed.")
            return
        
        # Sample template data
        # In production, these would be actual S3/CDN URLs
        templates = [
            {
                "name": "Floral Elegance",
                "category": "floral",
                "thumbnail_url": "https://example.com/templates/floral-elegance-thumb.jpg",
                "full_url": "https://example.com/templates/floral-elegance.jpg"
            },
            {
                "name": "Rose Garden",
                "category": "floral",
                "thumbnail_url": "https://example.com/templates/rose-garden-thumb.jpg",
                "full_url": "https://example.com/templates/rose-garden.jpg"
            },
            {
                "name": "Minimalist White",
                "category": "minimalist",
                "thumbnail_url": "https://example.com/templates/minimalist-white-thumb.jpg",
                "full_url": "https://example.com/templates/minimalist-white.jpg"
            },
            {
                "name": "Clean Lines",
                "category": "minimalist",
                "thumbnail_url": "https://example.com/templates/clean-lines-thumb.jpg",
                "full_url": "https://example.com/templates/clean-lines.jpg"
            },
            {
                "name": "Golden Luxury",
                "category": "elegant",
                "thumbnail_url": "https://example.com/templates/golden-luxury-thumb.jpg",
                "full_url": "https://example.com/templates/golden-luxury.jpg"
            },
            {
                "name": "Royal Blue",
                "category": "elegant",
                "thumbnail_url": "https://example.com/templates/royal-blue-thumb.jpg",
                "full_url": "https://example.com/templates/royal-blue.jpg"
            },
            {
                "name": "Classic Ivory",
                "category": "elegant",
                "thumbnail_url": "https://example.com/templates/classic-ivory-thumb.jpg",
                "full_url": "https://example.com/templates/classic-ivory.jpg"
            },
            {
                "name": "Traditional Batik",
                "category": "traditional",
                "thumbnail_url": "https://example.com/templates/traditional-batik-thumb.jpg",
                "full_url": "https://example.com/templates/traditional-batik.jpg"
            },
            {
                "name": "Heritage Pattern",
                "category": "traditional",
                "thumbnail_url": "https://example.com/templates/heritage-pattern-thumb.jpg",
                "full_url": "https://example.com/templates/heritage-pattern.jpg"
            },
            {
                "name": "Vintage Lace",
                "category": "traditional",
                "thumbnail_url": "https://example.com/templates/vintage-lace-thumb.jpg",
                "full_url": "https://example.com/templates/vintage-lace.jpg"
            }
        ]
        
        # Create template records
        for template_data in templates:
            template = Template(
                name=template_data["name"],
                category=template_data["category"],
                thumbnail_url=template_data["thumbnail_url"],
                full_url=template_data["full_url"],
                is_active=True
            )
            db.add(template)
        
        db.commit()
        print(f"Successfully seeded {len(templates)} templates!")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding templates: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("Seeding templates...")
    seed_templates()
    print("Done!")
