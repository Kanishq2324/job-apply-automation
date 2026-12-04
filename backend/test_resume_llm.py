
from app.agent.llm import get_llm
from app.resume.schemas import ResumeProfile

llm = get_llm(num_predict=2500)

structured_llm = llm.with_structured_output(
    ResumeProfile,
    method="json_schema",
)

test_text = """
Kanishq

Experience:
Sasknack.Ai - Software Engineer (March 2026 - Present)
Built backend architecture, PostgreSQL schemas,
and delivered 50+ production APIs.
Worked with React, TypeScript, OpenAI, Redis and BullMQ.

Projects:
AutoML SaaS Engine
Technologies: Python, NumPy, Pandas, Scikit-learn,
Pytest and Joblib.

AI Video Assistant
Technologies: Python, LangChain, Whisper,
Sarvam, ChromaDB, Ollama and Streamlit.

Skills:
C++, JavaScript, TypeScript, Python, Go,
Node.js, NestJS, Express.js, React.js,
PostgreSQL, Redis, MongoDB and MySQL.

Education:
B.Tech in Computer Science Engineering,
Delhi Technological University, 2025.
"""

result = structured_llm.invoke(
    f"""
    Extract every explicitly stated fact from this resume.

    Do not invent information.
    Do not omit technical skills, experience or projects.
    Return empty lists only when information is genuinely absent.

    RESUME:
    {test_text}
    """
)

print(result.model_dump_json(indent=2))
