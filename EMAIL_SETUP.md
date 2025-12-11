# Email Configuration Guide

Comprehensive guide for configuring and testing email functionality in the AI Customer Support application.

## Prerequisites

1. **Email Account**: You need an email account (Gmail, Outlook, Yahoo, or custom SMTP)
2. **App Password** (for Gmail/Outlook): You'll need to generate an app-specific password
3. **Backend Running**: Ensure the backend service is running

## Step-by-Step Setup

### Step 1: Select Your Email Provider

This application supports any SMTP-compatible email provider. Popular options include:

- **Gmail** (Recommended for testing and small deployments)
- **Outlook/Hotmail** (Microsoft 365)
- **Yahoo Mail**
- **Enterprise SMTP Providers** (SendGrid, Mailgun, AWS SES)

### Step 2: Get SMTP Credentials

#### Gmail Configuration

1. **Prerequisites**: Enable 2-Factor Authentication
   - Visit https://myaccount.google.com/
   - Navigate to Security section and enable 2-Step Verification

2. **Generate Application Password**:
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and your device type
   - Copy the 16-character password
   - Use this as your `SMTP_PASSWORD` (not your regular password)

3. **SMTP Configuration**:
   ```
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USE_TLS=true
   ```

#### Outlook/Microsoft 365 Configuration

1. **Prerequisites**: Enable 2-Factor Authentication
   - Visit https://account.microsoft.com/security
   - Enable 2-Step Verification if not already active

2. **Generate Application Password**:
   - Go to https://account.microsoft.com/security/app-passwords
   - Select "Mail" and your device type
   - Copy and use this as your `SMTP_PASSWORD`

3. **SMTP Configuration**:
   ```
   SMTP_HOST=smtp-mail.outlook.com
   SMTP_PORT=587
   SMTP_USE_TLS=true
   ```

#### Yahoo Mail Configuration

1. **Generate Application Password**:
   - Visit https://login.yahoo.com/ and sign in
   - Go to Account Security → Generate app password
   - Select "Mail" and your device type
   - Copy the 16-character password

2. **SMTP Configuration**:
   ```
   SMTP_HOST=smtp.mail.yahoo.com
   SMTP_PORT=587
   SMTP_USE_TLS=true
   ```

#### Enterprise SMTP Provider Configuration (SendGrid, Mailgun, etc.)

Refer to your email service provider's documentation for specific SMTP settings. Example for SendGrid:
```
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=your_sendgrid_api_key
SMTP_USE_TLS=true
```

### Step 3: Configure Environment Variables

1. **Edit the `.env` file** in the project root directory:
   ```bash
   # From project root
   nano .env
   # or use your preferred editor
   ```

2. **Add SMTP configuration variables**:
   ```env
   # SMTP Configuration
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_app_password_here
   SMTP_FROM_EMAIL=your_email@gmail.com
   SMTP_FROM_NAME=AI Customer Support
   SMTP_USE_TLS=true
   ```

   **Important**: Replace placeholder values with your actual credentials:
   - `SMTP_USERNAME`: Your full email address
   - `SMTP_PASSWORD`: Use app password, NOT your regular account password
   - `SMTP_FROM_EMAIL`: Email address that will appear in the From field
   - `SMTP_FROM_NAME`: Display name for the sender (shown in email clients)

### Step 4: Docker Compose Configuration

If running the application with Docker Compose, the environment variables are automatically passed to the backend container.

1. **Verify `docker-compose.yml` contains environment variables**:
   ```yaml
   backend:
     environment:
       - GROQ_API_KEY=${GROQ_API_KEY}
       - SMTP_HOST=${SMTP_HOST}
       - SMTP_PORT=${SMTP_PORT}
       # ... other variables
   ```

2. **Ensure `.env` file is in the project root** (same level as `docker-compose.yml`):
   ```env
   GROQ_API_KEY=your_groq_api_key
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_app_password
   SMTP_FROM_EMAIL=your_email@gmail.com
   SMTP_FROM_NAME=AI Customer Support
   SMTP_USE_TLS=true
   ```

### Step 5: Verify Dependencies

Email dependencies are already included in `requirements.txt` and will be installed automatically during Docker build. If running locally without Docker:

```bash
cd backend
pip install -r requirements.txt
```

Required packages: `aiosmtplib`, `email-validator`

### Step 6: Restart Services to Apply Configuration

#### Using Docker Compose (Recommended):
```bash
# Restart only the backend service
docker compose restart backend

# Or rebuild and restart all services
docker compose down
docker compose up -d
```

#### Running Locally Without Docker:
```bash
# Stop the backend server (Ctrl+C)
# Then restart it
cd backend
uvicorn app.main:app --reload
```

### Step 7: Test Email Configuration

