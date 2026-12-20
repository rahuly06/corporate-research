"""One graph invocation per user action, with isolated in-memory sessions."""
from uuid import uuid4

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from .state import AgentState
from .search_agent import archeologist_search_node
from .reconstruction_agent import reconstruction_node
from .interview_agent import interviewer_node
from .evaluator_agent import evaluation_node


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("search", archeologist_search_node)
    graph.add_node("reconstruct", reconstruction_node)
    graph.add_node("interview", interviewer_node)
    graph.add_node("evaluate", evaluation_node)
    graph.set_conditional_entry_point(
        lambda state: state["next_step"],
        {"start": "search", "continue": "interview", "evaluate": "evaluate"},
    )
    graph.add_edge("search", "reconstruct")
    graph.add_edge("reconstruct", "interview")
    graph.add_edge("interview", END)
    graph.add_edge("evaluate", END)
    return graph.compile(checkpointer=MemorySaver())


def new_session():
    return {"configurable": {"thread_id": uuid4().hex}}


def start(company: str, role: str):
    if not company.strip() or not role.strip():
        raise ValueError("Enter both a company and a job title.")
    return {"company_name": company.strip(), "job_title": role.strip(),
            "interview_transcript": [], "raw_search_results": [], "next_step": "start"}


def answer(text: str):
    return {"interview_transcript": ["Candidate User Answer: " + text.strip()],
            "next_step": "continue"}
