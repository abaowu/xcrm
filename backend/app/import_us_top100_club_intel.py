from __future__ import annotations

import argparse
import json
from pathlib import Path

from sqlmodel import Session, select

from .database import engine, init_db
from .import_us_demo_school_clubs import ClubIntel, _read_csv_university_url, _upsert_rows
from .models import ClubResearch


def _existing_universities(session: Session) -> set[str]:
    rows = session.exec(select(ClubResearch.university_name)).all()
    return set(rows)


def main() -> None:
    p = argparse.ArgumentParser(description="Import top-100 US school club intel (skips universities already in DB).")
    p.add_argument(
        "--csv",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "workspace" / "list.csv",
        help="Path to workspace/list.csv",
    )
    p.add_argument(
        "--json",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "workspace" / "us_top100_club_intel.json",
        help="Path to workspace/us_top100_club_intel.json",
    )
    args = p.parse_args()

    raw = json.loads(args.json.read_text(encoding="utf-8"))
    init_db()
    with Session(engine) as session:
        have = _existing_universities(session)
        to_import: list[ClubIntel] = []
        skipped = 0
        for row in raw:
            uni = row["university_name"]
            if uni in have:
                skipped += 1
                continue
            uurl = _read_csv_university_url(args.csv, uni) or ""
            to_import.append(
                ClubIntel(
                    university_name=uni,
                    university_official_url=uurl,
                    club_name=row["club_name"],
                    club_website=row["club_website"],
                    leader_names=row["leader_names"],
                    leader_roles=row.get("leader_roles") or "",
                    contact_email=row.get("contact_email"),
                    linkedin_url=row.get("linkedin_url"),
                    source_urls=row["source_urls"],
                    notes=row.get("notes") or "",
                )
            )
        n = _upsert_rows(session, to_import) if to_import else 0
    print(f"Skipped {skipped} schools (already had any ClubResearch row for that university).")
    print(f"Upserted {n} new club research rows.")


if __name__ == "__main__":
    main()
