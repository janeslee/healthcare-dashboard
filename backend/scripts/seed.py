"""Seed the database with synthetic patients.

Synthetic data only: never load real PHI. Seeding lives here, not in migrations.
Idempotent: does nothing if the patients table already has rows.
Run with: uv run python -m scripts.seed
"""

from datetime import date

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Patient, Sex

SEED_PATIENTS: list[tuple[str, Sex, date]] = [
    ("Amara Okafor", Sex.FEMALE, date(1984, 3, 12)),
    ("Benjamin Hartley", Sex.MALE, date(1971, 11, 2)),
    ("Camila Reyes", Sex.FEMALE, date(1992, 7, 25)),
    ("Daniel Whitfield", Sex.MALE, date(1958, 1, 30)),
    ("Elena Petrova", Sex.FEMALE, date(1966, 9, 14)),
    ("Farid Nasser", Sex.MALE, date(1989, 5, 6)),
    ("Grace Liu", Sex.FEMALE, date(2001, 12, 19)),
    ("Hiroshi Tanaka", Sex.MALE, date(1947, 8, 8)),
    ("Imani Brooks", Sex.FEMALE, date(1995, 2, 21)),
    ("Jonas Lindqvist", Sex.MALE, date(1978, 10, 3)),
    ("Kavya Menon", Sex.FEMALE, date(1982, 6, 17)),
    ("Liam O'Sullivan", Sex.MALE, date(2008, 4, 9)),
    ("Marisol Vega", Sex.FEMALE, date(1953, 12, 1)),
    ("Noah Fischer", Sex.MALE, date(1999, 3, 28)),
    ("Quinn Avery", Sex.OTHER, date(1996, 9, 5)),
    ("Riley Chen", Sex.OTHER, date(1990, 1, 15)),
    ("Sasha Morrow", Sex.UNKNOWN, date(1975, 7, 22)),
    ("Taylor Brandt", Sex.UNKNOWN, date(2003, 11, 11)),
]


def main() -> None:
    with SessionLocal() as session:
        existing = session.scalar(select(func.count()).select_from(Patient))
        if existing:
            print(f"Seed skipped: {existing} patients already present.")
            return
        session.add_all(
            Patient(name=name, sex=sex, date_of_birth=dob)
            for name, sex, dob in SEED_PATIENTS
        )
        session.commit()
        print(f"Seeded {len(SEED_PATIENTS)} patients.")


if __name__ == "__main__":
    main()
