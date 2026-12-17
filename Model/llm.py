"""Phase 5: the language model that writes answers from the retrieved passages.

Providers (config.LLM_PROVIDER):
    ollama  local model served by Ollama (default qwen2.5:7b) - used on the PC
    api     any OpenAI-compatible chat API (Groq, OpenRouter, OpenAI...) - used for the online version
    none    no language model: the backend shows guides, locations and the matching passages
    auto    "api" when LLM_API_KEY is set, otherwise "ollama"

generate(system, user) -> str. Raises LLMUnavailable with a clear message when the model cannot be
used, so the backend can fall back to the document passages instead of failing.
"""
import config


class LLMUnavailable(RuntimeError):
    """The model is not reachable, not installed, switched off, or the call failed."""


def provider() -> str:
    choice = (config.LLM_PROVIDER or "auto").lower()
    if choice == "auto":
        return "api" if config.LLM_API_KEY else "ollama"
    return choice


def generate(system: str, user: str, model=None, temperature=None, timeout=None) -> str:
    kind = provider()
    temperature = config.LLM_TEMPERATURE if temperature is None else temperature
    timeout = timeout or config.LLM_TIMEOUT_SECONDS
    if kind == "none":
        raise LLMUnavailable("AI writing is switched off (LLM_PROVIDER=none).")
    if kind == "api":
        return _generate_api(system, user, model or config.LLM_API_MODEL, temperature, timeout)
    return _generate_ollama(system, user, model or config.LLM_MODEL, temperature, timeout)


def _generate_ollama(system, user, model, temperature, timeout):
    import requests

    try:
        response = requests.post(
            f"{config.OLLAMA_URL}/api/chat",
            json={"model": model, "stream": False, "keep_alive": "30m",   # stay loaded: no slow reload per question
                  "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                  "options": {"temperature": temperature, "num_predict": config.LLM_MAX_TOKENS, "num_ctx": 4096}},
            timeout=timeout,
        )
    except requests.exceptions.ConnectionError as error:
        raise LLMUnavailable("Ollama is not running. Start the Ollama app, then try again.") from error
    except requests.exceptions.Timeout as error:
        raise LLMUnavailable("The language model took too long to answer. Try a smaller model "
                             "(set LLM_MODEL=qwen2.5:3b).") from error
    if response.status_code == 404:
        raise LLMUnavailable(f"The model '{model}' is not installed. Run: ollama pull {model}")
    if response.status_code != 200:
        raise LLMUnavailable(f"Ollama returned an error ({response.status_code}): {response.text[:200]}")
    return (response.json().get("message") or {}).get("content", "").strip()


def _generate_api(system, user, model, temperature, timeout):
    import requests

    if not config.LLM_API_KEY:
        raise LLMUnavailable("No API key is set (LLM_API_KEY).")
    try:
        response = requests.post(
            f"{config.LLM_API_BASE.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {config.LLM_API_KEY}"},
            json=_api_body(system, user, model, temperature),
            timeout=min(timeout, 120),
        )
    except requests.exceptions.RequestException as error:
        raise LLMUnavailable(f"The AI service could not be reached ({type(error).__name__}).") from error
    if response.status_code in (401, 403):
        raise LLMUnavailable("The AI service rejected the API key (check LLM_API_KEY).")
    if response.status_code == 429:
        raise LLMUnavailable("The AI service is busy (rate limit). Please try again in a minute.")
    if response.status_code != 200:
        raise LLMUnavailable(f"The AI service returned an error ({response.status_code}).")
    try:
        return response.json()["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise LLMUnavailable("The AI service sent an unexpected reply.") from error


def _api_body(system, user, model, temperature):
    body = {"model": model, "temperature": temperature, "max_tokens": config.LLM_MAX_TOKENS,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if "gpt-oss" in model:  # reasoning models: keep the thinking short and leave room for the answer
        body["reasoning_effort"] = "low"
        body["max_tokens"] = config.LLM_MAX_TOKENS * 3
    return body


def status(model=None) -> dict:
    """Health check for the sidebar: which provider, is it reachable, is the model ready."""
    kind = provider()
    if kind == "none":
        return {"provider": "none", "running": False, "model_ready": False, "model": ""}
    if kind == "api":
        return {"provider": "api", "running": bool(config.LLM_API_KEY), "model_ready": bool(config.LLM_API_KEY),
                "model": model or config.LLM_API_MODEL}
    import requests

    model = model or config.LLM_MODEL
    try:
        tags = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=3).json().get("models", [])
    except Exception:
        return {"provider": "ollama", "running": False, "model_ready": False, "model": model}
    names = {m.get("name", "") for m in tags}
    return {"provider": "ollama", "running": True, "model_ready": model in names or f"{model}:latest" in names,
            "model": model}


def warm_up() -> None:
    """Load the local model into memory in the background when the app starts, so the first question
    does not wait for it. Errors are ignored (no Ollama, or an online API is used)."""
    import threading

    def run():
        try:
            if provider() == "ollama":
                import requests
                requests.post(f"{config.OLLAMA_URL}/api/generate", json={"model": config.LLM_MODEL, "prompt": "",
                              "keep_alive": "30m"}, timeout=120)
        except Exception:
            pass
    threading.Thread(target=run, daemon=True).start()
