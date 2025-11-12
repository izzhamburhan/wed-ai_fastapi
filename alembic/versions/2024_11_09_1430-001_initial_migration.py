"""Initial migration - create all tables

Revision ID: 001
Revises: 
Create Date: 2024-11-09 14:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=True),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    op.create_index('idx_users_email', 'users', ['email'])

    # Create templates table
    op.create_table(
        'templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=False),
        sa.Column('thumbnail_url', sa.Text(), nullable=False),
        sa.Column('full_url', sa.Text(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_templates_category', 'templates', ['category'])

    # Create wedding_cards table
    op.create_table(
        'wedding_cards',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('groom_name', sa.String(length=255), nullable=False),
        sa.Column('bride_name', sa.String(length=255), nullable=False),
        sa.Column('wedding_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('wedding_time', sa.String(length=100), nullable=True),
        sa.Column('venue', sa.String(length=500), nullable=False),
        sa.Column('location', sa.String(length=500), nullable=False),
        sa.Column('couple_image_url', sa.Text(), nullable=True),
        sa.Column('background_image_url', sa.Text(), nullable=True),
        sa.Column('theme', sa.String(length=100), nullable=True, server_default=sa.text("'elegant'")),
        sa.Column('enable_rsvp', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.Column('enable_countdown', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.Column('enable_doa', sa.Boolean(), nullable=True, server_default=sa.text('false')),
        sa.Column('enable_wishes', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.Column('enable_schedule', sa.Boolean(), nullable=True, server_default=sa.text('false')),
        sa.Column('doa_text', sa.Text(), nullable=True),
        sa.Column('google_maps_url', sa.Text(), nullable=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('published', sa.Boolean(), nullable=True, server_default=sa.text('false')),
        sa.Column('view_count', sa.Integer(), nullable=True, server_default=sa.text('0')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_wedding_cards_user_id', 'wedding_cards', ['user_id'])
    op.create_index('idx_wedding_cards_created_at', 'wedding_cards', ['created_at'])

    # Create rsvp_responses table
    op.create_table(
        'rsvp_responses',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('card_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('guest_name', sa.String(length=255), nullable=False),
        sa.Column('attendance', sa.String(length=20), nullable=False),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('phone_number', sa.String(length=50), nullable=True),
        sa.Column('submitted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('ip_address', postgresql.INET(), nullable=True),
        sa.CheckConstraint("attendance IN ('attending', 'not-attending', 'maybe')", name='check_attendance_status'),
        sa.ForeignKeyConstraint(['card_id'], ['wedding_cards.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_rsvp_card_id', 'rsvp_responses', ['card_id'])
    op.create_index('idx_rsvp_submitted_at', 'rsvp_responses', ['submitted_at'])

    # Create guest_wishes table
    op.create_table(
        'guest_wishes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('card_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('guest_name', sa.String(length=255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('submitted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('ip_address', postgresql.INET(), nullable=True),
        sa.Column('approved', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.ForeignKeyConstraint(['card_id'], ['wedding_cards.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_wishes_card_id', 'guest_wishes', ['card_id'])
    op.create_index('idx_wishes_submitted_at', 'guest_wishes', ['submitted_at'])

    # Create event_schedules table
    op.create_table(
        'event_schedules',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('card_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('event_name', sa.String(length=255), nullable=False),
        sa.Column('event_time', sa.String(length=100), nullable=False),
        sa.Column('event_description', sa.Text(), nullable=True),
        sa.Column('display_order', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['card_id'], ['wedding_cards.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_schedules_card_id', 'event_schedules', ['card_id'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('idx_schedules_card_id', table_name='event_schedules')
    op.drop_table('event_schedules')
    
    op.drop_index('idx_wishes_submitted_at', table_name='guest_wishes')
    op.drop_index('idx_wishes_card_id', table_name='guest_wishes')
    op.drop_table('guest_wishes')
    
    op.drop_index('idx_rsvp_submitted_at', table_name='rsvp_responses')
    op.drop_index('idx_rsvp_card_id', table_name='rsvp_responses')
    op.drop_table('rsvp_responses')
    
    op.drop_index('idx_wedding_cards_created_at', table_name='wedding_cards')
    op.drop_index('idx_wedding_cards_user_id', table_name='wedding_cards')
    op.drop_table('wedding_cards')
    
    op.drop_index('idx_templates_category', table_name='templates')
    op.drop_table('templates')
    
    op.drop_index('idx_users_email', table_name='users')
    op.drop_table('users')
