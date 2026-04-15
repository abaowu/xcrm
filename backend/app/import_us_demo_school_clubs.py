from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from sqlmodel import Session, select

from .database import engine, init_db
from .models import ClubResearch


@dataclass(frozen=True)
class ClubIntel:
    university_name: str
    university_official_url: str
    club_name: str
    club_website: str
    leader_names: str
    leader_roles: str
    contact_email: str | None
    linkedin_url: str | None
    source_urls: str
    notes: str


def _read_csv_university_url(csv_path: Path, university_name: str) -> str | None:
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 3:
                continue
            country, name, url = row[0], row[1], row[2]
            if country == "US" and name == university_name:
                return url
    return None


def _upsert_rows(session: Session, rows: Iterable[ClubIntel]) -> int:
    from datetime import datetime as dt

    touched = 0
    for r in rows:
        existing = session.exec(
            select(ClubResearch).where(
                ClubResearch.university_name == r.university_name,
                ClubResearch.club_name == r.club_name,
            )
        ).first()
        if existing:
            existing.university_official_url = r.university_official_url
            existing.club_website = r.club_website
            existing.leader_names = r.leader_names
            existing.leader_roles = r.leader_roles
            existing.contact_email = r.contact_email
            existing.linkedin_url = r.linkedin_url
            existing.source_urls = r.source_urls
            existing.notes = r.notes
            existing.updated_at = dt.utcnow()
            session.add(existing)
        else:
            session.add(
                ClubResearch(
                    country_code="US",
                    university_name=r.university_name,
                    university_official_url=r.university_official_url,
                    club_name=r.club_name,
                    club_website=r.club_website,
                    leader_names=r.leader_names,
                    leader_roles=r.leader_roles,
                    contact_email=r.contact_email,
                    linkedin_url=r.linkedin_url,
                    source_urls=r.source_urls,
                    notes=r.notes,
                )
            )
        touched += 1
    session.commit()
    return touched


