# 2-Phase Wi-Fi Access Implementation Guide

This guide provides instructions for completing the 2-phase Wi-Fi portal implementation with the newly created components.

## Completed Components

### Frontend Files
- `frontend/register.html` - Initial registration form (name, phone, email, LGPD consent)
- `frontend/verify-phone.html` - Phone OTP verification page
- `frontend/renew.html` - Access renewal initiation page
- `frontend/verify-email.html` - Email OTP verification for renewal
- `frontend/success.html` - Success confirmation page

### Backend Components
- `app/models/access_session.py` - AccessSession database model
- `app/api/v1/access.py` - REST API endpoints for access control

## Remaining Tasks

### 1. Create JavaScript Files

**Frontend/js/register.js**
- Handle form submission
- Validate inputs (name, phone, email)
- Send POST to /api/v1/access/register
- Store session_id in localStorage
- Redirect to verify-phone.html on success

**Frontend/js/verify-phone.js**
- Implement 10-minute countdown timer
- Handle OTP input (6 digits)
- Track attempt counter (max 5)
- Send POST to /api/v1/access/{id}/verify-phone
- Handle OTP expiration and resend
- Redirect to success.html on verification
- Show error messages on failure

**Frontend/js/renew.js**
- Read session_id from URL or localStorage
- Display email (pre-filled, read-only)
- Send POST to /api/v1/access/{id}/renew-request
- Redirect to verify-email.html on success

**Frontend/js/verify-email.js**
- Similar to verify-phone.js but for email
- Send POST to /api/v1/access/{id}/verify-email
- Redirect to success.html on success

**Frontend/js/success.js**
- Display user info from session data
- Implement 30-minute countdown timer
- Track expiration time
- Setup browser notification API
- When timer reaches 0:
  - Show browser notification
  - Redirect to renew.html on notification click

### 2. Update Main App Configuration

**app/__init__.py** (update to register blueprint)
```python
from app.api.v1.access import access_bp
app.register_blueprint(access_bp)
```

**Update database models** to include AccessSession
```python
from app.models.access_session import AccessSession
```

### 3. API Endpoints Summary

#### POST /api/v1/access/register
Creates new access session and sends phone OTP
- Input: full_name, phone, email, lgpd_consent
- Output: session_id, expires_in (600s)

#### POST /api/v1/access/{id}/verify-phone
Verifies phone OTP and grants 30-minute internet access
- Input: otp (6 digits)
- Output: success, internet_expires_at

#### POST /api/v1/access/{id}/renew-request
Sends email OTP for access renewal
- Input: none (uses session_id from URL)
- Output: success, expires_in (600s)

#### POST /api/v1/access/{id}/verify-email
Verifies email OTP and renews access for 30 more minutes
- Input: otp (6 digits)
- Output: success, internet_expires_at

#### GET /api/v1/access/{id}/status
Returns current session status
- Output: session object with all details

### 4. Frontend Navigation Flow

```
register.html
    ↓ (POST /register)
verify-phone.html
    ↓ (POST /verify-phone)
success.html  ← Timer starts (30 min)
    ↓ (Timer expires → Browser Notification)
renew.html
    ↓ (POST /renew-request)
verify-email.html
    ↓ (POST /verify-email)
success.html  ← Timer restarts (30 min)
    ↓ (Repeat renewal cycle infinitely)
```

### 5. Browser Notification API Setup

```javascript
// Request permission on success.html
Notification.requestPermission().then(permission => {
    if (permission === 'granted') {
        // Can show notifications
    }
});

// When access expires, show notification
new Notification('Seu acesso Wi-Fi expirou', {
    body: 'Clique para renovar seu acesso',
    icon: '/path/to/icon.png'
});

// Handle notification click
notification.onclick = () => {
    window.location.href = `/renew.html?session_id=${sessionId}`;
    notification.close();
};
```

### 6. Database Schema

The AccessSession model creates table with:
- User info: full_name, phone, email
- Verification status: phone_verified, email_verified
- LGPD consent: lgpd_consent, lgpd_consent_timestamp, lgpd_consent_ip
- Access control: internet_active, internet_expires_at
- OTP tracking: phone_otp_attempts, email_otp_attempts
- Renewal info: renewal_count, last_renewal_at
- Metadata: user_agent, ip_address, timestamps

### 7. Security Considerations

- OTP codes are hashed before storage (via OTPService)
- Max 5 OTP attempts per type, then 5-minute lockout
- All phone numbers stored in E.164 format
- LGPD consent logged with IP and timestamp
- Internet access expiration enforced server-side
- Session IDs should be validated before operations

### 8. Error Handling

All endpoints return JSON with:
- `success`: boolean
- `message`: user-friendly message
- `error`: error description (if failed)

Common HTTP status codes:
- 200: Success
- 201: Resource created
- 400: Bad request (validation error)
- 404: Session not found
- 500: Server error

### 9. Testing Checklist

- [ ] Registration flow with validation
- [ ] Phone OTP verification (valid and invalid codes)
- [ ] Internet access granted for exactly 30 minutes
- [ ] Timer countdown and expiration detection
- [ ] Browser notification on expiration
- [ ] Renewal flow via email OTP
- [ ] Multiple renewal cycles
- [ ] LGPD consent tracking
- [ ] OTP attempt limiting (5 max)
- [ ] Lockout after max attempts
- [ ] Session status API
- [ ] Error handling and user messages

### 10. Environment Variables

Ensure `.env` includes:
```
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+55...
SENDGRID_API_KEY=your_key
DATABASE_URL=mysql://user:pass@host/db
```

## File Structure

```
project_root/
├── frontend/
│   ├── register.html           ✓ DONE
│   ├── verify-phone.html       ✓ DONE
│   ├── renew.html              ✓ DONE
│   ├── verify-email.html       ✓ DONE
│   ├── success.html            ✓ DONE
│   ├── js/
│   │   ├── register.js         TODO
│   │   ├── verify-phone.js     TODO
│   │   ├── renew.js            TODO
│   │   ├── verify-email.js     TODO
│   │   ├── success.js          TODO
│   │   └── utils.js            TODO
│   ├── css/
│   │   └── style.css           ✓ EXISTS
├── app/
│   ├── models/
│   │   └── access_session.py   ✓ DONE
│   └── api/v1/
│       └── access.py           ✓ DONE
```

## Next Steps

1. Create JavaScript files with proper form handling and API integration
2. Setup browser notification system
3. Register API blueprint in main Flask app
4. Add database migration for AccessSession table
5. Test all endpoints and flows
6. Configure MikroTik HotSpot integration (radius, redirect)
7. Deploy and monitor

