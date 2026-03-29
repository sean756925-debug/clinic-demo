"""
Email service — sends appointment reminders to parents.
If mail_enabled=False in config, silently skips sending (useful for dev).
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import date

from app.config import settings

DAY_ZH = {
    "Monday": "週一", "Tuesday": "週二", "Wednesday": "週三",
    "Thursday": "週四", "Friday": "週五", "Saturday": "週六", "Sunday": "週日",
}


def _build_html(
    baby_name: str,
    birth_date: date,
    full_moon_date: date,
    appointments: list[dict],
    view_url: str,
) -> str:
    rows = ""
    for a in sorted(appointments, key=lambda x: x["appointment_date"]):
        d = a["appointment_date"]
        day_zh = DAY_ZH.get(a["day_of_week"], a["day_of_week"])
        slot = a["time_slot"] if a["time_slot"] != "walk-in" else "現場掛號"
        rows += f"""
        <tr>
          <td style="padding:8px;border:1px solid #e5e7eb;">{d} {day_zh}</td>
          <td style="padding:8px;border:1px solid #e5e7eb;">{a['doctor']}</td>
          <td style="padding:8px;border:1px solid #e5e7eb;">{a['exam_type']}</td>
          <td style="padding:8px;border:1px solid #e5e7eb;">{slot}</td>
        </tr>"""

    return f"""
    <html><body style="font-family:sans-serif;color:#111;max-width:600px;margin:auto;">
      <h2 style="color:#1d4ed8;">🍼 {baby_name} 的兒超預約提醒</h2>
      <p>出生日期：<strong>{birth_date}</strong></p>
      <p style="background:#fef9c3;border:1px solid #fde047;padding:12px;border-radius:8px;">
        滿月日：<strong>{full_moon_date}</strong> → 預約從此日起算
      </p>
      <h3>預約清單</h3>
      <table style="border-collapse:collapse;width:100%;font-size:14px;">
        <thead style="background:#eff6ff;">
          <tr>
            <th style="padding:8px;border:1px solid #e5e7eb;">日期</th>
            <th style="padding:8px;border:1px solid #e5e7eb;">醫師</th>
            <th style="padding:8px;border:1px solid #e5e7eb;">項目</th>
            <th style="padding:8px;border:1px solid #e5e7eb;">時間</th>
          </tr>
        </thead>
        <tbody>{rows}</tbody>
      </table>
      <p style="margin-top:24px;">
        <a href="{view_url}" style="background:#1d4ed8;color:#fff;padding:10px 20px;border-radius:6px;text-decoration:none;">
          查看完整預約
        </a>
      </p>
      <p style="color:#6b7280;font-size:12px;margin-top:24px;">
        此連結可讓您隨時查看預約狀況，請勿外流。<br>
        如有疑問請聯繫診所護理師。
      </p>
    </body></html>
    """


def send_appointment_email(
    to_email: str,
    baby_name: str,
    birth_date: date,
    full_moon_date: date,
    appointments: list[dict],
    view_token: str,
) -> bool:
    """
    Send appointment summary email to parent.
    Returns True if sent, False if skipped (mail disabled) or on error.
    """
    if not settings.mail_enabled or not settings.mail_username:
        print(f"[EMAIL SKIP] Would send to {to_email} for baby {baby_name}")
        return False

    view_url = f"{settings.frontend_url}/view/{view_token}"
    html = _build_html(baby_name, birth_date, full_moon_date, appointments, view_url)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"【兒超預約】{baby_name} 的看診時間提醒"
    msg["From"] = f"{settings.mail_from_name} <{settings.mail_from}>"
    msg["To"] = to_email
    msg.attach(MIMEText(html, "html", "utf-8"))

    try:
        with smtplib.SMTP(settings.mail_server, settings.mail_port) as smtp:
            smtp.ehlo()
            if settings.mail_starttls:
                smtp.starttls()
            smtp.login(settings.mail_username, settings.mail_password)
            smtp.sendmail(settings.mail_from, to_email, msg.as_string())
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send to {to_email}: {e}")
        return False
