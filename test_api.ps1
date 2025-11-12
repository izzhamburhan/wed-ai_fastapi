# Wedding Card Generator API Test Script
# Run this script to test all API endpoints

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "=== Wedding Card Generator API Tests ===" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8000"

# Test 1: Health Check
Write-Host "1. Testing Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host "✓ Health Check: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "✗ Health Check Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 2: AI Health Check
Write-Host "2. Testing AI Service Health..." -ForegroundColor Yellow
try {
    $aiHealth = Invoke-RestMethod -Uri "$baseUrl/api/ai/health" -Method Get
    Write-Host "✓ AI Service: $($aiHealth.status) - $($aiHealth.message)" -ForegroundColor Green
} catch {
    Write-Host "✗ AI Health Check Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 3: Get Templates
Write-Host "3. Testing Templates API..." -ForegroundColor Yellow
try {
    $templates = Invoke-RestMethod -Uri "$baseUrl/api/templates" -Method Get
    Write-Host "✓ Templates: Found $($templates.Count) templates" -ForegroundColor Green
    $templates | ForEach-Object { Write-Host "  - $($_.name): $($_.description)" }
} catch {
    Write-Host "✗ Templates API Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 4: AI Generate (LLM)
Write-Host "4. Testing AI Generation..." -ForegroundColor Yellow
try {
    $aiPrompt = @{ prompt = "Create a wedding card for Ahmad and Siti on December 25, 2025 at 2 PM at Grand Hotel, Kuala Lumpur" } |
        ConvertTo-Json -Depth 5

    $aiResult = Invoke-RestMethod -Uri "$baseUrl/api/ai/generate" -Method Post -Body $aiPrompt -ContentType "application/json"
    Write-Host "✓ AI Generation: Confidence $($aiResult.confidence)" -ForegroundColor Green
    Write-Host "  Extracted: $($aiResult.extracted_data.groom_name) & $($aiResult.extracted_data.bride_name)" -ForegroundColor Cyan
    if ($aiResult.clarification_needed) {
        Write-Host "  Question: $($aiResult.clarification_question)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "✗ AI Generation Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 5: Create Wedding Card
Write-Host "5. Testing Create Wedding Card..." -ForegroundColor Yellow
$cardId = $null
try {
    $cardData = @{
        groom_name         = "Ahmad"
        bride_name         = "Siti"
        wedding_date       = "2025-12-25T14:00:00Z"
        wedding_time       = "2:00 PM"
        venue              = "Grand Ballroom"
        location           = "Kuala Lumpur Convention Centre, Malaysia"
        theme              = "elegant"
        enable_rsvp        = $true
        enable_countdown   = $true
        enable_wishes      = $true
    } | ConvertTo-Json -Depth 5

    $card   = Invoke-RestMethod -Uri "$baseUrl/api/cards" -Method Post -Body $cardData -ContentType "application/json"
    $cardId = $card.id
    Write-Host "✓ Card Created: ID $cardId" -ForegroundColor Green
    Write-Host "  URL: $($card.card_url)" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Create Card Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 6..10 only if card created
if ($cardId) {
    # Test 6: Get Card
    Write-Host "6. Testing Get Card..." -ForegroundColor Yellow
    try {
        $retrievedCard = Invoke-RestMethod -Uri "$baseUrl/api/cards/$cardId" -Method Get
        Write-Host "✓ Card Retrieved: $($retrievedCard.groom_name) & $($retrievedCard.bride_name)" -ForegroundColor Green
    } catch {
        Write-Host "✗ Get Card Failed: $_" -ForegroundColor Red
    }
    Write-Host ""

    # Test 7: Submit RSVP
    Write-Host "7. Testing RSVP Submission..." -ForegroundColor Yellow
    try {
        $rsvpData = @{
            guest_name          = "John Doe"
            guest_email         = "john@example.com"
            guest_phone         = "+60123456789"
            attendance_status   = "attending"
            number_of_guests    = 2
            dietary_requirements= "Vegetarian"
        } | ConvertTo-Json -Depth 5

        $rsvp = Invoke-RestMethod -Uri "$baseUrl/api/rsvp/$cardId" -Method Post -Body $rsvpData -ContentType "application/json"
        Write-Host "✓ RSVP Submitted: $($rsvp.guest_name) - $($rsvp.attendance_status)" -ForegroundColor Green
    } catch {
        Write-Host "✗ RSVP Submission Failed: $_" -ForegroundColor Red
    }
    Write-Host ""

    # Test 8: Get RSVPs
    Write-Host "8. Testing Get RSVPs..." -ForegroundColor Yellow
    try {
        $rsvps = Invoke-RestMethod -Uri "$baseUrl/api/rsvp/$cardId" -Method Get
        Write-Host "✓ RSVPs Retrieved: $($rsvps.Count) responses" -ForegroundColor Green
    } catch {
        Write-Host "✗ Get RSVPs Failed: $_" -ForegroundColor Red
    }
    Write-Host ""

    # Test 9: Submit Wish
    Write-Host "9. Testing Wish Submission..." -ForegroundColor Yellow
    try {
        $wishData = @{
            guest_name = "Jane Smith"
            message    = "Congratulations! Wishing you both a lifetime of happiness!"
        } | ConvertTo-Json -Depth 5

        $wish = Invoke-RestMethod -Uri "$baseUrl/api/wishes/$cardId" -Method Post -Body $wishData -ContentType "application/json"
        Write-Host "✓ Wish Submitted: $($wish.guest_name)" -ForegroundColor Green
    } catch {
        Write-Host "✗ Wish Submission Failed: $_" -ForegroundColor Red
    }
    Write-Host ""

    # Test 10: Get Wishes
    Write-Host "10. Testing Get Wishes..." -ForegroundColor Yellow
    try {
        $wishes = Invoke-RestMethod -Uri "$baseUrl/api/wishes/$cardId" -Method Get
        Write-Host "✓ Wishes Retrieved: $($wishes.Count) wishes" -ForegroundColor Green
    } catch {
        Write-Host "✗ Get Wishes Failed: $_" -ForegroundColor Red
    }
    Write-Host ""
}

Write-Host "=== Test Summary ===" -ForegroundColor Cyan
Write-Host "All tests completed! Check results above." -ForegroundColor Green
Write-Host ""
