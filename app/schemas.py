from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CompanyCreate(BaseModel):
    name: str
    whatsapp_sender: str | None = None
    reminder_days_before: int = Field(default=2, ge=1, le=30)


class CompanyOut(CompanyCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class UserCreate(BaseModel):
    company_id: int
    full_name: str
    email: EmailStr
    password: str
    is_admin: bool = False


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    full_name: str
    email: EmailStr
    is_admin: bool


class ClientCreate(BaseModel):
    company_id: int
    full_name: str
    address: str | None = None
    date_of_birth: date | None = None
    mobile_phone: str
    email: EmailStr | None = None


class ClientOut(ClientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class AppointmentCreate(BaseModel):
    company_id: int
    client_id: int
    provider_name: str
    starts_at: datetime
    ends_at: datetime


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    client_id: int
    provider_name: str
    starts_at: datetime
    ends_at: datetime
    status: str
    reminder_sent: bool
    client_confirmation: str
    decline_reason: str | None
    requested_new_date: datetime | None


class ConfirmationPayload(BaseModel):
    appointment_id: int
    going: bool
    decline_reason: str | None = None
    requested_new_date: datetime | None = None
