"""LangGraph pipeline: Link Inspector -> Pattern Spotter -> Verifier -> Explainer."""
from langgraph.graph import StateGraph, END
from app.state import ScamState
from app.agents.link_inspector import link_inspector
from app.agents.pattern_spotter import pattern_spotter
from app.agents.verifier import verifier
from app.agents.explainer import explainer


def build_graph():
    g = StateGraph(ScamState)
    for name, fn in [("links", link_inspector), ("patterns", pattern_spotter), ("verify", verifier), ("explain", explainer)]:
        g.add_node(name, fn)
    g.set_entry_point("links")
    g.add_edge("links", "patterns")
    g.add_edge("patterns", "verify")
    g.add_edge("verify", "explain")
    g.add_edge("explain", END)
    return g.compile()


GRAPH = build_graph()


def check(message: str) -> dict:
    return GRAPH.invoke({"message": message[:4000], "log": []})
