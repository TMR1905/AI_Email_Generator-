from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_email_response(email_subject: str, email_body: str, sender_email: str):
    prompt = f"""Generate a professional response to this email.

    From: {sender_email}
    Subject: {email_subject}

    Email:
    {email_body}

    Provide your response in this format:
    SUBJECT: [response subject line]
    BODY: [response email body]"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional email assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )

        result = response.choices[0].message.content or ""
        return parse_ai_response(result)

    except Exception as e:
        print(f"Error: {e}")
        return {
            "subject": f"Re: {email_subject}",
            "body": "Thank you for your email. I will get back to you soon."
        }


def parse_ai_response(text: str):
    """Parse AI response into subject and body."""
    subject = ""
    body = ""

    lines = text.strip().split('\n')
    body_lines = []

    for line in lines:
        if line.startswith("SUBJECT:"):
            subject = line.replace("SUBJECT:", "").strip()
        elif line.startswith("BODY:"):
            body = line.replace("BODY:", "").strip()
        elif body or subject:
            body_lines.append(line)

    if body_lines:
        body = body + "\n" + "\n".join(body_lines)

    return {
        "subject": subject if subject else "Re: Your email",
        "body": body.strip() if body else text
    }
