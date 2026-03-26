"""Fetch live market data from Yahoo Finance with caching."""
import time
import logging
import aiohttp

log = logging.getLogger(__name__)

# Cache: { symbol: { price, change, change_pct, ts } }
_cache = {}
_CACHE_TTL = 15  # seconds — avoid hammering Yahoo

SYMBOLS = {
    "sp500": {"yahoo": "^GSPC", "label": "S&P 500"},
    "sti":   {"yahoo": "^STI",  "label": "STI (SGX)"},
    "gold":  {"yahoo": "GC=F",  "label": "Gold"},
    "btc":   {"yahoo": "BTC-USD", "label": "BTC"},
}

YF_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=2d"


async def _fetch_one(session, key, info):
    """Fetch a single symbol from Yahoo Finance."""
    url = YF_URL.format(symbol=info["yahoo"])
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
            if resp.status != 200:
                log.warning("Yahoo returned %s for %s", resp.status, key)
                return None
            data = await resp.json()
            result = data["chart"]["result"][0]
            meta = result["meta"]
            price = meta["regularMarketPrice"]
            prev_close = meta.get("chartPreviousClose", meta.get("previousClose", price))
            change = price - prev_close
            change_pct = (change / prev_close * 100) if prev_close else 0
            return {
                "key": key,
                "label": info["label"],
                "price": round(price, 2),
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
                "up": change >= 0,
            }
    except Exception as e:
        log.warning("Failed to fetch %s: %s", key, e)
        return None


async def get_market_data():
    """Return market data dict, using cache when fresh."""
    now = time.time()
    # Check if all cached and fresh
    if all(
        k in _cache and (now - _cache[k]["ts"]) < _CACHE_TTL
        for k in SYMBOLS
    ):
        return {k: _cache[k]["data"] for k in SYMBOLS}

    # Fetch fresh data
    results = {}
    try:
        async with aiohttp.ClientSession(
            headers={"User-Agent": "Mozilla/5.0"}
        ) as session:
            for key, info in SYMBOLS.items():
                # Use cache if fresh
                if key in _cache and (now - _cache[key]["ts"]) < _CACHE_TTL:
                    results[key] = _cache[key]["data"]
                    continue
                data = await _fetch_one(session, key, info)
                if data:
                    _cache[key] = {"data": data, "ts": now}
                    results[key] = data
                elif key in _cache:
                    # Use stale cache on failure
                    results[key] = _cache[key]["data"]
    except Exception as e:
        log.warning("Market fetch session error: %s", e)
        # Return whatever cache we have
        for key in SYMBOLS:
            if key in _cache:
                results[key] = _cache[key]["data"]

    return results
