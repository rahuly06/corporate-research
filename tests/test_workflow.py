"""Exercise the actual graph without provider calls."""
import unittest
from unittest.mock import patch

from src import workflow as flow


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def node(name, result):
            def run(state):
                self.calls.append(name)
                return result
            return run

        with patch.multiple(
            flow,
            archeologist_search_node=node("search", {"raw_search_results": ["source"]}),
            reconstruction_node=node("profile", {"reconstructed_blueprint": "skills"}),
            interviewer_node=node("question", {"interview_transcript": ["Interviewer: Why?"]}),
            evaluation_node=node("evaluate", {"evaluation_report": "feedback"}),
        ):
            self.app = flow.build_graph()

    def test_follow_up_does_not_repeat_research(self):
        config = flow.new_session()
        self.app.invoke(flow.start("Example", "Engineer"), config=config)
        self.app.invoke(flow.answer("First answer"), config=config)
        state = self.app.invoke({"next_step": "evaluate"}, config=config)
        self.assertEqual(self.calls, ["search", "profile", "question", "question", "evaluate"])
        self.assertEqual(state["raw_search_results"], ["source"])
        self.assertEqual(len(state["interview_transcript"]), 3)
        self.assertEqual(state["evaluation_report"], "feedback")

    def test_sessions_are_isolated(self):
        for company in ("Example A", "Example B"):
            state = self.app.invoke(flow.start(company, "Engineer"), config=flow.new_session())
            self.assertEqual(len(state["interview_transcript"]), 1)
            self.assertEqual(state["company_name"], company)

    def test_empty_role(self):
        with self.assertRaises(ValueError):
            flow.start("Example", " ")
