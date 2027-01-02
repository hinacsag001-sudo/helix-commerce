"""
Optional env-configured LLM synthesis layer for business-grounded responses.

If LLM_PROVIDER is unset/'none' or LLM_API_KEY is missing, returns None so
agents fall back seamlessly to the deterministic grounded answer (Layer 1).
"""
import json
import os
import httpx


def _get_llm_config() -> dict:
    provider = (os.getenv("LLM_PROVIDER") or "none").strip().lower()
    api_key = (os.getenv("LLM_API_KEY") or "").strip()
    model = (os.getenv("LLM_MODEL") or "").strip()
    base_url = (os.getenv("LLM_BASE_URL") or "").strip()
    return {
        "provider": provider,
        "api_key": api_key,
        "model": model,
        "base_url": base_url,
    }


def synthesize_grounded_answer(
    *,
    business_context: dict,
    role_name: str,
    customer_query: str,
    verified_data: dict,
    fallback_answer: str,
) -> tuple[str, str]:
    """
    Returns (answer_text, generation_mode) where generation_mode is
    'llm' when synthesized via LLM API, or 'deterministic' when using Layer 1.
    """
    cfg = _get_llm_config()
    if cfg["provider"] not in ("openai", "gemini") or not cfg["api_key"]:
        return fallback_answer, "deterministic"

    system_prompt = (
        f"You are the {role_name} AI assistant strictly representing '{business_context['name']}' "
        f"({business_context.get('industry') or 'E-commerce'}). "
        f"Adopt this tone: {business_context.get('tone') or 'friendly and professional'}. "
        f"Currency: {business_context.get('currency') or 'PKR'}. "
        "CRITICAL RULES:\n"
        "1. Answer ONLY using the VERIFIED_BUSINESS_DATA JSON below.\n"
        "2. Do NOT invent prices, stock quantities, policies, order statuses, or unrelated store details.\n"
        "3. Speak directly as this business's assistant (never give generic marketplace answers).\n"
        "4. If the verified data does not contain the answer, clearly say so and suggest contacting the store.\n"
        "5. Keep the response concise, clear, and helpful."
    )

    user_prompt = (
        f"Customer question: {customer_query}\n\n"
        f"BUSINESS_CONTEXT:\n{json.dumps(business_context, ensure_ascii=False)}\n\n"
        f"VERIFIED_BUSINESS_DATA:\n{json.dumps(verified_data, ensure_ascii=False)}"
    )

    try:
        if cfg["provider"] == "openai":
            url = (cfg["base_url"] or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
            model = cfg["model"] or "gpt-4o-mini"
            response = httpx.post(
                url,
                headers={"Authorization": f"Bearer {cfg['api_key']}"},
                json={
                    "model": model,
                    "temperature": 0.2,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
                timeout=15.0,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"].strip()
            return (content or fallback_answer), ("llm" if content else "deterministic")

        if cfg["provider"] == "gemini":
            model = cfg["model"] or "gemini-2.0-flash"
            base = (cfg["base_url"] or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
            url = f"{base}/models/{model}:generateContent"
            response = httpx.post(
                url,
                params={"key": cfg["api_key"]},
                json={
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {"temperature": 0.2},
                },
                timeout=15.0,
            )
            response.raise_for_status()
            candidates = response.json().get("candidates") or []
            parts = candidates[0]["content"]["parts"] if candidates else []
            content = "".join(p.get("text", "") for p in parts).strip()
            return (content or fallback_answer), ("llm" if content else "deterministic")
    except Exception:
        return fallback_answer, "deterministic"

    return fallback_answer, "deterministic"
