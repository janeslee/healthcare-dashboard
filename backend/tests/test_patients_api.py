from datetime import date, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Patient
from app.models.patient import calculate_age


def make_payload(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "name": "Ada Lovelace",
        "sex": "female",
        "date_of_birth": "1990-12-10",
    }
    payload.update(overrides)
    return payload


def create(client: TestClient, **overrides: Any) -> dict[str, Any]:
    response = client.post("/patients", json=make_payload(**overrides))
    assert response.status_code == 201, response.text
    return response.json()


def error_fields(response: Any) -> list[str]:
    return [err["loc"][-1] for err in response.json()["detail"]]


# --- POST /patients ---------------------------------------------------------


def test_create_returns_201_with_location_and_age(client: TestClient) -> None:
    response = client.post("/patients", json=make_payload())

    assert response.status_code == 201
    body = response.json()
    assert response.headers["location"] == f"/patients/{body['id']}"
    assert body["name"] == "Ada Lovelace"
    assert body["sex"] == "female"
    assert body["date_of_birth"] == "1990-12-10"
    assert body["age"] == calculate_age(date(1990, 12, 10))
    assert "deleted_at" not in body


def test_create_trims_name(client: TestClient) -> None:
    assert create(client, name="  Grace Hopper  ")["name"] == "Grace Hopper"


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"name": "   "}, "name"),
        ({"name": "x" * 256}, "name"),
        ({"sex": "M"}, "sex"),
        ({"date_of_birth": "not-a-date"}, "date_of_birth"),
        ({"date_of_birth": str(date.today() + timedelta(days=1))}, "date_of_birth"),
        ({"date_of_birth": "1899-12-31"}, "date_of_birth"),
        ({"dob": "1990-01-01"}, "dob"),
    ],
)
def test_create_rejects_invalid_input_with_422(
    client: TestClient, overrides: dict[str, Any], field: str
) -> None:
    response = client.post("/patients", json=make_payload(**overrides))

    assert response.status_code == 422
    assert field in error_fields(response)


def test_create_rejects_missing_fields(client: TestClient) -> None:
    response = client.post("/patients", json={"name": "No Details"})

    assert response.status_code == 422
    assert set(error_fields(response)) == {"sex", "date_of_birth"}


# --- GET /patients/{id} -----------------------------------------------------


def test_get_returns_patient(client: TestClient) -> None:
    created = create(client)

    response = client.get(f"/patients/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_returns_404(client: TestClient) -> None:
    response = client.get("/patients/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Patient 999999 not found"}


def test_get_non_integer_id_returns_422(client: TestClient) -> None:
    assert client.get("/patients/abc").status_code == 422


# --- GET /patients ----------------------------------------------------------


def test_list_paginates_in_id_order(client: TestClient) -> None:
    ids = [create(client, name=f"Patient {i:02d}")["id"] for i in range(25)]

    first = client.get("/patients", params={"page": 1, "page_size": 20}).json()
    second = client.get("/patients", params={"page": 2, "page_size": 20}).json()

    assert first["total"] == second["total"] == 25
    assert (first["page"], first["page_size"]) == (1, 20)
    assert [p["id"] for p in first["items"]] == ids[:20]
    assert [p["id"] for p in second["items"]] == ids[20:]


def test_list_defaults_to_page_1_size_20(client: TestClient) -> None:
    body = client.get("/patients").json()

    assert (body["page"], body["page_size"]) == (1, 20)


def test_list_page_past_end_is_empty(client: TestClient) -> None:
    create(client)

    body = client.get("/patients", params={"page": 5}).json()

    assert body["items"] == []
    assert body["total"] == 1


@pytest.mark.parametrize(
    "params",
    [{"page": 0}, {"page_size": 0}, {"page_size": 101}, {"page": "abc"}],
)
def test_list_rejects_invalid_paging_with_422(
    client: TestClient, params: dict[str, Any]
) -> None:
    assert client.get("/patients", params=params).status_code == 422


# --- PUT /patients/{id} -----------------------------------------------------


def test_update_replaces_patient(client: TestClient) -> None:
    created = create(client)
    replacement = make_payload(
        name="Ada King", sex="unknown", date_of_birth="1991-01-01"
    )

    response = client.put(f"/patients/{created['id']}", json=replacement)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert (body["name"], body["sex"], body["date_of_birth"]) == (
        "Ada King",
        "unknown",
        "1991-01-01",
    )
    assert client.get(f"/patients/{created['id']}").json() == body


def test_update_requires_all_fields(client: TestClient) -> None:
    created = create(client)

    response = client.put(f"/patients/{created['id']}", json={"name": "Only Name"})

    assert response.status_code == 422


def test_update_missing_returns_404(client: TestClient) -> None:
    response = client.put("/patients/999999", json=make_payload())

    assert response.status_code == 404


# --- DELETE /patients/{id} (soft delete) ------------------------------------


def test_delete_returns_204_and_hides_patient(client: TestClient) -> None:
    created = create(client)
    kept = create(client, name="Still Here")

    response = client.delete(f"/patients/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/patients/{created['id']}").status_code == 404
    listing = client.get("/patients").json()
    assert [p["id"] for p in listing["items"]] == [kept["id"]]
    assert listing["total"] == 1


def test_delete_keeps_row_with_deleted_at(client: TestClient, db: Session) -> None:
    created = create(client)

    client.delete(f"/patients/{created['id']}")

    row = db.get(Patient, created["id"])
    assert row is not None
    assert row.deleted_at is not None


def test_deleted_patient_cannot_be_updated_or_deleted_again(
    client: TestClient,
) -> None:
    created = create(client)
    client.delete(f"/patients/{created['id']}")

    assert (
        client.put(f"/patients/{created['id']}", json=make_payload()).status_code == 404
    )
    assert client.delete(f"/patients/{created['id']}").status_code == 404


def test_delete_missing_returns_404(client: TestClient) -> None:
    assert client.delete("/patients/999999").status_code == 404
