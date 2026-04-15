from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel

from .models import (
    CommunicationChannel,
    CommunicationOutcome,
    CustomerStatus,
)


class CustomerCreate(SQLModel):
    name: str
    university_or_club: Optional[str] = None
    linkedin_url: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    other_contact: Optional[str] = None
    notes: Optional[str] = None
    status: CustomerStatus = CustomerStatus.new_


class CustomerUpdate(SQLModel):
    name: Optional[str] = None
    university_or_club: Optional[str] = None
    linkedin_url: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    other_contact: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[CustomerStatus] = None


class CommunicationCreate(SQLModel):
    channel: CommunicationChannel = CommunicationChannel.email
    subject: Optional[str] = None
    summary: str
    body_excerpt: Optional[str] = None
    outcome: CommunicationOutcome = CommunicationOutcome.none
    communicated_at: Optional[datetime] = None


class CommunicationUpdate(SQLModel):
    channel: Optional[CommunicationChannel] = None
    subject: Optional[str] = None
    summary: Optional[str] = None
    body_excerpt: Optional[str] = None
    outcome: Optional[CommunicationOutcome] = None
    communicated_at: Optional[datetime] = None


class DownloadCreate(SQLModel):
    resource_name: str
    detail: Optional[str] = None
    occurred_at: Optional[datetime] = None


class DownloadUpdate(SQLModel):
    resource_name: Optional[str] = None
    detail: Optional[str] = None
    occurred_at: Optional[datetime] = None
