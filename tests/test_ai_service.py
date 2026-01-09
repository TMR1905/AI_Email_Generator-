import pytest
from services.ai_service import generate_email_response, parse_ai_response


def test_generate_email_response():
    """Test that the AI service generates a response."""
    email_subject = "Meeting Request"
    email_body = "Hi, can we schedule a meeting for next week to discuss the project?"
    sender_email = "john@example.com"

    response = generate_email_response(email_subject, email_body, sender_email)

    assert response is not None
    assert "subject" in response
    assert "body" in response
    assert isinstance(response["subject"], str)
    assert isinstance(response["body"], str)
    assert len(response["subject"]) > 0
    assert len(response["body"]) > 0

    print(f"\nGenerated Subject: {response['subject']}")
    print(f"Generated Body: {response['body']}")


def test_parse_ai_response():
    """Test the response parser."""
    mock_response = """SUBJECT: Re: Meeting Request
BODY: Thank you for reaching out. I would be happy to meet next week.
Let me know what day works best for you.

Best regards"""

    result = parse_ai_response(mock_response)

    assert result["subject"] == "Re: Meeting Request"
    assert "Thank you for reaching out" in result["body"]
    assert len(result["body"]) > 0


def test_parse_ai_response_fallback():
    """Test parser with non-standard format."""
    mock_response = "This is just plain text without proper formatting"

    result = parse_ai_response(mock_response)

    assert result["subject"] == "Re: Your email"
    assert result["body"] == mock_response


def test_generate_response_with_question():
    """Test generating response to a question email."""
    email_subject = "Product Inquiry"
    email_body = "Do you have this product in stock?"
    sender_email = "customer@example.com"

    response = generate_email_response(email_subject, email_body, sender_email)

    assert response is not None
    assert len(response["subject"]) > 0
    assert len(response["body"]) > 0

    print(f"\nQuestion Response Subject: {response['subject']}")
    print(f"Question Response Body: {response['body']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
