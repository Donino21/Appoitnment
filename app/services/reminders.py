from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Appointment, Company, ReminderLog


def build_whatsapp_message(appointment: Appointment) -> str:
    starts = appointment.starts_at.strftime("%A %Y-%m-%d %H:%M")
    return (
        f"Hello, this is a reminder for your appointment on {starts}. "
        "Please reply YES if you will attend or NO if you cannot attend."
    )


def send_whatsapp(phone_number: str, message: str) -> str:
    # Integrate Twilio or Meta WhatsApp Cloud API here.
    # Returning a synthetic provider id for now.
    print(f"Sending WhatsApp to {phone_number}: {message}")
    return f"wa_{uuid4()}"


def run_reminder_job(db: Session) -> int:
    now = datetime.utcnow()
    sent_count = 0

    companies = db.scalars(select(Company)).all()
    for company in companies:
        target_day = now + timedelta(days=company.reminder_days_before)
        day_start = datetime(target_day.year, target_day.month, target_day.day)
        day_end = day_start + timedelta(days=1)

        appointments = db.scalars(
            select(Appointment)
            .where(Appointment.company_id == company.id)
            .where(Appointment.starts_at >= day_start)
            .where(Appointment.starts_at < day_end)
            .where(Appointment.reminder_sent.is_(False))
            .where(Appointment.status == "scheduled")
        ).all()

        for appt in appointments:
            message = build_whatsapp_message(appt)
            message_id = send_whatsapp(appt.client.mobile_phone, message)
            appt.reminder_sent = True
            db.add(ReminderLog(appointment_id=appt.id, provider_message_id=message_id))
            sent_count += 1

    db.commit()
    return sent_count
