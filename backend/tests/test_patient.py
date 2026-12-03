from datetime import date

from app.models import Patient, Sex
from app.models.patient import calculate_age


def test_age_before_birthday_this_year() -> None:
    assert calculate_age(date(2000, 6, 15), today=date(2026, 6, 14)) == 25


def test_age_on_birthday() -> None:
    assert calculate_age(date(2000, 6, 15), today=date(2026, 6, 15)) == 26


def test_age_after_birthday() -> None:
    assert calculate_age(date(2000, 6, 15), today=date(2026, 12, 31)) == 26


def test_patient_age_is_derived_from_date_of_birth() -> None:
    patient = Patient(name="Test", sex=Sex.UNKNOWN, date_of_birth=date(2000, 1, 1))
    assert patient.age == calculate_age(date(2000, 1, 1))


def test_sex_values_match_fhir_administrative_gender() -> None:
    assert {s.value for s in Sex} == {"male", "female", "other", "unknown"}
