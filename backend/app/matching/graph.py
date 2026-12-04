
from langgraph.graph import StateGraph, START, END

from app.matching.state import MatchingState

from app.matching.nodes import (
    assess_candidate_match,
    calculate_match_scores,
    validate_match_report,
)


def build_matching_graph():
    graph = StateGraph(MatchingState)

    graph.add_node(
        "assess_candidate_match",
        assess_candidate_match,
    )

    graph.add_node(
        "calculate_match_scores",
        calculate_match_scores,
    )

    graph.add_node(
        "validate_match_report",
        validate_match_report,
    )

    graph.add_edge(
        START,
        "assess_candidate_match",
    )

    graph.add_edge(
        "assess_candidate_match",
        "calculate_match_scores",
    )

    graph.add_edge(
        "calculate_match_scores",
        "validate_match_report",
    )

    graph.add_edge(
        "validate_match_report",
        END,
    )

    return graph.compile()


matching_app = build_matching_graph()
