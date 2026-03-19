# Doctor / Dentist Appointment Reminder Web App (MVP)

This repository now contains a starter MVP for your idea:

- Multi-company account model (a clinic/company with multiple users).
- Client profile management with contact and demographics.
- Appointment booking endpoints with overlapping slot prevention.
- Calendar UI starter page using FullCalendar.
- Configurable reminder setting (`reminder_days_before`) per company.
- Reminder job endpoint to send WhatsApp reminders (provider stub ready for Twilio/Meta integration).
- Client confirmation flow (YES/NO style) with decline reason and optional new date request.
- CSV/XLSX client import endpoint for address-book style bulk loading.

## Stack

- FastAPI
- SQLAlchemy + SQLite
- FullCalendar (CDN)

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/` for calendar starter UI
- `http://127.0.0.1:8000/docs` for API docs

## API highlights

- `POST /companies` - register clinic/company with reminder configuration.
- `POST /users` - add users to a company.
- `POST /clients` - create client profile.
- `POST /appointments` - create appointment with slot collision validation.
- `GET /appointments?company_id=...` - list appointments.
- `POST /appointments/confirm` - set attended/declined plus reason and requested new date.
- `POST /imports/clients?company_id=...` + file upload (`csv` or `xlsx`).
- `POST /jobs/send-reminders` - execute reminder job.

## WhatsApp integration

`app/services/reminders.py` has a `send_whatsapp` stub function.

To go production:

1. Integrate Twilio WhatsApp API or Meta WhatsApp Cloud API there.
2. Add webhook endpoint for incoming patient responses.
3. Verify incoming responses and map them to `appointments/confirm` logic.
4. Run reminder job via scheduler (e.g., cron, APScheduler, Celery beat).

## CSV/XLSX import format

Use headers:

- `full_name`
- `address`
- `date_of_birth` (`YYYY-MM-DD`)
- `mobile_phone`
- `email`

## Suggested next milestones

1. Add JWT authentication and RBAC.
2. Add timezone-safe scheduling and business hours constraints.
3. Add provider-specific booking pages.
4. Add audit logging + message templates per language.
5. Add React/Vue front-end for full UX (calendar + forms + dashboard).
