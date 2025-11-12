from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from uuid import UUID
import csv
import io

from app.database import get_db
from app.models.rsvp import RsvpResponse as RsvpModel
from app.models.wedding_card import WeddingCard
from app.schemas.rsvp import (
    RsvpCreate,
    RsvpResponse,
    RsvpListResponse,
    RsvpStatistics,
    AttendanceStatus
)

router = APIRouter()


@router.post("", response_model=RsvpResponse, status_code=status.HTTP_201_CREATED)
async def submit_rsvp(
    rsvp_data: RsvpCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Submit an RSVP response for a wedding card.
    
    Requirements: 5.1, 5.2, 5.3, 5.4, 12.3
    
    Validates:
    - Guest name (min 2 characters)
    - Card exists
    - Attendance status is valid
    """
    # Verify the wedding card exists
    card = db.query(WeddingCard).filter(WeddingCard.id == rsvp_data.card_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {rsvp_data.card_id} not found"
        )
    
    # Check if RSVP is enabled for this card
    if not card.enable_rsvp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="RSVP is not enabled for this wedding card"
        )
    
    try:
        # Get client IP address
        client_ip = request.client.host if request.client else None
        
        # Create RSVP response
        new_rsvp = RsvpModel(
            card_id=rsvp_data.card_id,
            guest_name=rsvp_data.guest_name,
            attendance=rsvp_data.attendance.value,
            message=rsvp_data.message,
            email=rsvp_data.email,
            phone_number=rsvp_data.phone_number,
            ip_address=client_ip
        )
        
        db.add(new_rsvp)
        db.commit()
        db.refresh(new_rsvp)
        
        return RsvpResponse(
            id=new_rsvp.id,
            card_id=new_rsvp.card_id,
            guest_name=new_rsvp.guest_name,
            attendance=new_rsvp.attendance,
            message=new_rsvp.message,
            email=new_rsvp.email,
            phone_number=new_rsvp.phone_number,
            submitted_at=new_rsvp.submitted_at
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit RSVP: {str(e)}"
        )


@router.get("/{card_id}", response_model=RsvpListResponse)
async def get_rsvp_responses(
    card_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Retrieve all RSVP responses for a wedding card with statistics.
    
    Requirements: 9.1, 9.2, 9.3, 9.4, 12.3
    
    Returns:
    - List of all RSVP responses
    - Statistics (total, attending, not attending, maybe)
    """
    # Verify the wedding card exists
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    # Get all RSVP responses
    responses = db.query(RsvpModel).filter(
        RsvpModel.card_id == card_id
    ).order_by(RsvpModel.submitted_at.desc()).all()
    
    # Calculate statistics
    total = len(responses)
    attending = sum(1 for r in responses if r.attendance == AttendanceStatus.ATTENDING.value)
    not_attending = sum(1 for r in responses if r.attendance == AttendanceStatus.NOT_ATTENDING.value)
    maybe = sum(1 for r in responses if r.attendance == AttendanceStatus.MAYBE.value)
    
    statistics = RsvpStatistics(
        total=total,
        attending=attending,
        not_attending=not_attending,
        maybe=maybe
    )
    
    # Convert to response models
    response_list = [
        RsvpResponse(
            id=r.id,
            card_id=r.card_id,
            guest_name=r.guest_name,
            attendance=r.attendance,
            message=r.message,
            email=r.email,
            phone_number=r.phone_number,
            submitted_at=r.submitted_at
        )
        for r in responses
    ]
    
    return RsvpListResponse(
        responses=response_list,
        statistics=statistics
    )


@router.get("/{card_id}/export")
async def export_rsvp_responses(
    card_id: UUID,
    db: Session = Depends(get_db)
):
    """
    Export RSVP responses as CSV file.
    
    Requirements: 9.3, 12.3
    
    Returns a CSV file with all RSVP responses.
    """
    # Verify the wedding card exists
    card = db.query(WeddingCard).filter(WeddingCard.id == card_id).first()
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Wedding card with ID {card_id} not found"
        )
    
    # Get all RSVP responses
    responses = db.query(RsvpModel).filter(
        RsvpModel.card_id == card_id
    ).order_by(RsvpModel.submitted_at.desc()).all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'Guest Name',
        'Attendance',
        'Message',
        'Email',
        'Phone Number',
        'Submitted At'
    ])
    
    # Write data rows
    for response in responses:
        writer.writerow([
            response.guest_name,
            response.attendance,
            response.message or '',
            response.email or '',
            response.phone_number or '',
            response.submitted_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    # Prepare response
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=rsvp_responses_{card_id}.csv"
        }
    )
