"""Minimal, defensive JustETF profile scraper."""

import asyncio
import re

import httpx
from bs4 import BeautifulSoup

from backend.app.utils.cache import CacheUnavailableError, cache


class JustETFScraper:
    BASE_URL = "https://www.justetf.com/en/etf-profile.html"
    ISIN_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}\d$")

    def __init__(self, client: httpx.AsyncClient | None = None):
        self.client = client

    async def scrape(self, isin: str, retries: int = 3) -> dict:
        normalized = isin.strip().upper()
        if not self.ISIN_PATTERN.fullmatch(normalized):
            raise ValueError("Invalid ISIN")

        cache_key = f"justetf:{normalized}"
        try:
            cached = cache.get(cache_key)
            if cached is not None:
                return cached
        except CacheUnavailableError:
            pass

        last_error: Exception | None = None
        for attempt in range(retries):
            try:
                html = await self._fetch(normalized)
                data = self._parse(html, normalized)
                try:
                    cache.set(cache_key, data, expire=3600)
                except CacheUnavailableError:
                    pass
                return data
            except (httpx.HTTPError, ValueError, AttributeError) as exc:
                last_error = exc
                if attempt < retries - 1:
                    await asyncio.sleep(0.1 * (2**attempt))
        raise RuntimeError(
            f"Failed to scrape {normalized} after {retries} attempts"
        ) from last_error

    async def _fetch(self, isin: str) -> str:
        owns_client = self.client is None
        client = self.client or httpx.AsyncClient(timeout=10.0, follow_redirects=True)
        try:
            response = await client.get(self.BASE_URL, params={"isin": isin})
            response.raise_for_status()
            return response.text
        finally:
            if owns_client:
                await client.aclose()

    @staticmethod
    def _parse(html: str, isin: str) -> dict:
        soup = BeautifulSoup(html, "html.parser")

        def table_value(label: str) -> str:
            label_cell = soup.find("td", string=lambda value: value and label in value)
            if label_cell is None or label_cell.find_next_sibling("td") is None:
                raise ValueError(f"Missing {label}")
            return label_cell.find_next_sibling("td").get_text(" ", strip=True)

        ter_text = table_value("Total Expense Ratio")
        aum_text = table_value("Assets Under Management")
        ter = float(re.sub(r"[^0-9.,]", "", ter_text).replace(",", ".")) / 100
        aum = float(re.sub(r"[^0-9.]", "", aum_text.replace(",", "")))
        return {"isin": isin, "ter": ter, "aum": aum}
