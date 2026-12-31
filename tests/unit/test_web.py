from contextlib import contextmanager
from datetime import date
from typing import Any

from starlette.testclient import TestClient

from savings.config import Settings
from savings.domain import SnapshotInfo
from savings.web import create_app


def test_support_redirects_to_contact_page() -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
    )
    response = TestClient(create_app(settings)).get("/support", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "https://www.getbuylo.com/contact"


def test_privacy_redirects_to_policy_page() -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
    )
    response = TestClient(create_app(settings)).get("/privacy", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "https://www.getbuylo.com/privacy"


def test_status_returns_active_snapshot_counts(monkeypatch: Any) -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
        data_mode="approved",
    )

    @contextmanager
    def fake_connect(_: str) -> Any:
        yield object()

    class FakeRepository:
        def __init__(self, _: object) -> None:
            pass

        def active_snapshot(self, mode: str) -> SnapshotInfo | None:
            assert mode == "approved"
            return SnapshotInfo(
                id=7,
                mode="approved",
                generated_on=date(2026, 11, 9),
                imported_stores=49796,
                imported_codes=718272,
            )

    monkeypatch.setattr("savings.web.connect", fake_connect)
    monkeypatch.setattr("savings.web.PostgresRepository", FakeRepository)

    response = TestClient(create_app(settings)).get("/status")

    assert response.status_code == 200
    assert response.json() == {
        "active": {
            "snapshot_id": 7,
            "data_mode": "approved",
            "dataset_generated_on": "2026-11-09",
            "imported_stores": 49796,
            "imported_codes": 718272,
        }
    }
