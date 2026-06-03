from fastapi.testclient import TestClient

from app.main import create_app


def make_client(stock_service):
    app = create_app()
    app.state.stock_service = stock_service
    return TestClient(app)


def test_health_endpoint(stock_service):
    client = make_client(stock_service)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_top_stocks_endpoint(stock_service):
    client = make_client(stock_service)

    response = client.get("/api/stocks/top?limit=2")

    assert response.status_code == 200
    assert response.json()["items"][0]["ticker"] == "AAA"


def test_history_endpoint(stock_service):
    client = make_client(stock_service)

    response = client.get("/api/stocks/AAA/history?duration=1y")

    assert response.status_code == 200
    assert response.json()["duration"] == "1y"
    assert len(response.json()["points"]) == 2


def test_invalid_duration_returns_client_error(stock_service):
    client = make_client(stock_service)

    response = client.get("/api/stocks/AAA/history?duration=2y")

    assert response.status_code == 400


def test_dashboard_loads(stock_service):
    client = make_client(stock_service)

    response = client.get("/")

    assert response.status_code == 200
    assert "Python Stock Monitor" in response.text
