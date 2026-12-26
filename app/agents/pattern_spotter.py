"""Pattern Spotter: matches the message against known scam scripts, quoting the exact words."""
from app.llm import json_call
from app.state import ScamState

SYSTEM = (
    "You are a fraud analyst. Identify scam tactics in the message. Known scripts include: fake bank/account-blocked "
    "alerts, OTP/PIN requests, POS or transfer 'reversal' requests, job offers that require a fee, prize or lottery wins, "
    "crypto/investment doubling, parcel or customs release fees, 'Mum/Dad this is my new number', romance or emergency "
    "money requests, fake government grants, tech support, impersonation of a known brand. "
    "Return JSON: {\"tactics\": [{\"name\": short name, \"quote\": exact words from the message that show it, "
    "\"why\": one plain sentence}], \"impersonates\": brand or person or null, \"asks_for\": list of what the SENDER asks the reader to hand over or do "
    "(money, OTP, PIN, password, personal info, click link, call number, install app); a code the reader is told to keep secret is NOT asked for }. "
    "Only report tactics actually present, each quote must appear verbatim in the message. A normal legitimate message "
    "(e.g. an OTP you requested that says never share it) may have zero tactics."
)


def pattern_spotter(state: ScamState) -> ScamState:
    out = json_call(SYSTEM, state["message"])
    msg = state["message"].lower()
    tactics = [t for t in out.get("tactics", []) if t.get("quote") and t["quote"].lower() in msg]  # guardrail: no invented quotes
    patterns = {"tactics": tactics, "impersonates": out.get("impersonates"), "asks_for": out.get("asks_for", [])}
    log = list(state.get("log", []))
    dropped = len(out.get("tactics", [])) - len(tactics)
    log.append(f"[pattern-spotter] {len(tactics)} tactic(s) found" + (f", {dropped} dropped (quote not in message)" if dropped else ""))
    return {**state, "patterns": patterns, "log": log}
