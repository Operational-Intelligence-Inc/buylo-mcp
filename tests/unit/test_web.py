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


def test_ops_analytics_requires_configured_token() -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
    )

    response = TestClient(create_app(settings)).get("/ops/analytics")

    assert response.status_code == 404


def test_ops_analytics_returns_summary_for_valid_token(monkeypatch: Any) -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
        analytics_database_url="postgresql://analytics",
        ops_token="secret",
    )

    @contextmanager
    def fake_connect(url: str) -> Any:
        assert url == "postgresql://analytics"
        yield object()

    def fake_summary(*, conn: object, days: int, top_limit: int) -> dict[str, Any]:
        assert conn is not None
        assert days == 3
        assert top_limit == 4
        return {
            "window_days": 3,
            "daily": [{"day": "2027-01-01", "calls": 2, "errors": 0}],
            "top_no_code_requests": [],
        }

    monkeypatch.setattr("savings.web.connect", fake_connect)
    monkeypatch.setattr("savings.web.analytics_summary", fake_summary)

    response = TestClient(create_app(settings)).get(
        "/ops/analytics?days=3&top_limit=4",
        headers={"Authorization": "Bearer secret"},
    )

    assert response.status_code == 200
    assert response.json()["daily"][0]["calls"] == 2


def test_ops_analytics_rejects_bad_token() -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
        ops_token="secret",
    )

    response = TestClient(create_app(settings)).get(
        "/ops/analytics",
        headers={"Authorization": "Bearer wrong"},
    )

    assert response.status_code == 403
