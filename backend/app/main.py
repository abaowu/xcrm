from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, or_, select

from .database import engine, get_session, init_db
from .models import (
    ClubResearch,
    Communication,
    Customer,
    CustomerStatus,
    DownloadEvent,
)
from .schemas import (
    CommunicationCreate,
    CommunicationUpdate,
    CustomerCreate,
    CustomerUpdate,
    DownloadCreate,
    DownloadUpdate,
)

SessionDep = Annotated[Session, Depends(get_session)]


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="CRM Agent API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/stats")
def stats(session: SessionDep):
    from sqlmodel import func

    customers = session.exec(select(func.count(Customer.id))).one()
    comms = session.exec(select(func.count(Communication.id))).one()
    downloads = session.exec(select(func.count(DownloadEvent.id))).one()
    club_intel = session.exec(select(func.count(ClubResearch.id))).one()
    return {
        "customers": customers,
        "communications": comms,
        "downloads": downloads,
        "club_research": club_intel,
    }


@app.get("/api/club-research", response_model=list[ClubResearch])
def list_club_research(session: SessionDep):
    stmt = select(ClubResearch).order_by(ClubResearch.university_name.asc())
    return session.exec(stmt).all()


@app.get("/api/customers")
def list_customers(
    session: SessionDep,
    q: Optional[str] = None,
    status: Optional[str] = None,
):
    stmt = select(Customer).order_by(Customer.updated_at.desc())
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                Customer.name.like(like),
                Customer.email.like(like),
                Customer.university_or_club.like(like),
            )
        )
    if status:
        try:
            st = CustomerStatus(status)
        except ValueError as e:
            raise HTTPException(status_code=400, detail="invalid status") from e
        stmt = stmt.where(Customer.status == st)
    return session.exec(stmt).all()


@app.post("/api/customers", response_model=Customer)
def create_customer(payload: CustomerCreate, session: SessionDep):
    c = Customer.model_validate(payload)
    session.add(c)
    session.commit()
    session.refresh(c)
    return c


@app.get("/api/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: int, session: SessionDep):
    c = session.get(Customer, customer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Customer not found")
    return c


@app.patch("/api/customers/{customer_id}", response_model=Customer)
def update_customer(customer_id: int, payload: CustomerUpdate, session: SessionDep):
    c = session.get(Customer, customer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Customer not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(c, k, v)
    c.updated_at = datetime.utcnow()
    session.add(c)
    session.commit()
    session.refresh(c)
    return c


@app.delete("/api/customers/{customer_id}")
def delete_customer(customer_id: int, session: SessionDep):
    c = session.get(Customer, customer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Customer not found")
    session.delete(c)
    session.commit()
    return {"deleted": True}


@app.get("/api/customers/{customer_id}/communications", response_model=list[Communication])
def list_communications(customer_id: int, session: SessionDep):
    if not session.get(Customer, customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    stmt = (
        select(Communication)
        .where(Communication.customer_id == customer_id)
        .order_by(Communication.communicated_at.desc())
    )
    return session.exec(stmt).all()


@app.post("/api/customers/{customer_id}/communications", response_model=Communication)
def create_communication(
    customer_id: int,
    payload: CommunicationCreate,
    session: SessionDep,
):
    if not session.get(Customer, customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    when = payload.communicated_at or datetime.utcnow()
    row = Communication(
        customer_id=customer_id,
        channel=payload.channel,
        subject=payload.subject,
        summary=payload.summary,
        body_excerpt=payload.body_excerpt,
        outcome=payload.outcome,
        communicated_at=when,
    )
    session.add(row)
    cust = session.get(Customer, customer_id)
    if cust:
        cust.updated_at = datetime.utcnow()
        session.add(cust)
    session.commit()
    session.refresh(row)
    return row


@app.patch("/api/communications/{comm_id}", response_model=Communication)
def update_communication(comm_id: int, payload: CommunicationUpdate, session: SessionDep):
    row = session.get(Communication, comm_id)
    if not row:
        raise HTTPException(status_code=404, detail="Communication not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    session.add(row)
    cust = session.get(Customer, row.customer_id)
    if cust:
        cust.updated_at = datetime.utcnow()
        session.add(cust)
    session.commit()
    session.refresh(row)
    return row


@app.delete("/api/communications/{comm_id}")
def delete_communication(comm_id: int, session: SessionDep):
    row = session.get(Communication, comm_id)
    if not row:
        raise HTTPException(status_code=404, detail="Communication not found")
    session.delete(row)
    session.commit()
    return {"deleted": True}


@app.get("/api/customers/{customer_id}/downloads", response_model=list[DownloadEvent])
def list_downloads(customer_id: int, session: SessionDep):
    if not session.get(Customer, customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    stmt = (
        select(DownloadEvent)
        .where(DownloadEvent.customer_id == customer_id)
        .order_by(DownloadEvent.occurred_at.desc())
    )
    return session.exec(stmt).all()


@app.post("/api/customers/{customer_id}/downloads", response_model=DownloadEvent)
def create_download(customer_id: int, payload: DownloadCreate, session: SessionDep):
    if not session.get(Customer, customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    when = payload.occurred_at or datetime.utcnow()
    row = DownloadEvent(
        customer_id=customer_id,
        resource_name=payload.resource_name,
        detail=payload.detail,
        occurred_at=when,
    )
    session.add(row)
    cust = session.get(Customer, customer_id)
    if cust:
        cust.updated_at = datetime.utcnow()
        session.add(cust)
    session.commit()
    session.refresh(row)
    return row


@app.patch("/api/downloads/{download_id}", response_model=DownloadEvent)
def update_download(download_id: int, payload: DownloadUpdate, session: SessionDep):
    row = session.get(DownloadEvent, download_id)
    if not row:
        raise HTTPException(status_code=404, detail="Download not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


@app.delete("/api/downloads/{download_id}")
def delete_download(download_id: int, session: SessionDep):
    row = session.get(DownloadEvent, download_id)
    if not row:
        raise HTTPException(status_code=404, detail="Download not found")
    session.delete(row)
    session.commit()
    return {"deleted": True}


@app.get("/api/customers/{customer_id}/memory")
def customer_memory(customer_id: int, session: SessionDep):
    """按时间汇总沟通概述，便于外部 AI 拉取上下文。"""
    c = session.get(Customer, customer_id)
    if not c:
        raise HTTPException(status_code=404, detail="Customer not found")
    stmt = (
        select(Communication)
        .where(Communication.customer_id == customer_id)
        .order_by(Communication.communicated_at.asc())
    )
    rows = session.exec(stmt).all()
    lines = [
        f"[{x.communicated_at.isoformat()}] {x.channel.value} | "
        f"{x.subject or '(无主题)'} | outcome={x.outcome.value}\n{x.summary}"
        for x in rows
    ]
    profile = (
        f"客户: {c.name}\n"
        f"学校/社团: {c.university_or_club or '-'}\n"
        f"状态: {c.status.value}\n"
        f"LinkedIn: {c.linkedin_url or '-'}\n"
        f"邮箱: {c.email or '-'}\n"
        f"电话: {c.phone or '-'}\n"
        f"备注: {c.notes or '-'}\n"
    )
    return {
        "customer_id": customer_id,
        "profile_text": profile,
        "timeline": [
            {
                "at": x.communicated_at.isoformat(),
                "channel": x.channel.value,
                "subject": x.subject,
                "summary": x.summary,
                "outcome": x.outcome.value,
            }
            for x in rows
        ],
        "memory_plaintext": profile + "\n--- 沟通记录 ---\n" + "\n\n".join(lines),
    }