def build_rows(csv_path: Path) -> list[ClubIntel]:
    """
    Curated set of 10 well-known US schools present in workspace/list.csv.

    Club selection focuses on entrepreneurship / venture / innovation student orgs.
    Leadership names are taken from each org's official leadership page where possible.
    """

    schools = [
        "Massachusetts Institute of Technology",
        "Stanford University",
        "Harvard University",
        "Princeton University",
        "Yale University",
        "Columbia University",
        "New York University",
        "University of California, Berkeley",
        "University of California, Los Angeles",
        "University of Chicago",
    ]

    urls = {name: (_read_csv_university_url(csv_path, name) or "") for name in schools}

    rows: list[ClubIntel] = [
        ClubIntel(
            university_name="Massachusetts Institute of Technology",
            university_official_url=urls["Massachusetts Institute of Technology"],
            club_name="MIT Sloan Entrepreneurship Club",
            club_website="https://sloangroups.mit.edu/eclub/home/",
            leader_names="John Koury; Yoon Kim; Yiling Zhou; Chris Shao",
            leader_roles="Co-Presidents (listed on official leadership page)",
            contact_email="eclub.officers.mitsloan@mit.edu; eclub.officers@sloangroups.mit.edu",
            linkedin_url="https://www.linkedin.com/school/mit-sloan-school-of-management/",
            source_urls="https://sloangroups.mit.edu/eclub/leadership-team/|https://sloangroups.mit.edu/eclub/contact-us/|https://cdo.mit.edu/organizations/entrepreneurship-and-innovation-club/",
            notes="Sloan MBA club. Emails from Sloan CDO + SloanGroups contact pages. LinkedIn uses MIT Sloan’s official school page (no separate Sloan E-Club company page on the cited Sloan/MIT sources).",
        ),
        ClubIntel(
            university_name="Stanford University",
            university_official_url=urls["Stanford University"],
            club_name="BASES (Business Association of Stanford Entrepreneurial Students)",
            club_website="https://bases.stanford.edu/",
            leader_names="Commy Alizadeh; Sumedha Kethini",
            leader_roles="Co-Presidents (2025–26 executive team)",
            contact_email="commya@stanford.edu; sumedhak@stanford.edu",
            linkedin_url="https://www.linkedin.com/company/stanford-bases",
            source_urls="https://bases.stanford.edu/leadership|https://bases.stanford.edu/join|https://ecopreneurship.stanford.edu/resource/business-association-of-stanford-entrepreneurial-students-bases/",
            notes="Primary emails are the Co-Presidents listed on the BASES leadership page (same page asks external questions to go to them). General updates: BASES Digest / list signup on bases.stanford.edu/join.",
        ),
        ClubIntel(
            university_name="Harvard University",
            university_official_url=urls["Harvard University"],
            club_name="Harvard Business School (HBS) Entrepreneurship Club",
            club_website="https://www.hbs.edu/mba/student-life/activities-government-and-clubs/student-clubs/entrepreneurship-club",
            leader_names="Alex Gedalin; Charlotte Stephens",
            leader_roles="Co-Presidents (listed on HBS recruiting / club outreach directory)",
            contact_email="eshp@studentclubs.hbs.edu; agedalin@mba2026.hbs.edu; cstephens@mba2026.hbs.edu",
            linkedin_url="https://www.linkedin.com/school/harvard-business-school/",
            source_urls="https://www.hbs.edu/mba/student-life/activities-government-and-clubs/student-clubs/entrepreneurship-club|https://www.hbs.edu/recruiting/hire-talent/engage-with-students/Pages/connect-with-clubs.aspx?HBSIndustry=Entrepreneurship&",
            notes="Club inbox + Co-President emails from HBS recruiting “Connect with Clubs” directory. LinkedIn uses HBS’s official school page (student club does not publish a separate LinkedIn company URL on cited HBS pages).",
        ),
        ClubIntel(
            university_name="Princeton University",
            university_official_url=urls["Princeton University"],
            club_name="Princeton Entrepreneurship Club (E-Club)",
            club_website="https://www.princetoneclub.com/",
            leader_names="Jerry Han; Tiffany Gao",
            leader_roles="Presidents (listed on official leadership page)",
            contact_email="info@princetoneclub.com",
            linkedin_url="https://www.linkedin.com/company/princetoneclub",
            source_urls="https://www.princetoneclub.com/leadership-team|https://www.princetoneclub.com/contact|https://www.instagram.com/princetoneclub/",
            notes="Public inbox from princetoneclub.com/contact. Instagram listed as an additional outreach channel on official E-Club properties.",
        ),
        ClubIntel(
            university_name="Yale University",
            university_official_url=urls["Yale University"],
            club_name="Yale Entrepreneurial Society (YES)",
            club_website="https://www.yesyale.org/",
            leader_names="Leia Ryan",
            leader_roles="President (listed on official team page)",
            contact_email=None,
            linkedin_url="https://www.linkedin.com/company/yale-entrepreneurial-society",
            source_urls="https://www.yesyale.org/|https://www.yesyale.org/team|https://en.wikipedia.org/wiki/Yale_Entrepreneurial_Society",
            notes="No static public mailbox found in yesyale.org HTML (no mailto); outreach: LinkedIn company page + site Join/newsletter. Wikipedia cross-check for org identity only (not for email).",
        ),
        ClubIntel(
            university_name="Columbia University",
            university_official_url=urls["Columbia University"],
            club_name="Columbia Entrepreneurship, Leadership & Consulting (ELC) Club",
            club_website="https://www.elcclub.com/",
            leader_names="Sandra Liz Sunny",
            leader_roles="President (listed on Columbia Engineering student council club page)",
            contact_email="elc.board@columbia.edu",
            linkedin_url="https://www.linkedin.com/company/elc2026",
            source_urls="https://egsc.engineering.columbia.edu/content/entrepreneurship-leadership-consulting-elc-club|https://innovationresources.columbia.edu/content/entrepreneurship-leadership-consulting-club|https://www.instagram.com/columbiaelc/",
            notes="Board email from Columbia innovation resources page (also referenced on EGSE/SEAS club pages). Instagram is an additional outreach channel listed by the club.",
        ),
        ClubIntel(
            university_name="New York University",
            university_official_url=urls["New York University"],
            club_name="NYU Entrepreneurial Exchange Group (EEG)",
            club_website="https://nyueeg.org/",
            leader_names="Sebastian Strasser",
            leader_roles="President (listed on official leadership page)",
            contact_email="eeg@stern.nyu.edu",
            linkedin_url="https://www.linkedin.com/company/nyueeg",
            source_urls="https://www.nyueeg.org/people/leadership|https://engage.nyu.edu/organization/entrepreneurial-exchange-group|https://www.stern.nyu.edu/portal-partners/student-engagement/student-life/student-organizations-leadership/clubs",
            notes="Primary mailbox from NYU Engage + Stern club directory. LinkedIn is the EEG company page linked from Stern/Berkley Center listings.",
        ),
        ClubIntel(
            university_name="University of California, Berkeley",
            university_official_url=urls["University of California, Berkeley"],
            club_name="Berkeley Entrepreneurs Association (BEA) — Haas Entrepreneurs Association",
            club_website="https://haas.campusgroups.com/bea/home/",
            leader_names="Austin Pruitt; Ayoung Cho; Luis Torrealba; Jungkeun Hong",
            leader_roles="Co-Presidents (listed on official Haas CampusGroups leadership page)",
            contact_email="bea@berkeley.edu",
            linkedin_url="https://www.linkedin.com/company/haas-entrepreneurs-association",
            source_urls="https://haas.campusgroups.com/bea/leadership-team/|https://haas.campusgroups.com/bea/contact-us/",
            notes="MBA entrepreneurship club at Berkeley Haas (distinct from undergraduate orgs like Entrepreneurs@Berkeley).",
        ),
        ClubIntel(
            university_name="University of California, Los Angeles",
            university_official_url=urls["University of California, Los Angeles"],
            club_name="Bruin Entrepreneurs",
            club_website="https://bruinentrepreneurs.org/",
            leader_names="Vaishnavee Suriyanarayanan",
            leader_roles="President (listed on official executive board page)",
            contact_email="contact@bruinentrepreneurs.org",
            linkedin_url="https://www.linkedin.com/company/bruinentrepreneurs",
            source_urls="https://bruinentrepreneurs.org/chats/|https://bruinentrepreneurs.org/join-us/",
            notes="Large undergraduate entrepreneurship community at UCLA.",
        ),
        ClubIntel(
            university_name="University of Chicago",
            university_official_url=urls["University of Chicago"],
            club_name="Edge Entrepreneurship",
            club_website="https://www.uchicagoedge.org/",
            leader_names="Andrew Spielfogel",
            leader_roles="President (listed on official club site)",
            contact_email="uchicagoedge@gmail.com; edge@lists.uchicago.edu",
            linkedin_url="https://www.linkedin.com/school/university-of-chicago/",
            source_urls="https://www.uchicagoedge.org/|https://blueprint.uchicago.edu/organization/uchicagoedge|https://lists.uchicago.edu/web/info/edge",
            notes="Public emails from Blueprint (Gmail) + official list info page. LinkedIn: UChicago school page (Edge RSO has no dedicated LinkedIn company URL in the cited Edge/Blueprint sources).",
        ),
    ]

    return rows


def main() -> None:
    p = argparse.ArgumentParser(description="Import curated US demo school club intel into SQLite.")
    p.add_argument(
        "--csv",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "workspace" / "list.csv",
        help="Path to workspace/list.csv",
    )
    args = p.parse_args()

    init_db()
    rows = build_rows(args.csv)
    with Session(engine) as session:
        n = _upsert_rows(session, rows)
    print(f"Upserted {n} club research rows.")


if __name__ == "__main__":
    main()
