# Rate-limiting-API-Key

Per-API-key rate limits in FastAPI — hashed keys, plan-aware defaults, and proper 429 Retry-After.

IP limits don't protect LLM APIs. Limit per key, store hashes only, and separate per-minute abuse caps from monthly plan quotas.
