"""Shared state passed between agents (the memory layer)."""
from typing import List, TypedDict


class ScamState(TypedDict, total=False):
    message: str            # the suspicious message the user pasted
    links: List[dict]       # Link Inspector findings
    patterns: dict          # Pattern Spotter findings
    verify: dict            # Verifier guidance
    verdict: dict           # Explainer's final answer
    log: List[str]          # agent trace
