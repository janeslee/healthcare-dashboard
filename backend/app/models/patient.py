import enum
from datetime import date, datetime

from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Sex(enum.StrEnum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNKNOWN = "unknown"


def calculate_age(date_of_birth: date, today: date | None = None) -> int:
    today = today or date.today()
    had_birthday = (today.month, today.day) >= (
        date_of_birth.month,
        date_of_birth.day,
    )
    return today.year - date_of_birth.year - (0 if had_birthday else 1)


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    # values_callable stores the values ("male"), not the member names ("MALE").
    sex: Mapped[Sex] = mapped_column(
        Enum(Sex, name="sex", values_callable=lambda e: [m.value for m in e])
    )
    date_of_birth: Mapped[date]
    # Soft delete: set when a patient is deleted; the row is kept. Queries for
    # active patients must filter on deleted_at IS NULL (see repositories).
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    @property
    def age(self) -> int:
        """Derived from date_of_birth so it can never go stale."""
        return calculate_age(self.date_of_birth)
