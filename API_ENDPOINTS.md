# Wedding Card Generator API Endpoints

## Card Management Endpoints

### POST /api/cards/generate
Create a new wedding card and generate a shareable URL.

**Request Body:**
```json
{
  "groom_name": "Ahmad",
  "bride_name": "Siti",
  "wedding_date": "2025-12-25T00:00:00Z",
  "wedding_time": "14:00",
  "venue": "Grand Ballroom",
  "location": "Kuala Lumpur",
  "couple_image_url": "https://...",
  "background_image_url": "https://...",
  "theme": "elegant",
  "enable_rsvp": true,
  "enable_countdown": true,
  "enable_doa": false,
  "enable_wishes": true,
  "enable_schedule": false,
  "doa_text": null,
  "google_maps_url": "https://maps.google.com/...",
  "schedule": []
}
```

**Response:**
```json
{
  "card_id": "uuid",
  "shareable_url": "http://localhost:3000/invite/uuid",
  "created_at": "2024-11-09T14:30:00Z"
}
```

### GET /api/cards/{card_id}
Retrieve a wedding card by ID.

**Response:**
```json
{
  "id": "uuid",
  "groom_name": "Ahmad",
  "bride_name": "Siti",
  "wedding_date": "2025-12-25T00:00:00Z",
  "wedding_time": "14:00",
  "venue": "Grand Ballroom",
  "location": "Kuala Lumpur",
  "couple_image_url": "https://...",
  "background_image_url": "https://...",
  "theme": "elegant",
  "enable_rsvp": true,
  "enable_countdown": true,
  "enable_doa": false,
  "enable_wishes": true,
  "enable_schedule": false,
  "doa_text": null,
  "google_maps_url": "https://maps.google.com/...",
  "user_id": null,
  "created_at": "2024-11-09T14:30:00Z",
  "updated_at": "2024-11-09T14:30:00Z",
  "published": true,
  "view_count": 5,
  "shareable_url": "http://localhost:3000/invite/uuid"
}
```

### PUT /api/cards/{card_id}
Update an existing wedding card.

**Request Body:** (all fields optional)
```json
{
  "groom_name": "Ahmad Updated",
  "venue": "New Venue"
}
```

### DELETE /api/cards/{card_id}
Delete a wedding card.

**Response:** 204 No Content

### GET /api/cards/{card_id}/schedules
Get all event schedules for a wedding card.

---

## File Upload Endpoints

### POST /api/upload/background
Upload a background image.

**Request:** Multipart form data with file

**Response:**
```json
{
  "url": "https://s3.amazonaws.com/...",
  "thumbnail_url": "https://s3.amazonaws.com/...",
  "file_size": 1024000,
  "dimensions": {
    "width": 0,
    "height": 0
  }
}
```

### POST /api/upload/couple-image
Upload a couple image.

**Request:** Multipart form data with file

**Response:** Same as background upload

---

## RSVP Endpoints

### POST /api/rsvp
Submit an RSVP response.

**Request Body:**
```json
{
  "card_id": "uuid",
  "guest_name": "John Doe",
  "attendance": "attending",
  "message": "Congratulations!",
  "email": "john@example.com",
  "phone_number": "+60123456789"
}
```

**Response:**
```json
{
  "id": "uuid",
  "card_id": "uuid",
  "guest_name": "John Doe",
  "attendance": "attending",
  "message": "Congratulations!",
  "email": "john@example.com",
  "phone_number": "+60123456789",
  "submitted_at": "2024-11-09T14:30:00Z"
}
```

### GET /api/rsvp/{card_id}
Get all RSVP responses for a card with statistics.

**Response:**
```json
{
  "responses": [...],
  "statistics": {
    "total": 10,
    "attending": 7,
    "not_attending": 2,
    "maybe": 1
  }
}
```

### GET /api/rsvp/{card_id}/export
Export RSVP responses as CSV file.

**Response:** CSV file download

---

## Guest Wishes Endpoints

### POST /api/wishes
Submit a guest wish.

**Request Body:**
```json
{
  "card_id": "uuid",
  "guest_name": "Jane Smith",
  "message": "Wishing you both a lifetime of happiness!"
}
```

**Response:**
```json
{
  "id": "uuid",
  "card_id": "uuid",
  "guest_name": "Jane Smith",
  "message": "Wishing you both a lifetime of happiness!",
  "submitted_at": "2024-11-09T14:30:00Z",
  "approved": true
}
```

### GET /api/wishes/{card_id}
Get all wishes for a card with pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 10, max: 100)

**Response:**
```json
{
  "wishes": [...],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 25,
    "total_pages": 3,
    "has_next": true,
    "has_prev": false
  }
}
```

---

## Template Endpoints

### GET /api/templates/backgrounds
Get available background templates.

**Query Parameters:**
- `category`: Filter by category (optional)

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "Floral Elegance",
    "thumbnail_url": "https://...",
    "full_url": "https://...",
    "category": "floral"
  }
]
```

### GET /api/templates/themes
Get available color themes.

**Response:**
```json
[
  {
    "id": "gold-white",
    "name": "Gold & White",
    "colors": {
      "primary": "#D4AF37",
      "secondary": "#FFFFFF",
      "accent": "#8B7355",
      "text": "#2C2C2C"
    },
    "fonts": {
      "heading": "Playfair Display",
      "body": "Inter"
    }
  }
]
```

---

## Error Responses

All endpoints return standardized error responses:

```json
{
  "detail": "Error message"
}
```

**Status Codes:**
- 200: Success
- 201: Created
- 204: No Content
- 400: Bad Request (validation errors)
- 404: Not Found
- 500: Internal Server Error
