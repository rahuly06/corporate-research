import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from .state import AgentState

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1) if os.environ.get("OPENAI_API_KEY") else None

def evaluation_node(state: AgentState) -> dict:
    print(f"\n[Evaluator Agent]: Analyzing your performance score...")
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("Missing OPENAI_API_KEY. Add it to your .env file before running the app.")

    transcript = "\n".join(state["interview_transcript"])
    blueprint = state["reconstructed_blueprint"]

    prompt = f"""
    You are an executive interview performance coach. Analyze the following transcript of a mock interview session.

    ROLE OBJECTIVE: {state['job_title']} at {state['company_name']}
    JOB SPECIFICATIONS REFERENCE:
    {blueprint}

    INTERVIEW TRANSCRIPT DETAILED RECORD:
    {transcript}

    Provide a comprehensive evaluation breakdown formatted in clean Markdown syntax:
    1. **Overall Performance Score** (Scale of 1-10 with detailed justification)
    2. **Technical Skill Strengths** (Where did the candidate prove factual mastery?)
    3. **Identified Gaps & Weaknesses** (Where did they hallucinate, lack depth, or miss structural requirements?)
    4. **Actionable Recommendations** (Provide revised sample answers using the STAR method for any weak points)
    """

    response = llm.invoke(prompt)

    return {
        "evaluation_report": response.content,
        "next_step": "end"
    }
