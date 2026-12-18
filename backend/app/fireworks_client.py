import os, httpx

def mode() -> str:
    return "fireworks" if os.getenv("FIREWORKS_API_KEY") else "local-fallback"

async def _chat(prompt: str, max_tokens: int = 160) -> str | None:
    key = os.getenv("FIREWORKS_API_KEY")
    model = os.getenv("FIREWORKS_LLM_MODEL")
    if not key or not model:
        return None
    base = os.getenv("FIREWORKS_BASE_URL", "https://api.fireworks.ai/inference/v1")
    timeout = float(os.getenv("FIREWORKS_TIMEOUT_SECONDS", "30"))
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            r = await client.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return None

async def summarize_cluster(texts: list[str]) -> str | None:
    """Summarize a feedback cluster with Fireworks; None => local fallback summary."""
    prompt = "Summarize these user feedback items in one sentence, naming the main issue:\n" + "\n".join(f"- {t[:200]}" for t in texts[:10])
    return await _chat(prompt, 120)

async def suggest_action(topic: str, texts: list[str]) -> str | None:
    """Suggest one concrete next action for the product team; None => local template."""
    prompt = (f"You triage product feedback about '{topic}'. Given these items, reply with ONE concrete "
              f"next action for the product team (max 25 words, imperative):\n" + "\n".join(f"- {t[:200]}" for t in texts[:8]))
    return await _chat(prompt, 80)
