from langgraph.graph import StateGraph, END

from src.agents import (
    security_and_triage_agent,
    extractor_worker_agent,
    reviewer_critic_agent,
)
from src.state import NabeehState


def route_after_triage(state: NabeehState) -> str:
    if not state.get("is_safe", False) or state.get("route") == "blocked":
        return "end"
    return "worker"


def route_after_review(state: NabeehState) -> str:
    if state.get("review_passed", False) or state.get("retry_count", 0) >= 2:
        return "end"
    return "worker"


def build_nabeeh_graph():
    graph = StateGraph(NabeehState)

    graph.add_node("triage", security_and_triage_agent)
    graph.add_node("worker", extractor_worker_agent)
    graph.add_node("reviewer", reviewer_critic_agent)

    graph.set_entry_point("triage")

    graph.add_conditional_edges(
        "triage",
        route_after_triage,
        {
            "worker": "worker",
            "end": END,
        },
    )

    graph.add_edge("worker", "reviewer")

    graph.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "worker": "worker",
            "end": END,
        },
    )

    return graph.compile()


def run_nabeeh(subject: str, body: str, sender: str = "unknown@example.com") -> NabeehState:
    app = build_nabeeh_graph()
    initial_state: NabeehState = {
        "raw_subject": subject,
        "raw_body": body,
        "sender": sender,
        "is_safe": False,
        "security_flags": [],
        "sanitized_body": "",
        "masked_pii_count": 0,
        "category": "",
        "priority": "",
        "route": "",
        "summary": "",
        "deadlines": [],
        "action_items": [],
        "tool_results": [],
        "review_passed": False,
        "review_feedback": "",
        "retry_count": 0,
        "logs": [],
        "status": "running",
    }
    return app.invoke(initial_state)
