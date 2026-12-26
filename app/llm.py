"""Groq client (OpenAI-compatible) with guarded JSON output and retries."""
import json, os, time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
_client = None


def client() -> OpenAI:
    global _client
    if _client is None:
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")
        _client = OpenAI(api_key=key, base_url="https://api.groq.com/openai/v1")
    return _client


MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def json_call(system: str, user: str, retries: int = 3) -> dict:
    """Ask the model for strict JSON. Retries on rate limits and bad JSON."""
    last_err = None
    for attempt in range(retries):
        try:
            resp = client().chat.completions.create(
                model=MODEL,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
            )
            return json.loads(resp.choices[0].message.content)
        except json.JSONDecodeError as e:
            last_err = e
        except Exception as e:  # rate limit / network
            last_err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"LLM call failed after {retries} tries: {last_err}")
