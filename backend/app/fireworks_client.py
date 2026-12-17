import os, httpx

def mode() -> str:
    return "fireworks" if os.getenv("FIREWORKS_API_KEY") else "local-fallback"

async def summarize_cluster(texts: list[str]) -> str | None:
    """Call Fireworks chat completions when a key is configured; None => local fallback."""
    key = os.getenv("FIREWORKS_API_KEY")
    model = os.getenv("FIREWORKS_LLM_MODEL")
    if not key or not model:
        return None
    base = os.getenv("FIREWORKS_BASE_URL", "https://api.fireworks.ai/inference/v1")
    timeout = float(os.getenv("FIREWORKS_TIMEOUT_SECONDS", "30"))
    prompt = "Summarize these user feedback items in one sentence, naming the main issue:\n" + "\n".join(f"- {t[:200]}" for t in texts[:10])
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            r = await client.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 120})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return None
