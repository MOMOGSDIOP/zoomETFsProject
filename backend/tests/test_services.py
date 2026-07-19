from decimal import Decimal

import httpx
import pytest

from backend.app.services.data_sync import DataSync
from backend.app.services.justetf_scraper import JustETFScraper
from backend.app.services.yahoo import YahooFinanceAPI


class FakeCache:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value, expire=None, ttl=None):
        self.data[key] = value


class FakeResponse:
    def __init__(self, payload=None, text="", status_code=200):
        self.payload = payload
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            request = httpx.Request("GET", "https://example.test")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError("failed", request=request, response=response)

    def json(self):
        return self.payload


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    async def get(self, *args, **kwargs):
        self.calls += 1
        return self.responses.pop(0)


@pytest.mark.asyncio
async def test_yahoo_fetches_and_caches_quote(monkeypatch):
    payload = {
        "chart": {
            "result": [
                {
                    "meta": {
                        "symbol": "VOO",
                        "regularMarketPrice": 500,
                        "currency": "USD",
                    }
                }
            ]
        }
    }
    client = FakeClient([FakeResponse(payload=payload)])
    fake_cache = FakeCache()
    monkeypatch.setattr("backend.app.services.yahoo.cache", fake_cache)
    service = YahooFinanceAPI(client=client)
    first = await service.fetch_etf("voo")
    second = await service.fetch_etf("VOO")
    assert first == second
    assert first["price"] == 500.0
    assert client.calls == 1


@pytest.mark.asyncio
async def test_yahoo_retries_then_fails(monkeypatch):
    monkeypatch.setattr("backend.app.services.yahoo.cache", FakeCache())
    client = FakeClient([FakeResponse(status_code=503) for _ in range(3)])
    with pytest.raises(RuntimeError, match="after 3 attempts"):
        await YahooFinanceAPI(client=client).fetch_etf("VOO")
    assert client.calls == 3


@pytest.mark.asyncio
async def test_justetf_parses_profile(monkeypatch):
    html = """
    <table>
      <tr><td>Total Expense Ratio</td><td>0.20%</td></tr>
      <tr><td>Assets Under Management</td><td>1,250 EUR</td></tr>
    </table>
    """
    monkeypatch.setattr("backend.app.services.justetf_scraper.cache", FakeCache())
    scraper = JustETFScraper(client=FakeClient([FakeResponse(text=html)]))
    result = await scraper.scrape("IE00B4L5Y983")
    assert result == {"isin": "IE00B4L5Y983", "ter": 0.002, "aum": 1250.0}


@pytest.mark.asyncio
async def test_data_sync_persists_quote(db_session):
    class Provider:
        async def fetch_etf(self, symbol):
            return {"symbol": symbol, "price": 123.45}

    history = await DataSync(db_session, provider=Provider()).sync_etf("voo")
    assert history.etf.symbol == "VOO"
    assert history.price == Decimal("123.450000")
