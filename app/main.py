from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from services.email_reader import GmailIMAPReader
from services.ai_service import generate_email_response
from services.email_sender import send_email
import uvicorn

app = FastAPI(title="AI Email Auto Responder")


class EmailResponse(BaseModel):
    recipient_email: str
    subject: str
    body: str
    ai_subject: str
    ai_body: str
    sent: bool


class ManualEmailRequest(BaseModel):
    recipient_email: str
    subject: str
    body: str


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "AI Email Auto Responder is running"}


@app.post("/process-emails")
def process_emails(limit: int = 5):
    """
    Read unread emails, generate AI responses, and send them.

    Args:
        limit: Maximum number of emails to process (default: 5)

    Returns:
        List of processed emails with their responses
    """
    try:
        responses = []

        # Read emails
        with GmailIMAPReader() as reader:
            emails = reader.fetch_unseen_emails(limit=limit)

            if not emails:
                return {"message": "No unread emails found", "processed": 0}

            # Process each email
            for email_data in emails:
                try:
                    # Generate AI response
                    ai_response = generate_email_response(
                        email_subject=email_data["subject"],
                        email_body=email_data["body"],
                        sender_email=email_data["from_email"]
                    )

                    # Send the response
                    sent = send_email(
                        recipient_email=email_data["from_email"],
                        subject=ai_response["subject"],
                        body=ai_response["body"]
                    )

                    responses.append({
                        "recipient_email": email_data["from_email"],
                        "original_subject": email_data["subject"],
                        "original_body": email_data["body"][:100] + "...",
                        "ai_subject": ai_response["subject"],
                        "ai_body": ai_response["body"][:200] + "...",
                        "sent": sent
                    })

                except Exception as e:
                    responses.append({
                        "recipient_email": email_data.get("from_email", "unknown"),
                        "error": str(e),
                        "sent": False
                    })

        return {
            "message": f"Processed {len(responses)} emails",
            "processed": len(responses),
            "responses": responses
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/test-response")
def test_response(request: ManualEmailRequest):
    """
    Test the full flow with a manual email (without actually reading from inbox).

    Returns the AI-generated response without sending it.
    """
    try:
        # Generate AI response
        ai_response = generate_email_response(
            email_subject=request.subject,
            email_body=request.body,
            sender_email=request.recipient_email
        )

        return {
            "original": {
                "from": request.recipient_email,
                "subject": request.subject,
                "body": request.body
            },
            "ai_response": {
                "subject": ai_response["subject"],
                "body": ai_response["body"]
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/send-test-email")
def send_test_email(request: ManualEmailRequest):
    """
    Send a test email directly (bypassing AI).
    """
    try:
        sent = send_email(
            recipient_email=request.recipient_email,
            subject=request.subject,
            body=request.body
        )

        return {
            "sent": sent,
            "recipient": request.recipient_email,
            "subject": request.subject
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
