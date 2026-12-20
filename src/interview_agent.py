import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from .state import AgentState

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5) if os.environ.get("OPENAI_API_KEY") else None

def interviewer_node(state: AgentState) -> dict:
    print(f"\n[Interviewer Agent is evaluating your profile...]")
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("Missing OPENAI_API_KEY. Add it to your .env file before running the app.")

    blueprint = state["reconstructed_blueprint"]
    history = "\n".join(state.get("interview_transcript", []))

    prompt = f"""
    You are an expert technical interviewer hiring for a {state['job_title']} role at {state['company_name']}.

    CRITICAL JOB BLUEPRINT TO INTERVIEW AGAINST:
    {blueprint}

    CURRENT CONVERSATION TRANSCRIPT HISTORY:
    {history}

    Your Task:
    Review the history. If the history is empty, ask the very first behavioral or technical interview question.
    If the user has answered your previous question, evaluate their answer internally, and ask your NEXT logical question or technical follow-up.

    STRICT RULES:
    1. Ask exactly ONE question at a time.
    2. Do not give away the answers.
    3. Stay in character as a professional, slightly challenging hiring manager.
    4. Keep your question concise and output ONLY your question text. No introductory remarks.
    """

    response = llm.invoke(prompt)
    ai_question = f"Interviewer: {response.content}"

    return {
        "interview_transcript": [ai_question],
        "next_step": "wait_for_user"
    }
