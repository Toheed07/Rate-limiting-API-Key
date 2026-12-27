import hashlib
import secrets
import time

from fastapi import FastAPI, Header, HTTPException

app = FastAPI()

PLANS = {
    "free": {"per_minute": 5, "per_month": 100},
    "pro": {"per_minute": 60, "per_month": 3000},
}

api_keys = {}
minute_counts = {}
month_counts = {}


def hash_key(raw_key):
    return hashlib.sha256(raw_key.encode()).hexdigest()


@app.post("/keys")
def create_key(plan: str = "free"):
    raw_key = "rag_live_" + secrets.token_urlsafe(16)
    api_keys[hash_key(raw_key)] = {"plan": plan, "prefix": raw_key[:12]}
    return {"api_key": raw_key, "note": "Shown once. We only store the hash."}


def check_limits(raw_key):
    key_hash = hash_key(raw_key)
    key = api_keys.get(key_hash)
    if not key:
        raise HTTPException(status_code=401, detail="Invalid API key")

    plan = PLANS[key["plan"]]
    now = time.time()

    month = time.strftime("%Y-%m", time.gmtime(now))
    if month_counts.get((key_hash, month), 0) >= plan["per_month"]:
        raise HTTPException(status_code=403, detail="Monthly quota reached. Upgrade your plan.")

    minute = int(now // 60)
    count = minute_counts.get((key_hash, minute), 0) + 1
    minute_counts[(key_hash, minute)] = count
    if count > plan["per_minute"]:
        retry_after = 60 - int(now % 60)
        raise HTTPException(
            status_code=429,
            detail="Too many requests",
            headers={"Retry-After": str(retry_after)},
        )

    month_counts[(key_hash, month)] = month_counts.get((key_hash, month), 0) + 1


@app.post("/query")
def query(x_api_key: str = Header()):
    check_limits(x_api_key)
    return {"answer": "Pretend this came from the LLM."}
