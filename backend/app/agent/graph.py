"""EXERCISE 4: Connect the three LangGraph nodes.

Implement a function named build_graph().

Graph order:
  START -> clean_description -> extract_requirements
        -> validate_requirements -> END

Hint:
  from langgraph.graph import StateGraph, START, END

Use JobAnalysisState as the state schema and return builder.compile().
"""

from langgraph.graph import StateGraph, START, END
from app.agent.state import JobAnalysisState
from app.agent.nodes import (clean_description, extract_requirements, validate_requirements)


def build_graph():
    # 1) Creating the graph with shared state
    builder = StateGraph(JobAnalysisState)

    # 2) Register your nodes
    builder.add_node("cleaned_description", clean_description)

    builder.add_node("extract_requirements", extract_requirements)

    builder.add_node("validate_requirements", validate_requirements)

    # 3) Connecting the nodes
    builder.add_edge(START, "cleaned_description")
    builder.add_edge("cleaned_description", "extract_requirements")
    builder.add_edge("extract_requirements", "validate_requirements")
    builder.add_edge("validate_requirements", END)

    # 4) Compile the graph
    return builder.compile()

app = build_graph()