from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.wedding_card import WeddingCard
from app.models.event_schedule import EventSchedule
from app.schemas.wedding_card import (
    WeddingCardCreate,
    WeddingCardUpdate,
    WeddingCardResponse,
    WeddingCardPublishResponse,
    EventScheduleResponse
)
from app.config import settings

router = APIRouter()


def generate_shareable_url(card_id: UUID) -> str:
    """Generate a unique shareable URL for a wedding card"""
    # In production, this would use your actual domain
    # Use port 3001 for local development (Nuxt default alternative port)
    base_url = "http://localhost:3001"
    return f"{base_url}/invite/{card_id}"


@router.get("", response_model=List[WeddingCardResponse])
async def list_wedding_cards(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List all wedding cards with pagination.
    
    Requirements: 9.1, 10.1
    """
    cards = db.query(WeddingCard).order_by(
        WeddingCard.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    result = []
    for card in cards:
        # Generate shareable URL
        shareable_url = generate_shareable_url(card.id)
        
        # Get event schedules
        schedules = db.query(EventSchedule).filter(
            EventSchedule.card_id == card.id
        ).order_by(EventSchedule.display_order).all()
        
        # Convert schedules to dict format
        schedule_items = [
            {
                'event_name': s.event_name,
                'event_time': s.event_time,
                'event_description': s.event_description,
                'display_order': s.display_order
            }
            for s in schedules
        ] if schedules else None
        
        # Convert to response model
        card_response = WeddingCardResponse(
            id=card.id,
            groom_name=card.groom_name,
            bride_name=card.bride_name,
            wedding_date=card.wedding_date,
            wedding_time=card.wedding_time,
            venue=card.venue,
            location=card.location,
            couple_image_url=card.couple_image_url,
            background_image_url=card.background_image_url,
            theme=card.theme,
            enable_rsvp=card.enable_rsvp,
            enable_countdown=card.enable_countdown,
            enable_doa=card.enable_doa,
            enable_wishes=card.enable_wishes,
            enable_schedule=card.enable_schedule,
            doa_text=card.doa_text,
            google_maps_url=card.google_maps_url,
            schedule=schedule_items,
            user_id=card.user_id,
            created_at=card.created_at,
            updated_at=card.updated_at,
            published=card.published,
            view_count=card.view_count,
            shareable_url=shareable_url
        )
        result.append(card_response)
    
    return result


@router.post("/generate", response_model=WeddingCardPublishResponse, status_code=status.HTTP_201_CREATED)
async def create_wedding_card(
    card_data: WeddingCardCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new wedding card and generate a shareable URL.
    
    Requirements: 1.1, 8.1, 8.2, 8.3, 12.1
    """
    try:
        # Create the wedding card
        new_card = WeddingCard(
            groom_name=card_data.groom_name,
            bride_name=card_data.bride_name,
            wedding_date=card_data.wedding_date,
            wedding_time=card_data.wedding_time,
            venue=card_data.venue,
            location=card_data.location,
            couple_image_url=card_data.couple_image_url,
            background_image_url=card_data.background_image_url,
            theme=card_data.theme,
            enable_rsvp=card_data.enable_rsvp,
            enable_countdown=card_data.enable_countdown,
            enable_doa=card_data.enable_doa,
            enable_wishes=card_data.enable_wishes,
            enable_schedule=card_data.enable_schedule,
            doa_text=card_data.doa_text,
            google_maps_url=card_data.google_maps_url,
            published=True
        )
        
        db.add(new_card)
        db.flush()  # Flush to get the card ID
        
        # Create event schedules if provided
        if card_data.schedule and card_data.enable_schedule:
            for schedule_item in card_data.schedule:
                event = EventSchedule(
                    card_id=new_card.id,
                    event_name=schedule_item.event_name,
                    event_time=schedule_item.event_time,
                    event_description=schedule_item.event_description,
                    display_order=schedule_item.display_order
                )
                db.add(event)
        
        db.commit()
        db.refresh(new_card)
        
        # Generate shareable URL
        shareable_url = generate_shareable_url(new_card.id)
        
        return WeddingCardPublishResponse(
            card_id=new_card.id,
            shareable_url=shareable_url,
            created_at=new_card.created_at
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create wedding card: {str(e)}"
        )


@router.get("/{card_id}", response_model=WeddingCardResponse)
async def get_wedding_card(
    card_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Retrieve a wedding card by its ID.
    
    Requirements: 12.1
    """
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    # Increment view count
    card.view_count += 1
    db.commit()
    
    # Generate shareable URL
    shareable_url = generate_shareable_url(card.id)
    
    # Get event schedules
    schedules = db.query(EventSchedule).filter(
        EventSchedule.card_id == card_id
    ).order_by(EventSchedule.display_order).all()
    
    # Convert schedules to dict format
    schedule_items = [
        {
            'event_name': s.event_name,
            'event_time': s.event_time,
            'event_description': s.event_description,
            'display_order': s.display_order
        }
        for s in schedules
    ] if schedules else None
    
    # Convert to response model
    card_response = WeddingCardResponse(
        id=card.id,
        groom_name=card.groom_name,
        bride_name=card.bride_name,
        wedding_date=card.wedding_date,
        wedding_time=card.wedding_time,
        venue=card.venue,
        location=card.location,
        couple_image_url=card.couple_image_url,
        background_image_url=card.background_image_url,
        theme=card.theme,
        enable_rsvp=card.enable_rsvp,
        enable_countdown=card.enable_countdown,
        enable_doa=card.enable_doa,
        enable_wishes=card.enable_wishes,
        enable_schedule=card.enable_schedule,
        doa_text=card.doa_text,
        google_maps_url=card.google_maps_url,
        schedule=schedule_items,
        user_id=card.user_id,
        created_at=card.created_at,
        updated_at=card.updated_at,
        published=card.published,
        view_count=card.view_count,
        shareable_url=shareable_url
    )
    
    return card_response


@router.put("/{card_id}", response_model=WeddingCardResponse)
async def update_wedding_card(
    card_id: UUID,
    card_data: WeddingCardUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing wedding card.
    
    Requirements: 10.1, 10.2, 10.3
    """
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    try:
        # Update only provided fields
        update_data = card_data.model_dump(exclude_unset=True)
        
        # Handle schedule separately
        schedule_data = update_data.pop('schedule', None)
        
        # Update card fields
        for field, value in update_data.items():
            setattr(card, field, value)
        
        # Update timestamp
        card.updated_at = datetime.now()
        
        # Update event schedules if provided
        if schedule_data is not None:
            # Delete existing schedules
            db.query(EventSchedule).filter(EventSchedule.card_id == card_id).delete()
            
            # Add new schedules
            if schedule_data and card.enable_schedule:
                for schedule_item in schedule_data:
                    event = EventSchedule(
                        card_id=card.id,
                        event_name=schedule_item['event_name'],
                        event_time=schedule_item['event_time'],
                        event_description=schedule_item.get('event_description'),
                        display_order=schedule_item['display_order']
                    )
                    db.add(event)
        
        db.commit()
        db.refresh(card)
        
        # Generate shareable URL
        shareable_url = generate_shareable_url(card.id)
        
        # Get event schedules
        schedules = db.query(EventSchedule).filter(
            EventSchedule.card_id == card_id
        ).order_by(EventSchedule.display_order).all()
        
        # Convert schedules to dict format
        schedule_items = [
            {
                'event_name': s.event_name,
                'event_time': s.event_time,
                'event_description': s.event_description,
                'display_order': s.display_order
            }
            for s in schedules
        ] if schedules else None
        
        # Convert to response model
        card_response = WeddingCardResponse(
            id=card.id,
            groom_name=card.groom_name,
            bride_name=card.bride_name,
            wedding_date=card.wedding_date,
            wedding_time=card.wedding_time,
            venue=card.venue,
            location=card.location,
            couple_image_url=card.couple_image_url,
            background_image_url=card.background_image_url,
            theme=card.theme,
            enable_rsvp=card.enable_rsvp,
            enable_countdown=card.enable_countdown,
            enable_doa=card.enable_doa,
            enable_wishes=card.enable_wishes,
            enable_schedule=card.enable_schedule,
            doa_text=card.doa_text,
            google_maps_url=card.google_maps_url,
            schedule=schedule_items,
            user_id=card.user_id,
            created_at=card.created_at,
            updated_at=card.updated_at,
            published=card.published,
            view_count=card.view_count,
            shareable_url=shareable_url
        )
        
        return card_response
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update wedding card: {str(e)}"
        )


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wedding_card(
    card_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Delete a wedding card.
    
    Requirements: 12.1
    """
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    try:
        db.delete(card)
        db.commit()
        return None
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete wedding card: {str(e)}"
        )


@router.get("/{card_id}/schedules", response_model=List[EventScheduleResponse])
async def get_card_schedules(
    card_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Get all event schedules for a wedding card.
    """
    # Verify card exists
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    schedules = db.query(EventSchedule).filter(
        EventSchedule.card_id == card_id
    ).order_by(EventSchedule.display_order).all()
    
    return schedules
