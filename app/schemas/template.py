from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class TemplateResponse(BaseModel):
    id: UUID
    name: str
    category: str
    thumbnail_url: str
    full_url: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TemplateListResponse(BaseModel):
    templates: list[TemplateResponse]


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


class ThemeListResponse(BaseModel):
    themes: list[ThemeResponse]
