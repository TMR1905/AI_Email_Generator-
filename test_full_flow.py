"""
Test the full email processing flow
"""
from services.ai_service import generate_email_response
from services.email_sender import send_email


def test_full_flow():
    """Test the complete flow: AI generates response -> Email sender sends it"""

    print("=" * 60)
    print("Testing Full Email Auto-Response Flow")
    print("=" * 60)

    # Simulate an incoming email
    incoming_email = {
        "from": "customer@example.com",
        "subject": "Product Inquiry",
        "body": "Hi, I'm interested in your product. Can you tell me more about pricing and features?"
    }

    print("\n1. INCOMING EMAIL:")
    print(f"   From: {incoming_email['from']}")
    print(f"   Subject: {incoming_email['subject']}")
    print(f"   Body: {incoming_email['body']}")

    # Step 1: Generate AI response
    print("\n2. GENERATING AI RESPONSE...")
    ai_response = generate_email_response(
        email_subject=incoming_email['subject'],
        email_body=incoming_email['body'],
        sender_email=incoming_email['from']
    )

    print(f"\n   AI Generated Subject: {ai_response['subject']}")
    print(f"   AI Generated Body:\n   {ai_response['body']}")

    # Step 2: Send the email (in test mode, this will use mock if no credentials)
    print("\n3. SENDING EMAIL...")

    # For testing, you can set a test recipient or skip actual sending
    send_test = input("\n   Do you want to actually send a test email? (yes/no): ").lower()

    if send_test == 'yes':
        test_recipient = input("   Enter test recipient email: ")
        sent = send_email(
            recipient_email=test_recipient,
            subject=ai_response['subject'],
            body=ai_response['body']
        )

        if sent:
            print(f"\n   ✓ Email sent successfully to {test_recipient}")
        else:
            print("\n   ✗ Failed to send email (check credentials in .env)")
    else:
        print("\n   Skipped sending (test mode)")

    print("\n" + "=" * 60)
    print("Full flow test completed!")
    print("=" * 60)

    return ai_response


if __name__ == "__main__":
    test_full_flow()
