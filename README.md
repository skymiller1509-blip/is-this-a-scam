# Is This a Scam?

**Paste any suspicious text, email or WhatsApp message and get a plain-words verdict in seconds: Scam, Likely scam, Not sure, or Looks safe, with the exact red flags and what to do next. It never opens the links.**

Built for **ForgeHacks December 2026**, AI + Cybersecurity track.

Live demo: https://is-this-a-scam-chi.vercel.app

## The problem
Everyone has received the fake "your account will be blocked, click here" alert, the job offer that needs a "registration fee", the "pay to release your parcel" text, or "Mum, this is my new number, send money". The people most likely to fall for them (parents, grandparents, first-time smartphone users) get the least help. Spam filters don't explain themselves, and most people can't tell a look-alike link from a real one.

## What it does
Four cooperating AI agents, orchestrated with LangGraph, check a message the way a fraud analyst would:

| Agent | Job |
| --- | --- |
| **Link Inspector** | Finds every link and checks it **without opening it**: look-alike brand domains (e.g. `gtbank-verify-bvn.online`), URL shorteners, punycode tricks, raw IPs, plain http, throwaway domain endings. Pure static analysis, no network calls. |
| **Pattern Spotter** | Matches the wording to known scam scripts (account-blocked alerts, OTP/PIN requests, POS reversals, job fees, prizes, crypto doubling, parcel fees, "new number"), quoting the exact words for each tactic. |
| **Verifier** | Explains how to check the claim safely through the official channel (the bank's app, the number on your card, calling your child's old number) and never uses contacts from the message itself. |
| **Explainer** | Combines everything into a grandparent-friendly verdict with a confidence score, red flags, what to do now, and a safe reply (or "don't reply"). |

## Guardrails
- **Never opens links**: link checks are offline string analysis.
- **No invented evidence**: every tactic must quote words that appear verbatim in the message, or it's discarded.
- **Hard safety floor**: a message that asks for money, an OTP, PIN or password with scam tactics, or contains a deceptive link, can never be rated "Looks safe" or "Not sure", whatever the model says.
- **Honest uncertainty**: thin or mixed evidence gives "Not sure", not a guess.
- **No false alarms on real codes**: a genuine OTP that tells you never to share it is rated safe.

## Results on the built-in samples (Groq, `openai/gpt-oss-120b`)
| Sample | Verdict |
| --- | --- |
| Fake GTBank BVN alert with a look-alike link | Scam |
| Remote job asking a N15,000 "registration fee" | Scam |
| DHL customs fee with a bit.ly link | Scam |
| "Hi Mum, this is my new number… send 50k" | Scam |
| Fake Binance "send 0.1 BTC, get 0.2 back" | Scam |
| Genuine Paystack OTP ("never share this code") | Looks safe |

## How AI is used
- LLM agents (Groq, OpenAI-compatible API, strict JSON output, temperature 0, retry with backoff) for tactic detection, safe-verification guidance and the final explanation.
- Deterministic agents and code guardrails around the LLM for link analysis, quote validation and the safety floor, so the model can't talk its way past the rules.
- LangGraph `StateGraph` with a typed shared state that carries each agent's findings and an agent trace shown in the UI.

## Run it locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # add your GROQ_API_KEY (free at console.groq.com)
uvicorn app.server:app --reload
```
Then open the local address uvicorn prints, pick a sample chip or paste your own message, and press **Check this message**.

## Project layout
```
app/
  graph.py              LangGraph pipeline
  state.py              shared typed state
  llm.py                Groq client with JSON mode and retries
  agents/
    link_inspector.py   offline link analysis
    pattern_spotter.py  scam-script detection with verbatim quotes
    verifier.py         safe official-channel verification
    explainer.py        plain-words verdict and safety floor
  server.py             FastAPI API (/api/check, /api/samples)
  web/index.html        single-page UI
data/samples.json       six real-style demo messages
```

## Built during the hackathon
All code in this repository was written during ForgeHacks December 2026 (Dec 26 to 27, 2026).

## What's next
A WhatsApp/Telegram bot you forward messages to, screenshot (OCR) input, local-language explanations (Pidgin, Yoruba, Hausa, Igbo), and a community feed of new scam scripts.
