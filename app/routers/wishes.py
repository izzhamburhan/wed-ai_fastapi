from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from math import ceil

from app.database import get_db
from app.models.wish import GuestWish
from app.models.wedding_card import WeddingCard
from app.schemas.wish import (
    WishCreate,
    WishResponse,
    WishListResponse
)

router = APIRouter()


@router.post("", response_model=WishResponse, status_code=status.HTTP_201_CREATED)
async def submit_wish(
    wish_data: WishCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Submit a guest wish/message for a wedding card.
    
    Requirements: 5.5, 5.6, 12.3
    
    Validates:
    - Guest name (min 2 characters)
    - Message (max 500 characters)
    - Card exists
    """
    # Verify the wedding card exists
    card = db.query(WeddingCard).filter(WeddingCard.id == wish_data.card_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {wish_data.card_id} not found"
        )
    
    # Check if wishes are enabled for this card
    if not card.enable_wishes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Guest wishes are not enabled for this wedding card"
        )
    
    try:
        # Get client IP address
        client_ip = request.client.host if request.client else None
        
        # Create guest wish
        new_wish = GuestWish(
            card_id=wish_data.card_id,
            guest_name=wish_data.guest_name,
            message=wish_data.message,
            ip_address=client_ip,
            approved=True  # Auto-approve for now
        )
        
        db.add(new_wish)
        db.commit()
        db.refresh(new_wish)
        
        return WishResponse(
            id=new_wish.id,
            card_id=new_wish.card_id,
            guest_name=new_wish.guest_name,
            message=new_wish.message,
            submitted_at=new_wish.submitted_at,
            approved=new_wish.approved
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit wish: {str(e)}"
        )


@router.get("/{card_id}", response_model=WishListResponse)
async def get_wishes(
    card_id: UUID,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """
    Retrieve all guest wishes for a wedding card with pagination.
    
    Requirements: 5.5, 5.6, 12.3
    
    Query Parameters:
    - page: Page number (default: 1)
    - limit: Items per page (default: 10, max: 100)
    
    Returns:
    - List of wishes (paginated)
    - Pagination metadata
    """
    # Verify the wedding card exists
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    # Calculate offset
    offset = (page - 1) * limit
    
    # Get total count
    total = db.query(GuestWish).filter(
        GuestWish.card_id == card_id,
        GuestWish.approved == True
    ).count()
    
    # Get paginated wishes
    wishes = db.query(GuestWish).filter(
        GuestWish.card_id == card_id,
        GuestWish.approved == True
    ).order_by(
        GuestWish.submitted_at.desc()
    ).offset(offset).limit(limit).all()
    
    # Convert to response models
    wish_list = [
        WishResponse(
            id=wish.id,
            card_id=wish.card_id,
            guest_name=wish.guest_name,
            message=wish.message,
            submitted_at=wish.submitted_at,
            approved=wish.approved
        )
        for wish in wishes
    ]
    
    # Calculate total pages
    total_pages = ceil(total / limit) if total > 0 else 1
    
    pagination = {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }
    
    return WishListResponse(
        wishes=wish_list,
        pagination=pagination
    )
