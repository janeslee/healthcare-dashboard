"""Data access for patients.

Every query for patients goes through this module so soft-deleted rows are
excluded in one place. Never query Patient directly from routes.
"""

from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models import Patient
from app.schemas.patient import PatientCreate, PatientUpdate


def _active_patients() -> Select[tuple[Patient]]:
    return select(Patient).where(Patient.deleted_at.is_(None))


def list_patients(db: Session, *, offset: int, limit: int) -> Sequence[Patient]:
    # Order by id so pages are stable between requests.
    query = _active_patients().order_by(Patient.id).offset(offset).limit(limit)
    return db.scalars(query).all()


def count_patients(db: Session) -> int:
    query = select(func.count()).select_from(_active_patients().subquery())
    return db.scalar(query) or 0


def get_patient(db: Session, patient_id: int) -> Patient | None:
    return db.scalar(_active_patients().where(Patient.id == patient_id))


def create_patient(db: Session, data: PatientCreate) -> Patient:
    patient = Patient(**data.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def update_patient(db: Session, patient: Patient, data: PatientUpdate) -> Patient:
    for field, value in data.model_dump().items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return patient


def soft_delete_patient(db: Session, patient: Patient) -> None:
    patient.deleted_at = datetime.now(UTC)
    db.commit()
