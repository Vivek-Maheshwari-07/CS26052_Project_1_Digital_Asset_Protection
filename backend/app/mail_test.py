"""Check the email settings in backend/.env by sending one test code.

    venv\\Scripts\\python -m app.mail_test you@example.com

Prints what is configured (never the password) and either "Sent" or the exact SMTP error,
with a hint for the usual Gmail mistakes.
"""
import asyncio
import smtplib
import sys

from app.config import settings
from app.mailer import send_otp_email


def main() -> int:
    if len(sys.argv) != 2 or "@" not in sys.argv[1]:
        print("Usage: venv\\Scripts\\python -m app.mail_test you@example.com")
        return 2
    to = sys.argv[1]
    print(f"SMTP_HOST={settings.SMTP_HOST or '(empty)'}  SMTP_PORT={settings.SMTP_PORT}  SSL={settings.SMTP_USE_SSL}")
    print(f"SMTP_USER={settings.SMTP_USER or '(empty)'}  password set: {'yes' if settings.SMTP_PASSWORD else 'NO'}")
    if not settings.email_enabled:
        print("SMTP_HOST is empty, so no email can be sent. Fill in the SMTP_* lines in backend/.env first.")
        return 1
    try:
        asyncio.run(send_otp_email(to, "there", "123456", "signup"))
    except smtplib.SMTPAuthenticationError as e:
        print(f"Login refused: {e.smtp_code} {e.smtp_error!r}")
        print("Gmail: SMTP_PASSWORD must be a 16-letter App Password (not your normal password), "
              "and 2-Step Verification must be on for that account.")
        return 1
    except Exception as e:  # noqa: BLE001 - show whatever went wrong, plainly
        print(f"Could not send: {type(e).__name__}: {e}")
        print("Check SMTP_HOST/SMTP_PORT (Gmail: smtp.gmail.com, 587, SMTP_USE_SSL=false) and your internet connection.")
        return 1
    print(f"Sent. Look for a 'Provenance' code email at {to} (check Spam too).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