#### Option 1: Using Interactive API Documentation (Recommended)

1. Ensure the backend service is running
2. Open the API documentation at: http://localhost:8001/docs
3. Locate the `POST /send-email/` endpoint
4. Click "Try it out" button
5. Enter test data in the request body:
   ```json
   {
     "to_email": "test_recipient@example.com",
     "subject": "Test Email from AI Customer Support",
     "body": "This is a test email to verify SMTP configuration",
     "is_html": false
   }
   ```
6. Click the "Execute" button
7. Verify the response shows success (HTTP 200 with success message)
8. Check your inbox (and spam/junk folder) for the test email

#### Option 2: Using Command Line (cURL)

```bash
curl -X POST "http://localhost:8001/send-email/" \
  -H "Content-Type: application/json" \
  -d '{
    "to_email": "your_test_email@example.com",
    "subject": "Test Email",
    "body": "This is a test email from AI Customer Support",
    "is_html": false
  }'
```

#### Option 3: Using the Frontend

1. **Start both frontend and backend**
2. **Go to**: http://localhost:3000
3. **Paste an email** in the inbox
4. **Click "Analyze Email"**
5. **Generate a reply**
6. **Enter recipient email and subject**
7. **Click "Send Email"**
8. **Check for success message**

### Step 8: Troubleshooting

#### Common Issues:

1. **"SMTP is not configured" error**:
   - Verify all SMTP environment variables are set in `.env`
   - Ensure `.env` file is in the correct location (`backend/.env` for local, root for Docker)
   - Restart the backend server after changing `.env`

2. **"Authentication failed" error**:
   - **Gmail/Outlook**: Make sure you're using an App Password, NOT your regular password
   - Verify 2FA is enabled
   - Double-check the password (no extra spaces)
   - Ensure `SMTP_USERNAME` is your full email address

3. **"Connection timeout" or "Connection refused"**:
   - Check `SMTP_HOST` and `SMTP_PORT` are correct
   - Verify firewall/network allows outbound SMTP connections
   - Try port 465 with `SMTP_USE_TLS=false` (for SSL instead of STARTTLS)

4. **Email not received**:
   - Check spam/junk folder
   - Verify recipient email address is correct
   - Check sender email reputation (new accounts may be flagged)
   - For Gmail: Check "Sent" folder to see if email was actually sent

5. **"Module not found: aiosmtplib"**:
   ```bash
   pip install aiosmtplib email-validator
   ```

6. **Docker environment variables not loading**:
   - Ensure `.env` file is in the same directory as `docker-compose.yml`
   - Verify environment variables are listed in `docker-compose.yml`
   - Restart containers: `docker-compose down && docker-compose up -d`

#### Testing SMTP Connection Manually:

You can test SMTP connection using Python:

```python
import aiosmtplib
import asyncio

async def test_smtp():
    async with aiosmtplib.SMTP(
        hostname="smtp.gmail.com",
        port=587,
        use_tls=False
    ) as smtp:
        await smtp.starttls()
        await smtp.login("your_email@gmail.com", "your_app_password")
        print("SMTP connection successful!")

asyncio.run(test_smtp())
```

### Step 9: Production Considerations

For production use, consider:

1. **Use a dedicated email service**:
   - SendGrid (free tier: 100 emails/day)
   - Mailgun (free tier: 5,000 emails/month)
   - AWS SES (very affordable)
   - Postmark (great deliverability)

2. **Environment variable security**:
   - Never commit `.env` files to version control
   - Use secrets management (AWS Secrets Manager, HashiCorp Vault, etc.)
   - Use different credentials for dev/staging/production

3. **Rate limiting**:
   - Implement rate limiting for email sending
   - Add retry logic with exponential backoff
   - Monitor email sending quotas

4. **Email validation**:
   - Validate email addresses before sending
   - Handle bounce backs and invalid addresses
   - Implement email queue for high volume

## Quick Reference: Environment Variables

```env
# Required
SMTP_HOST=smtp.gmail.com
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM_EMAIL=your_email@gmail.com

# Optional (with defaults)
SMTP_PORT=587
SMTP_FROM_NAME=AI Customer Support
SMTP_USE_TLS=true
```

## Verification Checklist

- [ ] `.env` file created with all SMTP variables
- [ ] App password generated (for Gmail/Outlook)
- [ ] Environment variables added to `docker-compose.yml` (if using Docker)
- [ ] Backend service restarted
- [ ] Test email sent successfully via API docs
- [ ] Test email received in inbox
- [ ] Frontend can send emails successfully

## Support

If you continue to have issues:

1. Check backend logs for detailed error messages
2. Verify SMTP settings with your email provider's documentation
3. Test SMTP connection manually using the Python script above
4. Check that all required packages are installed


