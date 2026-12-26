## Inspiration
Everyone's mum has received one: "Your account will be blocked, click here", a job offer that needs a "registration fee", "pay N4,500 to release your parcel", or "Hi Mum, this is my new number, send money." The people most at risk (parents, grandparents, first-time smartphone users) get the least help, and spam filters never explain why something is dangerous, so nobody learns to spot the next one.

## What it does
**Is This a Scam?** looks like a phone chat. You drop any suspicious text, email or WhatsApp message in, and four AI detectives investigate it live. The verdict lands as a big stamp (**SCAM**, **LIKELY SCAM**, **NOT SURE** or **✓ LOOKS SAFE**) with a confidence meter, the red flags in plain words, the exact words that gave the scam away, every link checked *without opening it*, what to do right now, how to verify safely through official channels, and a safe reply (or "don't reply, block and delete").

## How we built it
Four agents in a **LangGraph** pipeline sharing a typed state:
- **Link Inspector**: offline static analysis of every link: look-alike brand domains (e.g. `gtbank-verify-bvn.online`), URL shorteners, punycode, raw IPs, plain http, throwaway domain endings. No network calls, so it can never "click" a phishing link.
- **Pattern Spotter** (LLM): matches the wording to known scam scripts (account-blocked alerts, OTP/PIN requests, POS reversals, job fees, prizes, crypto doubling, parcel fees, "new number") and must quote the exact words.
- **Verifier** (LLM): explains how to check through the official channel (the bank's app, the number on your card, your child's old number) and never uses contacts from the message.
- **Explainer** (LLM): a grandparent-friendly verdict, confidence score, red flags, actions and a safe reply.

LLM: **Groq** (`openai/gpt-oss-120b`) via the OpenAI-compatible API, strict JSON mode, temperature 0, retries with backoff. Backend: **FastAPI** (stateless, serverless on **Vercel**). Frontend: a single-page, animated phone-chat UI in vanilla HTML/CSS/JS.

## Guardrails
- Never opens links: link checks are pure string analysis.
- No invented evidence: any tactic whose quote isn't verbatim in the message is thrown away.
- Hard safety floor in code: a message that asks for money, an OTP, PIN or password using scam tactics, or contains a deceptive link, can never be rated "Looks safe" or "Not sure", whatever the model says.
- Honest uncertainty: thin evidence gives "Not sure", not a guess.
- No false alarms on real codes: a genuine OTP that says "never share this code" is rated safe.

## Results on the built-in samples
Fake GTBank BVN alert: **Scam**. Remote job with N15,000 fee: **Scam**. DHL customs fee via bit.ly: **Scam**. "Hi Mum, new number, send 50k": **Scam**. Fake Binance 2x giveaway: **Scam**. Genuine Paystack OTP: **Looks safe**.

## Challenges
Our first version flagged a genuine Paystack OTP as a scam because the model saw "verification code" and panicked. We fixed it by separating "what the sender asks you to hand over" from "a code you're told to keep secret", and by only applying the safety floor when real scam tactics are present. Keeping the model from inventing quotes took a verbatim-quote check in code.

## Accomplishments
A working, deployed multi-agent system that catches all five scam types in our samples, clears the genuine message, explains itself in words a grandparent understands, and is fun to use.

## What we learned
Reliability comes from structure around the model: deterministic agents for what code does best (links), verbatim evidence checks, and hard floors the LLM can't override.

## What's next
A WhatsApp/Telegram bot you simply forward messages to, screenshot (OCR) input, explanations in Pidgin, Yoruba, Hausa and Igbo, and a community feed of new scam scripts.

## Built during the hackathon
All code was written during ForgeHacks December 2026 (Dec 26 to 27, 2026).
