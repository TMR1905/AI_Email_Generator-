# How to Test the Full Flow

## Overview

Your AI Email Auto Responder has 3 main components:
1. **Email Reader** (`email_reader.py`) - Reads emails from Gmail via IMAP
2. **AI Service** (`ai_service.py`) - Generates responses using OpenAI
3. **Email Sender** (`email_sender.py`) - Sends responses via Gmail SMTP

## Setup

1. **Create a `.env` file** with your credentials:
```bash
OPENAI_API_KEY=your_openai_api_key_here
GMAIL_EMAIL=your_email@gmail.com
GMAIL_PASSWORD=your_app_password_here
```

**Important:** For Gmail, you need an [App Password](https://myaccount.google.com/apppasswords), not your regular password.

## Testing Methods

### Method 1: Test Individual Components (Recommended First)

```bash
# Test AI service
python -m pytest tests/test_ai_service.py -v

# Test Email sender
python -m pytest tests/test_email_sender.py -v
```

### Method 2: Test Full Flow (Manual)

```bash
python test_full_flow.py
```

This will:
- Simulate an incoming email
- Generate an AI response
- Optionally send a test email

### Method 3: Test with FastAPI (Complete Integration)

Start the FastAPI server:
```bash
python -m uvicorn app.main:app --reload
```

Then open your browser to: http://localhost:8000/docs

**Available Endpoints:**

1. **GET /** - Health check
   ```
   http://localhost:8000/
   ```

2. **POST /test-response** - Test AI response generation (no sending)
   ```json
   {
     "recipient_email": "test@example.com",
     "subject": "Test Subject",
     "body": "Test email body"
   }
   ```

3. **POST /send-test-email** - Send a test email
   ```json
   {
     "recipient_email": "your_email@example.com",
     "subject": "Test Email",
     "body": "This is a test email from the auto responder"
   }
   ```

4. **POST /process-emails** - Process unread emails (FULL FLOW)
   ```
   http://localhost:8000/process-emails?limit=5
   ```
   This will:
   - Read up to 5 unread emails from your Gmail
   - Generate AI responses for each
   - Send the responses back

## Testing with cURL

```bash
# Test AI response generation
curl -X POST "http://localhost:8000/test-response" \
  -H "Content-Type: application/json" \
  -d '{"recipient_email":"test@example.com","subject":"Hello","body":"How are you?"}'

# Process real emails
curl -X POST "http://localhost:8000/process-emails?limit=3"
```

## Full Flow Example

1. **Someone sends you an email** to your Gmail
2. **Run the processor:**
   ```bash
   curl -X POST "http://localhost:8000/process-emails?limit=1"
   ```
3. **The system will:**
   - Read the unread email
   - Generate an AI response
   - Send the response back to the sender
   - Return a summary of what was processed

## Troubleshooting

- **"insufficient_quota" error**: Add credits to your OpenAI account
- **"Authentication failed"**: Make sure you're using a Gmail App Password
- **"No unread emails"**: Send yourself a test email first
- **Type errors**: Make sure all dependencies are installed: `pip install -r requierements.txt`
