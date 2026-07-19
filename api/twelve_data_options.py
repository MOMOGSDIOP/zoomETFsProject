"""Small Twelve Data options example.

The API key is read from the environment so this script is safe to keep in
source control. It is intentionally not collected as an automated test.
"""

import os

from twelvedata import TDClient


def fetch_nearest_put_options(symbol: str = "AAPL") -> list[dict]:
    api_key = os.environ.get("TWELVE_DATA_API_KEY")
    if not api_key:
        raise RuntimeError("TWELVE_DATA_API_KEY is required")

    client = TDClient(apikey=api_key)
    expirations = client.get_options_expiration(symbol=symbol).as_json()["dates"]
    if not expirations:
        return []

    return client.get_options_chain(
        symbol=symbol,
        side="put",
        expiration_date=expirations[0],
    ).as_json()["puts"]


if __name__ == "__main__":
    print(fetch_nearest_put_options())
