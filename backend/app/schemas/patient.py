from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.patient import Sex

MIN_DATE_OF_BIRTH = date(1900, 1, 1)


class PatientCreate(BaseModel):
    """Request body for creating a patient (POST) or replacing one (PUT)."""

    # Reject unknown fields so typos like "dob" fail loudly instead of being
    # silently dropped. Trim whitespace before length checks.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=255)
    sex: Sex
    date_of_birth: date

    @field_validator("date_of_birth")
    @classmethod
    def date_of_birth_in_range(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("date_of_birth cannot be in the future")
        if value < MIN_DATE_OF_BIRTH:
            raise ValueError(f"date_of_birth cannot be before {MIN_DATE_OF_BIRTH}")
        return value


# PUT replaces the whole record, so it takes exactly the create fields.
PatientUpdate = PatientCreate


class PatientRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sex: Sex
    date_of_birth: date
    age: int


class PatientPage(BaseModel):
    items: list[PatientRead]
    total: int
    page: int
    page_size: int
