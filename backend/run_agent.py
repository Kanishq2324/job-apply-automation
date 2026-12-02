
from pprint import pprint
from app.agent.graph import app


# Sample job description
job_description = """
We are hiring an AI Engineer.

Required skills:
- Python
- LangGraph
- FastAPI
- PostgreSQL

Preferred skills:
- Docker
- AWS

Responsibilities:
- Develop agentic AI workflows.
- Build REST APIs.
- Integrate LLMs into applications.

Experience: 1-3 years.
"""


# Initial state of our graph
initial_state = {
    "job_url": "https://example.com/jobs/ai-engineer",
    "raw_description": job_description
}


def main():

    print("\n===== STARTING LANGGRAPH =====")

    # Execute the entire graph
    final_state = app.invoke(initial_state)

    print("\n===== EXTRACTED REQUIREMENTS =====")
    pprint(final_state.get("requirements"))

    print("\n===== VALIDATION ERRORS =====")
    pprint(final_state.get("validation_errors"))

    print("\n===== COMPLETE FINAL STATE =====")
    pprint(final_state)


if __name__ == "__main__":
    main()
