import pytest
from unittest.mock import patch, MagicMock
from services.email_sender import send_email
import os


def test_send_email_missing_credentials():
    """Test that send_email fails when credentials are missing."""
    with patch.dict(os.environ, {}, clear=True):
        # Clear environment variables
        result = send_email(
            recipient_email="test@example.com",
            subject="Test Subject",
            body="Test body"
        )
        assert result is False


@patch('services.email_sender.smtplib.SMTP')
def test_send_email_success(mock_smtp):
    """Test successful email sending."""
    # Mock the SMTP connection
    mock_server = MagicMock()
    mock_smtp.return_value = mock_server

    with patch.dict(os.environ, {
        'GMAIL_EMAIL': 'test@gmail.com',
        'GMAIL_PASSWORD': 'testpassword'
    }):
        result = send_email(
            recipient_email="recipient@example.com",
            subject="Test Subject",
            body="This is a test email body."
        )

        assert result is True
        mock_smtp.assert_called_once_with('smtp.gmail.com', 587)
        mock_server.starttls.assert_called_once()
        mock_server.login.assert_called_once_with('test@gmail.com', 'testpassword')
        mock_server.sendmail.assert_called_once()
        mock_server.quit.assert_called_once()


@patch('services.email_sender.smtplib.SMTP')
def test_send_email_connection_failure(mock_smtp):
    """Test email sending when SMTP connection fails."""
    mock_smtp.side_effect = Exception("Connection failed")

    with patch.dict(os.environ, {
        'GMAIL_EMAIL': 'test@gmail.com',
        'GMAIL_PASSWORD': 'testpassword'
    }):
        result = send_email(
            recipient_email="recipient@example.com",
            subject="Test Subject",
            body="Test body"
        )

        assert result is False


@patch('services.email_sender.smtplib.SMTP')
def test_send_email_login_failure(mock_smtp):
    """Test email sending when login fails."""
    mock_server = MagicMock()
    mock_server.login.side_effect = Exception("Authentication failed")
    mock_smtp.return_value = mock_server

    with patch.dict(os.environ, {
        'GMAIL_EMAIL': 'test@gmail.com',
        'GMAIL_PASSWORD': 'wrongpassword'
    }):
        result = send_email(
            recipient_email="recipient@example.com",
            subject="Test Subject",
            body="Test body"
        )

        assert result is False


@patch('services.email_sender.smtplib.SMTP')
def test_send_email_with_special_characters(mock_smtp):
    """Test email sending with special characters in subject and body."""
    mock_server = MagicMock()
    mock_smtp.return_value = mock_server

    with patch.dict(os.environ, {
        'GMAIL_EMAIL': 'test@gmail.com',
        'GMAIL_PASSWORD': 'testpassword'
    }):
        result = send_email(
            recipient_email="recipient@example.com",
            subject="Test: Special chars! @#$%",
            body="Body with emojis and special chars: 😊 © ® ™"
        )

        assert result is True
        mock_server.sendmail.assert_called_once()


@patch('services.email_sender.smtplib.SMTP')
def test_send_email_message_structure(mock_smtp):
    """Test that the email message is properly structured."""
    mock_server = MagicMock()
    mock_smtp.return_value = mock_server

    recipient = "recipient@example.com"
    subject = "Test Subject"
    body = "Test body content"

    with patch.dict(os.environ, {
        'GMAIL_EMAIL': 'test@gmail.com',
        'GMAIL_PASSWORD': 'testpassword'
    }):
        send_email(recipient, subject, body)

        # Get the message that was sent
        call_args = mock_server.sendmail.call_args
        sender_arg = call_args[0][0]
        recipient_arg = call_args[0][1]
        message_arg = call_args[0][2]

        assert sender_arg == 'test@gmail.com'
        assert recipient_arg == recipient
        assert subject in message_arg
        assert body in message_arg
        assert 'From: test@gmail.com' in message_arg
        assert f'To: {recipient}' in message_arg


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
