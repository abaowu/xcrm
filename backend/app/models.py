from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Column
from sqlalchemy.types import Text
from sqlmodel import Field, Relationship, SQLModel


class CustomerStatus(str, Enum):
    new_ = "new"
    contacted = "contacted"
    interested = "interested"
    registered = "registered"
    paused = "paused"
    lost = "lost"


class CommunicationChannel(str, Enum):
    email = "email"
    linkedin = "linkedin"
    phone = "phone"
    meeting = "meeting"
    other = "other"


class CommunicationOutcome(str, Enum):
    none = "none"
    no_response = "no_response"
    replied = "replied"
    meeting_booked = "meeting_booked"
    registered = "registered"
    declined = "declined"


class Customer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    university_or_club: Optional[str] = Field(default=None, description="学校/社团")
    linkedin_url: Optional[str] = None
    email: Optional[str] = Field(default=None, index=True)
    phone: Optional[str] = None
    other_contact: Optional[str] = Field(
        default=None,
        sa_column=Column(Text),
        description="其他联系方式",
    )
    notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    status: CustomerStatus = Field(default=CustomerStatus.new_)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    communications: list["Communication"] = Relationship(
        back_populates="customer",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    downloads: list["DownloadEvent"] = Relationship(
        back_populates="customer",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Communication(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customer.id", index=True)
    channel: CommunicationChannel = Field(default=CommunicationChannel.email)
    subject: Optional[str] = Field(default=None)
    summary: str = Field(
        sa_column=Column(Text),
        description="沟通内容概述，供记忆与复盘",
    )
    body_excerpt: Optional[str] = Field(
        default=None,
        sa_column=Column(Text),
        description="邮件正文或沟通原文摘录",
    )
    outcome: CommunicationOutcome = Field(default=CommunicationOutcome.none)
    communicated_at: datetime = Field(default_factory=datetime.utcnow)

    customer: Optional[Customer] = Relationship(back_populates="communications")


class DownloadEvent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customer.id", index=True)
    resource_name: str
    detail: Optional[str] = Field(default=None, sa_column=Column(Text))
    occurred_at: datetime = Field(default_factory=datetime.utcnow)

    customer: Optional[Customer] = Relationship(back_populates="downloads")


class ClubResearch(SQLModel, table=True):
    """Structured outreach intel for university entrepreneurship/tech clubs."""

    id: Optional[int] = Field(default=None, primary_key=True)

    country_code: str = Field(index=True)
    university_name: str = Field(index=True)
    university_official_url: Optional[str] = Field(default=None, sa_column=Column(Text))

    club_name: str = Field(index=True)
    club_website: str = Field(sa_column=Column(Text))

    leader_names: str = Field(sa_column=Column(Text))
    leader_roles: Optional[str] = Field(default=None, sa_column=Column(Text))

    contact_email: Optional[str] = Field(default=None, sa_column=Column(Text))
    linkedin_url: Optional[str] = Field(default=None, sa_column=Column(Text))

    source_urls: str = Field(sa_column=Column(Text))
    notes: Optional[str] = Field(default=None, sa_column=Column(Text))

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
