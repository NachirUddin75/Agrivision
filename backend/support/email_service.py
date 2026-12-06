import html
import os
import requests
from django.conf import settings
from django.utils import timezone


BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"
BREVO_SENDER_NAME = "Agrivision"
CONTACT_RECIPIENT_EMAIL = "agrivision.new.official@gmail.com"


def send_contact_us_email(email, title, address, description):
    api_key = os.getenv("BREVO_API_KEY", "").strip()
    submitted_at = timezone.localtime(timezone.now()).strftime("%d %b %Y, %I:%M %p %Z")

    safe_email = html.escape(email)
    safe_title = html.escape(title)
    safe_address = html.escape(address)
    safe_description = html.escape(description).replace("\n", "<br>")

    if not api_key:
        if settings.DEBUG:
            print("\n=== AGRIVISION CONTACT US EMAIL (development only) ===")
            print("To:", CONTACT_RECIPIENT_EMAIL)
            print("From (Reply-To):", email)
            print("Title:", title)
            print("Address:", address)
            print("Description:", description)
            print("Submitted:", submitted_at)
            print("=== END CONTACT US EMAIL ===\n")
            return True
        return False

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>New Contact Us Message — Agrivision</title>
</head>
<body style="margin:0; padding:0; background:#f0f7f2; font-family:'Segoe UI',Arial,Helvetica,sans-serif; color:#1e293b;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#f0f7f2; padding:32px 16px;">
        <tr>
            <td align="center">
                <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:620px; background:#ffffff; border-radius:18px; overflow:hidden; box-shadow:0 12px 32px rgba(20,83,45,0.12); border:1px solid #dcfce7;">
                    <!-- HEADER -->
                    <tr>
                        <td style="background:linear-gradient(135deg,#14532d 0%,#2e7d32 100%); padding:34px 32px; text-align:center; color:#ffffff;">
                            <div style="display:inline-block; width:56px; height:56px; line-height:56px; border-radius:16px; background:rgba(255,255,255,0.16); font-size:30px; margin-bottom:12px;">
                                🌱
                            </div>
                            <h1 style="margin:0; font-size:26px; font-weight:700; letter-spacing:-0.3px;">
                                Agrivision
                            </h1>
                            <p style="margin:6px 0 0; font-size:12px; letter-spacing:2px; text-transform:uppercase; color:#bbf7d0; font-weight:600;">
                                New Contact Us Inquiry
                            </p>
                        </td>
                    </tr>

                    <!-- INTRO BANNER -->
                    <tr>
                        <td style="padding:26px 32px 10px;">
                            <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:12px; padding:14px 18px;">
                                <p style="margin:0; font-size:14px; color:#166534; font-weight:600;">
                                    📩 You received a new message from the Agrivision Home Page.
                                </p>
                                <p style="margin:4px 0 0; font-size:12px; color:#4b5563;">
                                    Received on {submitted_at}
                                </p>
                            </div>
                        </td>
                    </tr>

                    <!-- DETAILS -->
                    <tr>
                        <td style="padding:14px 32px 28px;">
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border-collapse:separate; border-spacing:0 12px;">
                                <tr>
                                    <td style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:14px 18px;">
                                        <div style="font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:0.8px; color:#64748b; margin-bottom:4px;">
                                            ✉️ Email Address
                                        </div>
                                        <div style="font-size:15px; font-weight:600; color:#0f172a;">
                                            <a href="mailto:{safe_email}" style="color:#15803d; text-decoration:none;">{safe_email}</a>
                                        </div>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:14px 18px;">
                                        <div style="font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:0.8px; color:#64748b; margin-bottom:4px;">
                                            📌 Title / Subject
                                        </div>
                                        <div style="font-size:15px; font-weight:700; color:#0f172a;">
                                            {safe_title}
                                        </div>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:14px 18px;">
                                        <div style="font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:0.8px; color:#64748b; margin-bottom:4px;">
                                            📍 Address
                                        </div>
                                        <div style="font-size:14px; color:#1e293b; line-height:1.5;">
                                            {safe_address}
                                        </div>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="background:#f8fafc; border:1px solid #e2e8f0; border-left:4px solid #2e7d32; border-radius:12px; padding:16px 18px;">
                                        <div style="font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:0.8px; color:#64748b; margin-bottom:6px;">
                                            📝 Description
                                        </div>
                                        <div style="font-size:14px; color:#334155; line-height:1.7;">
                                            {safe_description}
                                        </div>
                                    </td>
                                </tr>
                            </table>

                            <div style="text-align:center; margin-top:18px;">
                                <a href="mailto:{safe_email}?subject=Re:%20{safe_title}" style="display:inline-block; background:#2e7d32; color:#ffffff; text-decoration:none; padding:12px 26px; border-radius:10px; font-size:14px; font-weight:700;">
                                    Reply to {safe_email} →
                                </a>
                            </div>
                        </td>
                    </tr>

                    <!-- FOOTER -->
                    <tr>
                        <td style="background:#072417; padding:18px 28px; text-align:center; color:#bbf7d0; font-size:12px;">
                            © Agrivision — Smart Farming • Soil Intelligence • Gemini AI
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""

    payload = {
        "sender": {
            "name": BREVO_SENDER_NAME,
            "email": CONTACT_RECIPIENT_EMAIL,
        },
        "to": [
            {
                "email": CONTACT_RECIPIENT_EMAIL,
                "name": "Agrivision Support",
            }
        ],
        "replyTo": {
            "email": email,
        },
        "subject": f"[Agrivision Contact] {title}",
        "htmlContent": html_content,
    }

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json",
    }

    try:
        response = requests.post(
            BREVO_API_URL,
            headers=headers,
            json=payload,
            timeout=15,
        )
        return response.status_code in [200, 201, 202]
    except requests.RequestException:
        return False
