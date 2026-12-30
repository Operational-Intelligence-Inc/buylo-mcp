from starlette.testclient import TestClient

from savings.config import Settings
from savings.web import create_app


def test_support_redirects_to_contact_page() -> None:
    settings = Settings(
        database_url="postgresql://unused",
        serving_database_url="postgresql://unused",
    )
    response = TestClient(create_app(settings)).get("/support", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "https://www.getbuylo.com/contact"
