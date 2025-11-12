from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.template import Template
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

router = APIRouter()


# Response models for templates
class BackgroundTemplateResponse(BaseModel):
    id: UUID
    name: str
    thumbnail_url: str
    full_url: str
    category: str
    
    class Config:
        from_attributes = True


class ThemeColors(BaseModel):
    primary: str
    secondary: str
    accent: str
    text: str


class ThemeFonts(BaseModel):
    heading: str
    body: str


class ThemeResponse(BaseModel):
    id: str
    name: str
    colors: ThemeColors
    fonts: ThemeFonts


@router.get("/backgrounds", response_model=List[BackgroundTemplateResponse])
async def get_background_templates(
    category: Optional[str] = Query(None, description="Filter by category"),
    db: Session = Depends(get_db)
):
    """
    Retrieve available background templates.
    
    Requirements: 6.7, 7.1
    
    Query Parameters:
    - category: Filter templates by category (optional)
    
    Returns list of background templates with:
    - id: Template ID
    - name: Template name
    - thumbnail_url: URL for thumbnail preview
    - full_url: URL for full-size image
    - category: Template category (floral, minimalist, elegant, traditional)
    """
    query = db.query(Template).filter(Template.is_active == True)
    
    if category:
        query = query.filter(Template.category == category)
    
    templates = query.order_by(Template.created_at.desc()).all()
    
    return [
        BackgroundTemplateResponse(
            id=template.id,
            name=template.name,
            thumbnail_url=template.thumbnail_url,
            full_url=template.full_url,
            category=template.category
        )
        for template in templates
    ]


@router.get("/themes", response_model=List[ThemeResponse])
async def get_themes():
    """
    Retrieve available color themes and fonts.
    
    Requirements: 7.1
    
    Returns list of themes with:
    - id: Theme identifier
    - name: Theme name
    - colors: Color palette (primary, secondary, accent, text)
    - fonts: Font families (heading, body)
    """
    # Predefined themes based on design document
    themes = [
        ThemeResponse(
            id="gold-white",
            name="Gold & White",
            colors=ThemeColors(
                primary="#D4AF37",
                secondary="#FFFFFF",
                accent="#8B7355",
                text="#2C2C2C"
            ),
            fonts=ThemeFonts(
                heading="Playfair Display",
                body="Inter"
            )
        ),
        ThemeResponse(
            id="floral",
            name="Floral",
            colors=ThemeColors(
                primary="#E8B4B8",
                secondary="#F5F5DC",
                accent="#98D8C8",
                text="#4A4A4A"
            ),
            fonts=ThemeFonts(
                heading="Cormorant Garamond",
                body="Lato"
            )
        ),
        ThemeResponse(
            id="minimalist",
            name="Minimalist",
            colors=ThemeColors(
                primary="#000000",
                secondary="#FFFFFF",
                accent="#808080",
                text="#333333"
            ),
            fonts=ThemeFonts(
                heading="Inter",
                body="Inter"
            )
        ),
        ThemeResponse(
            id="elegant",
            name="Elegant",
            colors=ThemeColors(
                primary="#2C3E50",
                secondary="#ECF0F1",
                accent="#E74C3C",
                text="#34495E"
            ),
            fonts=ThemeFonts(
                heading="Playfair Display",
                body="Open Sans"
            )
        ),
        ThemeResponse(
            id="traditional",
            name="Traditional",
            colors=ThemeColors(
                primary="#8B4513",
                secondary="#FFF8DC",
                accent="#DAA520",
                text="#2F4F4F"
            ),
            fonts=ThemeFonts(
                heading="Cormorant Garamond",
                body="Lato"
            )
        )
    ]
    
    return themes
