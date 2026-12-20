"""State shared by the research, interview and evaluation nodes."""
from operator import add
from typing import Annotated, TypedDict


class AgentState(TypedDict, total=False):
    company_name: str
    job_title: str
    raw_search_results: list[str]
    reconstructed_blueprint: str
    interview_transcript: Annotated[list[str], add]
    evaluation_report: str
    next_step: str
