# AI Email Auto Responder - Architecture

## Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                          INCOMING EMAIL                         │
│                    (Someone emails you)                         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      1. EMAIL READER                            │
│                  (services/email_reader.py)                     │
│                                                                 │
│  • Connects to Gmail IMAP (imap.gmail.com:993)                │
│  • Fetches UNSEEN emails                                       │
│  • Extracts: subject, body, sender email                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       2. AI SERVICE                             │
│                   (services/ai_service.py)                      │
│                                                                 │
│  • Takes: email subject, body, sender                          │
│  • Calls OpenAI API (gpt-4o-mini)                             │
│  • Generates professional response                             │
│  • Returns: response subject & body                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      3. EMAIL SENDER                            │
│                  (services/email_sender.py)                     │
│                                                                 │
│  • Formats email with MIME                                     │
│  • Connects to Gmail SMTP (smtp.gmail.com:587)                │
│  • Sends response back to original sender                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       RESPONSE SENT!                            │
│              (Original sender receives AI reply)                │
└─────────────────────────────────────────────────────────────────┘
```

## API Layer (FastAPI)

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI Server                           │
│                        (app/main.py)                            │
│                                                                 │
│  Endpoints:                                                     │
│  • GET  /              → Health check                          │
│  • POST /test-response → Test AI (no sending)                  │
│  • POST /send-test-email → Test email sending                  │
│  • POST /process-emails → FULL FLOW (read → AI → send)        │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### Email Reader (IMAP)
- **Protocol:** IMAP over SSL
- **Port:** 993
- **Features:**
  - Reads unread emails only
  - Handles encoding (UTF-8, etc.)
  - Extracts plain text from multipart emails

### AI Service (OpenAI)
- **Model:** gpt-4o-mini
- **Temperature:** 0.7 (balanced creativity/consistency)
- **Features:**
  - Professional tone
  - Addresses sender's questions
  - Formats as SUBJECT: / BODY:

### Email Sender (SMTP)
- **Protocol:** SMTP with STARTTLS
- **Port:** 587
- **Features:**
  - MIME multipart formatting
  - Secure TLS connection
  - Error handling & validation

## Data Flow

```python
# 1. Email comes in
{
    "from": "john@example.com",
    "subject": "Meeting Request",
    "body": "Can we meet tomorrow?"
}

# 2. AI generates response
{
    "subject": "Re: Meeting Request",
    "body": "Thank you for reaching out. I'd be happy to meet..."
}

# 3. Response sent back to john@example.com
```

## Testing Strategy

1. **Unit Tests** - Test each component separately
   - `tests/test_ai_service.py`
   - `tests/test_email_sender.py`

2. **Integration Test** - Test components together
   - `test_full_flow.py`

3. **API Tests** - Test via HTTP endpoints
   - Use FastAPI `/docs` interface
   - Or use cURL/Postman

## Environment Variables Required

```bash
OPENAI_API_KEY=sk-...           # OpenAI API key
GMAIL_EMAIL=you@gmail.com        # Your Gmail address
GMAIL_PASSWORD=xxxx xxxx xxxx    # Gmail App Password (16 chars)
```

## Future Enhancements

- [ ] Add Celery for background processing
- [ ] Database to track processed emails
- [ ] Custom response templates
- [ ] Email filtering (spam detection)
- [ ] Multi-account support
- [ ] Webhook triggers
