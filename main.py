from fastapi import FastAPI, HTTPException
import httpx
from datetime import datetime, timezone

app = FastAPI(title="AI Nobitex Trader API", version="0.1.0")
NOBITEX = "https://apiv2.nobitex.ir"

@app.get("/health")
def health():
    return {"ok": True, "mode": "PAPER", "real_orders_enabled": False}

@app.get("/market")
async def market():
    # Public order books only; no account credentials are used.
    async with httpx.AsyncClient(timeout=10) as client:
        results = {}
        for symbol in ("BTCIRT", "ETHIRT"):
            try:
                r = await client.get(f"{NOBITEX}/v3/orderbook/{symbol}")
                r.raise_for_status()
                payload = r.json()
                results[symbol] = {
                    "status": payload.get("status"),
                    "lastTradePrice": payload.get("lastTradePrice"),
                    "lastUpdate": payload.get("lastUpdate"),
                }
            except (httpx.HTTPError, ValueError) as exc:
                raise HTTPException(status_code=502, detail=f"Market data unavailable for {symbol}") from exc
    return {"mode": "PAPER", "asOf": datetime.now(timezone.utc).isoformat(), "markets": results}

@app.get("/strategy/status")
def strategy_status():
    return {
        "enabled": False,
        "mode": "PAPER",
        "message": "در نسخه اولیه فقط داده بازار نمایش داده می‌شود؛ راهبرد خودکار و سفارش واقعی هنوز فعال نیست."
    }
