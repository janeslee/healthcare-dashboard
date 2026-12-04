from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Patient
from app.repositories import patients as repo
from app.schemas.patient import (
    PatientCreate,
    PatientPage,
    PatientRead,
    PatientUpdate,
)

router = APIRouter(prefix="/patients", tags=["patients"])

DbSession = Annotated[Session, Depends(get_db)]

# Documents the 404 in the OpenAPI schema for routes that look up a patient.
NOT_FOUND: dict[int | str, dict[str, str]] = {
    status.HTTP_404_NOT_FOUND: {"description": "Patient not found"}
}


def _get_or_404(db: Session, patient_id: int) -> Patient:
    patient = repo.get_patient(db, patient_id)
    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient {patient_id} not found",
        )
    return patient


@router.get("")
def list_patients(
    db: DbSession,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PatientPage:
    items = repo.list_patients(db, offset=(page - 1) * page_size, limit=page_size)
    return PatientPage(
        items=[PatientRead.model_validate(p) for p in items],
        total=repo.count_patients(db),
        page=page,
        page_size=page_size,
    )


@router.get("/{patient_id}", responses=NOT_FOUND)
def get_patient(db: DbSession, patient_id: int) -> PatientRead:
    return PatientRead.model_validate(_get_or_404(db, patient_id))


@router.post("", status_code=status.HTTP_201_CREATED)
def create_patient(
    db: DbSession, data: PatientCreate, response: Response
) -> PatientRead:
    patient = repo.create_patient(db, data)
    response.headers["Location"] = f"/patients/{patient.id}"
    return PatientRead.model_validate(patient)


@router.put("/{patient_id}", responses=NOT_FOUND)
def update_patient(db: DbSession, patient_id: int, data: PatientUpdate) -> PatientRead:
    patient = repo.update_patient(db, _get_or_404(db, patient_id), data)
    return PatientRead.model_validate(patient)


@router.delete(
    "/{patient_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND
)
def delete_patient(db: DbSession, patient_id: int) -> None:
    repo.soft_delete_patient(db, _get_or_404(db, patient_id))
