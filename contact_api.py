import os
import re
import smtplib
import ssl
from collections import deque
from email.errors import HeaderParseError
from email.headerregistry import Address
from email.message import EmailMessage
from html import escape
from threading import Lock
from time import monotonic
from urllib.parse import quote

from dotenv import load_dotenv
from flask import Flask, jsonify, request


load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
allowed_origins = {
    origin.strip()
    for origin in os.getenv(
        "CONTACT_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,https://polishettivamshi.github.io",
    ).split(",")
    if origin.strip()
}

# Bound SMTP attempts across the process, including attempts that fail.
attempts = deque()
attempt_lock = Lock()


def reserve_delivery():
    with attempt_lock:
        now = monotonic()
        while attempts and now - attempts[0] >= 3600:
            attempts.popleft()
        if len(attempts) >= 20:
            return False
        attempts.append(now)
        return True


def build_email(name, email, message, sender, recipient, sender_name):
    mail = EmailMessage()
    mail["Subject"] = "New portfolio inquiry"
    mail["From"] = Address(display_name=sender_name, addr_spec=sender)
    mail["To"] = Address(addr_spec=recipient)
    mail["Reply-To"] = Address(addr_spec=email)
    mail.set_content(f"New portfolio inquiry\n\nFrom: {name} <{email}>\n\n{message}")
    safe_message = escape(message).replace("\n", "<br>\n")
    reply_url = f"mailto:{quote(email, safe='@')}?subject=Re%3A%20New%20portfolio%20inquiry"
    mail.add_alternative(
        f"""<!doctype html>
<html lang="en">
<head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="margin:0;background:#070d14;color:#e8f6f6;font-family:Arial,sans-serif">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#070d14">
    <tr><td align="center" style="padding:20px 12px">
      <table role="presentation" width="100%" cellspacing="0" cellpadding="0"
             style="max-width:600px;background:#101b25;border:1px solid #176267;border-radius:12px;text-align:left">
        <tr><td style="padding:24px;border-top:4px solid #00d1d1;border-bottom:1px solid #29434d">
          <p style="margin:0;color:#52e4e4;font-size:14px;font-weight:bold">Vamshi Polishetti Portfolio</p>
          <h1 style="margin:8px 0 0;font-size:26px;line-height:1.2;color:#fff">New portfolio inquiry</h1>
        </td></tr>
        <tr><td style="padding:24px;color:#e8f6f6">
          <p style="margin:0 0 6px;color:#aac5c9;font-size:14px">From</p>
          <p style="margin:0;font-size:18px;font-weight:bold;overflow-wrap:anywhere">{escape(name)}</p>
          <p style="margin:4px 0 20px;color:#aac5c9;overflow-wrap:anywhere">{escape(email)}</p>
          <table role="presentation" width="100%" cellspacing="0" cellpadding="16"
                 style="background:#07121b;border:1px solid #29434d;border-radius:8px;table-layout:fixed">
            <tr><td style="color:#e8f6f6">
              <p style="margin:0 0 8px;color:#52e4e4;font-weight:bold">Message</p>
              <p style="margin:0;line-height:1.65;overflow-wrap:anywhere;word-wrap:break-word">{safe_message}</p>
            </td></tr>
          </table>
          <p style="margin:24px 0 0">
            <a href="{reply_url}" style="display:inline-block;padding:12px 18px;border-radius:8px;background:#00d1d1;color:#06171b;font-weight:bold;text-decoration:none">Reply to sender</a>
          </p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>""",
        subtype="html",
    )
    return mail


def deliver_email(mail, username, password):
    if os.getenv("MAILER", "smtp").lower() != "smtp" or (
        os.getenv("MAIL_ENCRYPTION", "tls").lower() != "tls"
        or os.getenv("SMTP_USE_TLS", "true").lower() != "true"
    ):
        raise ValueError("SMTP with STARTTLS is required")

    with smtplib.SMTP(
        os.getenv("MAIL_HOST", "smtp.gmail.com"),
        int(os.getenv("MAIL_PORT", "587")),
        timeout=10,
    ) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(username, password)
        smtp.send_message(mail)


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")
    response.vary.add("Origin")
    if origin in allowed_origins:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.post("/send-email")
def send_email():
    origin = request.headers.get("Origin")
    if origin and origin not in allowed_origins:
        return jsonify(success=False, message="This website cannot send messages here."), 403

    data = request.get_json(silent=True)
    limits = {"name": 100, "email": 254, "message": 3000}
    if not isinstance(data, dict) or any(
        not isinstance(data.get(field), str) or not 1 <= len(data[field].strip()) <= limit
        for field, limit in limits.items()
    ):
        return jsonify(success=False, message="Enter your name, email, and a message up to 3000 characters."), 400

    name, email, message = (data[field].strip() for field in limits)
    if not re.fullmatch(r"[^\s<>@]+@[^\s<>@]+\.[^\s<>@]+", email) or not email.isascii():
        return jsonify(success=False, message="Enter a valid reply email address."), 400
    try:
        Address(addr_spec=email)
    except (HeaderParseError, ValueError):
        return jsonify(success=False, message="Enter a valid reply email address."), 400

    username = os.getenv("MAIL_USERNAME", "")
    password = "".join(os.getenv("MAIL_PASSWORD", "").split())
    if not username or not password:
        return jsonify(success=False, message="Email delivery is unavailable. Please try again later."), 503
    if not reserve_delivery():
        return jsonify(success=False, message="The form is busy. Please try again later."), 429

    try:
        mail = build_email(
            name, email, message, os.getenv("MAIL_FROM") or username,
            os.getenv("EMAIL_TO") or username,
            os.getenv("MAIL_FROM_NAME") or "Vamshi Polishetti Portfolio",
        )
        deliver_email(mail, username, password)
    except (HeaderParseError, OSError, ValueError) as error:
        app.logger.warning("Contact email delivery failed (%s)", type(error).__name__)
        return jsonify(success=False, message="Your message could not be sent. Please try again later."), 502

    return jsonify(success=True, message="Thanks for reaching out. Your message was sent.")
