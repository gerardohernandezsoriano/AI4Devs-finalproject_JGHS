import json
import re

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.seed import seed


def test_health_works_without_a_user(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_greets_the_user(client: TestClient, session: Session):
    seed(session)
    response = client.get("/")
    assert response.status_code == 200
    assert "Usuario de PostulaTrack" in response.text


def test_home_explains_how_to_create_the_missing_user(client: TestClient):
    response = client.get("/")
    assert response.status_code == 503
    assert "postulatrack seed" in response.text


def test_base_page_loads_htmx_and_swaps_form_errors(client: TestClient, session: Session):
    seed(session)
    html = client.get("/").text
    config = json.loads(re.search(r"name=\"htmx-config\" content='(.*?)'", html, re.S)[1])
    first_match = next(
        rule for rule in config["responseHandling"] if re.search(rule["code"], "422")
    )
    assert first_match["swap"] is True
    for path in re.findall(r'(?:src|href)="(/static/[^"]+)"', html):
        assert client.get(path).status_code == 200, path
