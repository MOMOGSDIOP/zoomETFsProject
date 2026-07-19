from unittest.mock import patch

from backend.app.llama.semantic.llm_preprocessor import InvestmentCriteria


def test_health_metrics_and_documented_routes(client):
    assert client.get("/health").json()["status"] == "healthy"
    assert client.get("/ready").status_code == 200
    assert client.get("/metrics").status_code == 200
    paths = client.get("/openapi.json").json()["paths"]
    assert "/etfs/full" in paths
    assert "/auth/login" in paths
    assert "/scoring/analyze" in paths


def test_protected_route_rejects_anonymous_request(client):
    assert client.get("/auth/me").status_code == 401


def test_scoring_endpoint_returns_stable_rating(client):
    payload = {
        "etfs": [
            {"etfId": "ETF-A", "fundamentals": {"costs": {"ter": 0.001}}},
            {"etfId": "ETF-B", "fundamentals": {"costs": {"ter": 0.02}}},
        ]
    }
    response = client.post("/scoring/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["data_stats"]["num_etfs"] == 2
    assert {rating["etf_id"] for rating in body["ratings"]} == {"ETF-A", "ETF-B"}


def test_semantic_search_composes_llm_and_search(client):
    criteria = InvestmentCriteria(sectors=["technology"], fees_max=0.5)
    with (
        patch(
            "backend.app.llama.semantic.semantic_search.extract_investment_criteria",
            return_value=criteria,
        ),
        patch(
            "backend.app.llama.semantic.semantic_search.cached_search",
            return_value=[{"_source": {"symbol": "TECH"}}],
        ),
    ):
        response = client.post("/semantic/search", json={"query": "ETF technologie"})
    assert response.status_code == 200
    assert response.json()["criteria"]["sectors"] == ["technology"]
    assert response.json()["results"][0]["_source"]["symbol"] == "TECH"
