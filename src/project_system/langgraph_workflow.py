"""Optional LangGraph adapter for durable, human-reviewed research workflows.

SQLite remains the canonical evidence store. Checkpoints contain only serializable
workflow state and source references; callers must provide a persistent checkpointer
for production use.
"""
from __future__ import annotations

from typing import Any, TypedDict

from .agents import IndependentReviewer, ResearchDraft, ResearchTask, SpecialistAgent


class ResearchWorkflowState(TypedDict, total=False):
    question: str
    tasks: list[dict[str, Any]]
    drafts: list[dict[str, Any]]
    citation_errors: list[str]
    review: str
    human_decision: str
    status: str


def build_langgraph_research_workflow(
    specialists: dict[str, SpecialistAgent],
    reviewer: IndependentReviewer,
    *,
    checkpointer: Any,
):
    """Build a resumable research graph.

    A checkpointer is mandatory. Use a durable backend for restart recovery; an
    in-memory saver is suitable only for tests. The caller must supply a stable
    configurable.thread_id when invoking and resuming the compiled graph.
    """
    if checkpointer is None:
        raise ValueError("A checkpointer is required; configure durable persistence")
    if not specialists:
        raise ValueError("At least one specialist is required")

    try:
        from langgraph.graph import END, START, StateGraph
        from langgraph.types import interrupt
    except ImportError as exc:
        raise RuntimeError(
            "LangGraph is optional; install PROJECT-SYSTEM with the langgraph extra"
        ) from exc

    registered = dict(specialists)

    def research_node(state: ResearchWorkflowState) -> dict[str, Any]:
        question = state.get("question", "").strip()
        task_specs = state.get("tasks", [])
        if not question or not task_specs:
            raise ValueError("A question and at least one research task are required")

        drafts: list[dict[str, Any]] = []
        errors: list[str] = []
        for spec in task_specs:
            task = ResearchTask(
                question=str(spec["question"]),
                domain=str(spec["domain"]),
                allowed_source_ids=tuple(str(x) for x in spec["allowed_source_ids"]),
                context=str(spec.get("context", "")),
            )
            agent = registered.get(task.domain)
            if agent is None:
                errors.append(f"No specialist registered for domain: {task.domain}")
                continue
            draft = agent.research(task)
            allowed = set(task.allowed_source_ids)
            for source_id in draft.source_ids:
                if source_id not in allowed:
                    errors.append(f"{task.domain}: unregistered citation {source_id}")
            drafts.append({
                "domain": draft.domain,
                "answer": draft.answer,
                "source_ids": list(draft.source_ids),
                "limitations": draft.limitations,
            })

        if not drafts:
            raise ValueError("No specialist produced a research draft")
        return {"drafts": drafts, "citation_errors": errors}

    def review_node(state: ResearchWorkflowState) -> dict[str, str]:
        drafts = tuple(
            ResearchDraft(
                domain=str(item["domain"]),
                answer=str(item["answer"]),
                source_ids=tuple(str(x) for x in item["source_ids"]),
                limitations=str(item.get("limitations", "")),
            )
            for item in state.get("drafts", [])
        )
        review = reviewer.review(str(state["question"]), drafts)
        return {"review": review}

    def human_review_node(state: ResearchWorkflowState) -> dict[str, str]:
        # Keep this node side-effect-free before interrupt: LangGraph replays the
        # node from its beginning when a paused workflow is resumed.
        decision = interrupt({
            "type": "project_system_research_review",
            "question": state["question"],
            "drafts": state.get("drafts", []),
            "review": state.get("review", ""),
            "citation_errors": state.get("citation_errors", []),
            "allowed_decisions": ["approve", "reject"],
        })
        if decision not in {"approve", "reject"}:
            raise ValueError("Human decision must be exactly 'approve' or 'reject'")
        status = "human_approved" if decision == "approve" else "human_rejected"
        if state.get("citation_errors"):
            status = "needs_citation_repair"
        return {"human_decision": decision, "status": status}

    builder = StateGraph(ResearchWorkflowState)
    builder.add_node("research", research_node)
    builder.add_node("review", review_node)
    builder.add_node("human_review", human_review_node)
    builder.add_edge(START, "research")
    builder.add_edge("research", "review")
    builder.add_edge("review", "human_review")
    builder.add_edge("human_review", END)
    return builder.compile(checkpointer=checkpointer)
