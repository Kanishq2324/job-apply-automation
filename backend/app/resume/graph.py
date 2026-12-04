from langgraph.graph import StateGraph, START, END

from app.resume.state import ResumeAnalysisState
from app.resume.nodes import extract_resume_profile


def build_resume_graph():
    graph = StateGraph(ResumeAnalysisState)

    # register the extraction node
    graph.add_node("extract_resume_profile", extract_resume_profile)

    # define workflow
    graph.add_edge(START, "extract_resume_profile")
    graph.add_edge("extract_resume_profile", END)

    return graph.compile()


resume_app = build_resume_graph()