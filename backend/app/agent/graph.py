"""EXERCISE 4: Connect the three LangGraph nodes.

Implement a function named build_graph().

Graph order:
  START -> clean_description -> extract_requirements
        -> validate_requirements -> END

Hint:
  from langgraph.graph import StateGraph, START, END

Use JobAnalysisState as the state schema and return builder.compile().
"""
