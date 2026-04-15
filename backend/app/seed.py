from __future__ import annotations

import argparse
import random
from datetime import datetime, timedelta

from sqlmodel import Session, SQLModel, delete, select

from .database import engine, init_db
from .models import (
    ClubResearch,
    Communication,
    CommunicationChannel,
    CommunicationOutcome,
    Customer,
    CustomerStatus,
    DownloadEvent,
)


def _dt(days_ago: int, hour: int) -> datetime:
    return datetime.utcnow() - timedelta(days=days_ago, hours=(24 - hour))


def seed(*, force: bool, customers: int, seed_value: int) -> dict[str, int]:
    init_db()

    rng = random.Random(seed_value)

    with Session(engine) as session:
        existing = session.exec(select(Customer.id).limit(1)).first()
        if existing is not None and not force:
            return {"customers": 0, "communications": 0, "downloads": 0}

        if force:
            session.exec(delete(Communication))
            session.exec(delete(DownloadEvent))
            session.exec(delete(ClubResearch))
            session.exec(delete(Customer))
            session.commit()

        clubs = [
            ("MIT", "Robotics Club"),
            ("Stanford", "AI Society"),
            ("UC Berkeley", "Entrepreneurship Club"),
            ("UCLA", "International Students Association"),
            ("NYU", "Product Management Club"),
            ("University of Michigan", "Hackathon Club"),
            ("Georgia Tech", "Computer Science Club"),
            ("University of Texas at Austin", "Startup Club"),
            ("USC", "Business Analytics Club"),
            ("Harvard", "Tech Review Club"),
            ("Yale", "Innovation Lab Club"),
            ("Columbia", "Data Science Society"),
        ]

        status_pool = [
            CustomerStatus.new_,
            CustomerStatus.contacted,
            CustomerStatus.interested,
            CustomerStatus.registered,
            CustomerStatus.paused,
            CustomerStatus.lost,
        ]

        created_customers = 0
        created_comms = 0
        created_downloads = 0

        for i in range(customers):
            uni, club = clubs[i % len(clubs)]
            name = f"{club} ({uni})"
            cust = Customer(
                name=name,
                university_or_club=f"{uni} / {club}",
                linkedin_url=f"https://www.linkedin.com/school/{uni.lower().replace(' ', '-')}/",
                email=f"contact+{i}@{uni.lower().replace(' ', '')}.edu",
                phone=None if i % 3 else f"+1-555-01{i:02d}",
                other_contact="Instagram: @club_official" if i % 4 == 0 else None,
                notes="目标：与学生社团合作拉新；记录每轮沟通概述与下载行为。",
                status=rng.choice(status_pool),
            )
            session.add(cust)
            session.flush()
            created_customers += 1

            # Communications (2-5)
            comm_count = rng.randint(2, 5)
            for j in range(comm_count):
                ch = rng.choice(
                    [
                        CommunicationChannel.email,
                        CommunicationChannel.linkedin,
                        CommunicationChannel.meeting,
                        CommunicationChannel.other,
                    ]
                )
                outcome = rng.choice(
                    [
                        CommunicationOutcome.none,
                        CommunicationOutcome.no_response,
                        CommunicationOutcome.replied,
                        CommunicationOutcome.meeting_booked,
                        CommunicationOutcome.registered,
                        CommunicationOutcome.declined,
                    ]
                )
                subject = (
                    "合作提案：学生社团联合活动"
                    if ch in (CommunicationChannel.email, CommunicationChannel.linkedin)
                    else None
                )
                summary = (
                    f"第{j+1}轮触达：介绍产品与学生社团合作模式；"
                    f"对方关注点：报名流程/奖励机制/隐私；结果：{outcome.value}。"
                )
                body_excerpt = (
                    "Hi! 我们希望与贵社团合作，帮助同学快速注册并参与活动。"
                    if ch == CommunicationChannel.email
                    else None
                )
                session.add(
                    Communication(
                        customer_id=cust.id,  # type: ignore[arg-type]
                        channel=ch,
                        subject=subject,
                        summary=summary,
                        body_excerpt=body_excerpt,
                        outcome=outcome,
                        communicated_at=_dt(days_ago=(comm_count - j + i) % 14, hour=10 + (j % 6)),
                    )
                )
                created_comms += 1

            # Downloads (0-3)
            dl_count = rng.randint(0, 3)
            for j in range(dl_count):
                res = rng.choice(["Pitch Deck", "合作手册", "活动海报模板", "FAQ 文档", "注册链接说明"])
                session.add(
                    DownloadEvent(
                        customer_id=cust.id,  # type: ignore[arg-type]
                        resource_name=res,
                        detail="通过邮件链接下载" if j % 2 == 0 else "从落地页下载",
                        occurred_at=_dt(days_ago=(j + i) % 10, hour=12 + (j % 5)),
                    )
                )
                created_downloads += 1

            # Touch updated_at for sorting
            cust.updated_at = datetime.utcnow()
            session.add(cust)

        session.commit()
        return {
            "customers": created_customers,
            "communications": created_comms,
            "downloads": created_downloads,
        }

def clear_all() -> None:
    init_db()
    with Session(engine) as session:
        session.exec(delete(Communication))
        session.exec(delete(DownloadEvent))
        session.exec(delete(ClubResearch))
        session.exec(delete(Customer))
        session.commit()


def main() -> None:
    p = argparse.ArgumentParser(description="Seed local SQLite with test data.")
    p.add_argument("--force", action="store_true", help="Clear existing tables before seeding.")
    p.add_argument("--clear", action="store_true", help="Clear tables and exit (no seeding).")
    p.add_argument("--customers", type=int, default=20, help="Number of customers to create.")
    p.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    args = p.parse_args()

    if args.clear:
        clear_all()
        print("Database cleared.")
        return

    counts = seed(force=args.force, customers=args.customers, seed_value=args.seed)
    if sum(counts.values()) == 0:
        print("Seed skipped: existing data found (use --force to overwrite).")
        return
    print(
        "Seed complete:",
        f"{counts['customers']} customers, {counts['communications']} communications, {counts['downloads']} downloads",
    )


if __name__ == "__main__":
    main()

