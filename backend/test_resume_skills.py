from app.agent.llm import get_llm
from app.resume.schemas import ResumeProfile

llm = get_llm(num_predict=1000)

structured_llm = llm.with_structured_output(
    ResumeProfile,
    method="json_schema",
)

test_text = """
SKILLS SUMMARY

Languages: C++, JavaScript, TypeScript, Python, Go.

Frameworks & Backend: Node.js, NestJS, Express.js,
React.js, Streamlit, REST APIs, WebSockets, BullMQ.

ML & GenAI: LangChain, LangGraph, LangSmith, RAG,
LLM Tool Calling, ChromaDB, Sarvam, Scikit-learn, SHAP.

Databases & Tools: PostgreSQL, Redis, MongoDB, MySQL,
Pinecone, AWS S3, Git, FFmpeg, Power BI.
"""

result = structured_llm.invoke(
    f"""
    Extract the technical skills explicitly listed below.
    Put every listed skill into technical_skills.
    Do not omit any skill and do not infer additional skills.

    {test_text}
    """
)

print(result.model_dump_json(indent=2))