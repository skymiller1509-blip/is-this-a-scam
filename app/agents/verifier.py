"""Verifier: explains how to check the claim through official channels, never via the message's own contacts."""
import json
from app.llm import json_call
from app.state import ScamState

SYSTEM = (
    "Given a suspicious message and analysis, explain how the person can safely verify it. Rules: never tell them to "
    "use any phone number, link, or email contained in the message; point them to the official app, the number on the "
    "back of their card, the company's official website typed by hand, or calling the family member on their old known "
    "number. Return JSON: {\"steps\": [up to 3 short steps], \"official_channel\": short description or null}."
)


def verifier(state: ScamState) -> ScamState:
    out = json_call(SYSTEM, json.dumps({"message": state["message"], "patterns": state["patterns"]}))
    log = list(state.get("log", []))
    log.append("[verifier] safe verification steps prepared (no contacts from the message used)")
    return {**state, "verify": {"steps": out.get("steps", [])[:3], "official_channel": out.get("official_channel")}, "log": log}
