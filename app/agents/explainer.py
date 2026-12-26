"""Explainer: combines all findings into a plain-words verdict a grandparent can follow."""
import json
from app.llm import json_call
from app.state import ScamState

SYSTEM = (
    "You write the final verdict for a non-technical person (think a grandparent). Use the findings only. "
    "Return JSON: {\"label\": \"Scam\" | \"Likely scam\" | \"Not sure\" | \"Looks safe\", \"confidence\": 0-1, "
    "\"headline\": one short sentence, \"red_flags\": [up to 4 flags, each a short plain sentence a grandparent understands], \"do_now\": [up to 3 short actions], "
    "\"safe_reply\": a short reply they could send, or null if they should not reply at all}. "
    "If evidence is thin or mixed, say \"Not sure\" rather than guess. Never say a message is safe if it asks for an "
    "OTP, PIN, password, or upfront payment. A one-time code the user requested that warns them never to share it, with no link and no request to send it anywhere, is a normal legitimate message: rate it Looks safe and remind them not to share it."
)


def _floor(verdict: dict, state: ScamState) -> dict:
    """Hard guardrail: credential/fee requests or deceptive links can never be rated safe."""
    asks = {a.lower() for a in state["patterns"].get("asks_for", [])}
    risky_link = any(l["risky"] for l in state["links"])
    danger = (bool(asks & {"otp", "pin", "password", "money"}) and bool(state["patterns"].get("tactics"))) or risky_link
    if danger and verdict.get("label") in ("Looks safe", "Not sure"):
        verdict["label"], verdict["confidence"] = "Likely scam", max(verdict.get("confidence", 0.6), 0.7)
        verdict["guardrail"] = "Upgraded: asks for money or codes, or contains a deceptive link."
    return verdict


def explainer(state: ScamState) -> ScamState:
    findings = {"message": state["message"], "links": state["links"], "patterns": state["patterns"], "verify": state["verify"]}
    verdict = _floor(json_call(SYSTEM, json.dumps(findings)), state)
    log = list(state.get("log", []))
    log.append(f"[explainer] verdict: {verdict.get('label')} ({verdict.get('confidence', 0):.0%})")
    return {**state, "verdict": verdict, "log": log}
