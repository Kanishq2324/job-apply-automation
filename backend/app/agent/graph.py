
from langgraph.graph import StateGraph, START, END

from app.agent.nodes import (
    clean_description,
    extract_requirements,
    extract_evidence,
    validate_requirements,
)

from app.agent.state import JobAnalysisState


def build_graph():

    graph = StateGraph(JobAnalysisState)

    # Register nodes
    graph.add_node(
        "clean_description",
        clean_description
    )

    graph.add_node(
        "extract_requirements",
        extract_requirements
    )

    graph.add_node(
        "extract_evidence",
        extract_evidence
    )

    graph.add_node(
        "validate_requirements",
        validate_requirements
    )

    # Define execution order
    graph.add_edge(
        START,
        "clean_description"
    )

    graph.add_edge(
        "clean_description",
        "extract_requirements"
    )

    graph.add_edge(
        "extract_requirements",
        "extract_evidence"
    )

    graph.add_edge(
        "extract_evidence",
        "validate_requirements"
    )

    graph.add_edge(
        "validate_requirements",
        END
    )

    return graph.compile()


app = build_graph()
