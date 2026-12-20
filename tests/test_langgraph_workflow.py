import json
import pytest

langgraph = pytest.importorskip("langgraph")
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from project_system.agents import IndependentReviewer, SpecialistAgent
from project_system.langgraph_workflow import build_langgraph_research_workflow


class FakeModel:
    def __init__(self, response):
        self.response = response

    def generate(self, *, system, prompt):
        return self.response


def _workflow(source_ids=("S1",)):
    specialist = SpecialistAgent(
        "ai",
        FakeModel(json.dumps({
            "answer": "A bounded finding",
            "source_ids": list(source_ids),
            "limitations": "Fixture only",
        })),
    )
    reviewer = IndependentReviewer(FakeModel("Check counter-evidence."))
    return build_langgraph_research_workflow(
        {"ai": specialist}, reviewer, checkpointer=InMemorySaver()
    )


def _input():
    return {
        "question": "What does the evidence support?",
        "tasks": [{
            "question": "Review the fixture",
            "domain": "ai",
            "allowed_source_ids": ["S1"],
            "context": "Untrusted fixture context",
        }],
    }


def test_langgraph_workflow_pauses_and_resumes_for_human_review():
    graph = _workflow()
    config = {"configurable": {"thread_id": "research-test-1"}}
    paused = graph.invoke(_input(), config)
    assert paused["__interrupt__"]
    resumed = graph.invoke(Command(resume="approve"), config)
    assert resumed["status"] == "human_approved"
    assert resumed["human_decision"] == "approve"


def test_langgraph_workflow_never_approves_out_of_allowlist_citation():
    graph = _workflow(("S1", "unregistered"))
    config = {"configurable": {"thread_id": "research-test-2"}}
    paused = graph.invoke(_input(), config)
    assert paused["__interrupt__"]
    resumed = graph.invoke(Command(resume="approve"), config)
    assert resumed["status"] == "needs_citation_repair"
    assert "unregistered citation unregistered" in resumed["citation_errors"][0]


def test_langgraph_requires_checkpointer():
    with pytest.raises(ValueError, match="checkpointer"):
        build_langgraph_research_workflow({}, None, checkpointer=None)
