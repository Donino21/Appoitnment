from hashlib import sha256

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Appointment, Client, Company, User
from app.schemas import (
    AppointmentCreate,
    AppointmentOut,
    ClientCreate,
    ClientOut,
    CompanyCreate,
    CompanyOut,
    ConfirmationPayload,
    UserCreate,
    UserOut,
)
from app.services.imports import parse_csv, parse_excel
from app.services.reminders import run_reminder_job

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Medical Appointment Reminder API", version="0.1.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def home():
    return FileResponse("app/static/index.html")


@app.post("/companies", response_model=CompanyOut)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    company = Company(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@app.post("/users", response_model=UserOut)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    company = db.get(Company, payload.company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        company_id=payload.company_id,
        full_name=payload.full_name,
        email=payload.email,
        password_hash=sha256(payload.password.encode("utf-8")).hexdigest(),
        is_admin=payload.is_admin,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/clients", response_model=ClientOut)
def create_client(payload: ClientCreate, db: Session = Depends(get_db)):
    company = db.get(Company, payload.company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    client = Client(**payload.model_dump())
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


@app.post("/appointments", response_model=AppointmentOut)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)):
    if payload.starts_at >= payload.ends_at:
        raise HTTPException(status_code=400, detail="Invalid time range")

    client = db.get(Client, payload.client_id)
    if not client or client.company_id != payload.company_id:
        raise HTTPException(status_code=404, detail="Client not found for company")

    overlap = db.scalar(
        select(Appointment)
        .where(Appointment.company_id == payload.company_id)
        .where(Appointment.provider_name == payload.provider_name)
        .where(Appointment.starts_at < payload.ends_at)
        .where(Appointment.ends_at > payload.starts_at)
        .where(Appointment.status == "scheduled")
    )
    if overlap:
        raise HTTPException(status_code=409, detail="Time slot already booked")

    appointment = Appointment(**payload.model_dump())
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@app.get("/appointments", response_model=list[AppointmentOut])
def list_appointments(company_id: int, db: Session = Depends(get_db)):
    return db.scalars(
        select(Appointment).where(Appointment.company_id == company_id).order_by(Appointment.starts_at)
    ).all()


@app.post("/appointments/confirm")
def confirm_appointment(payload: ConfirmationPayload, db: Session = Depends(get_db)):
    appt = db.get(Appointment, payload.appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if payload.going:
        appt.client_confirmation = "confirmed"
        appt.status = "scheduled"
        appt.decline_reason = None
        appt.requested_new_date = None
    else:
        appt.client_confirmation = "declined"
        appt.status = "cancelled"
        appt.decline_reason = payload.decline_reason
        appt.requested_new_date = payload.requested_new_date

    db.add(appt)
    db.commit()
    return {"status": appt.client_confirmation}


@app.post("/imports/clients")
async def import_clients(
    company_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    content = await file.read()
    if file.filename.endswith(".csv"):
        rows = parse_csv(content)
    elif file.filename.endswith(".xlsx"):
        rows = parse_excel(content)
    else:
        raise HTTPException(status_code=400, detail="Only csv or xlsx files are supported")

    created = 0
    for row in rows:
        if not row.get("full_name") or not row.get("mobile_phone"):
            continue
        db.add(
            Client(
                company_id=company_id,
                full_name=row.get("full_name"),
                address=row.get("address"),
                date_of_birth=row.get("date_of_birth"),
                mobile_phone=row.get("mobile_phone"),
                email=row.get("email"),
            )
        )
        created += 1

    db.commit()
    return {"created": created}


@app.post("/jobs/send-reminders")
def trigger_reminders(db: Session = Depends(get_db)):
    sent_count = run_reminder_job(db)
    return {"sent": sent_count}
