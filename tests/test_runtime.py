import pytest

from project_system.llm import CallableChatModel
from project_system.models import Claim, Classification
from project_system.runtime import ScofoxRuntime
from project_system.store import KnowledgeStore


def test_runtime_persists_conversation_across_instances(tmp_path):
    database = tmp_path / "scofox.db"
    model = CallableChatModel(lambda system, prompt: "Hello from Scofox.")
    first = ScofoxRuntime(database, model)

    turn = first.chat("Hello")
    assert turn.answer == "Hello from Scofox."
    assert len(turn.session_id) == 36

    second = ScofoxRuntime(database, model)
    history = second.get_history(turn.session_id)
    assert [(item.role, item.content) for item in history] == [
        ("user", "Hello"),
        ("assistant", "Hello from Scofox."),
    ]


def test_runtime_reuses_session_and_supplies_history(tmp_path):
    prompts = []

    def respond(system, prompt):
        prompts.append(prompt)
        return f"reply-{len(prompts)}"

    runtime = ScofoxRuntime(tmp_path / "scofox.db", CallableChatModel(respond))
    first = runtime.chat("First message")
    second = runtime.chat("Second message", session_id=first.session_id)

    assert second.session_id == first.session_id
    assert "First message" in prompts[1]
    assert [item.role for item in runtime.get_history(first.session_id)] == [
        "user", "assistant", "user", "assistant"
    ]


def test_runtime_retrieves_existing_claim_memory(tmp_path):
    database = tmp_path / "scofox.db"
    store = KnowledgeStore(database)
    claim = Claim(
        "Photosynthesis converts light energy into chemical energy.",
        Classification.SCIENTIFIC_THEORY,
        confidence=0.99,
        rationale="Synthetic test fixture.",
    )
    store.add_claim(claim)
    prompts = []
    runtime = ScofoxRuntime(
        database,
        CallableChatModel(lambda system, prompt: prompts.append(prompt) or "A reply."),
    )

    turn = runtime.chat("Explain photosynthesis")

    assert turn.retrieved_claim_ids == (claim.claim_id,)
    assert claim.text in prompts[0]
    assert "not proof" in prompts[0]


def test_failed_model_call_does_not_create_session_or_store_messages(tmp_path):
    database = tmp_path / "scofox.db"

    def fail(system, prompt):
        raise RuntimeError("provider unavailable")

    runtime = ScofoxRuntime(database, CallableChatModel(fail))
    with pytest.raises(RuntimeError, match="provider unavailable"):
        runtime.chat("Please help")

    import sqlite3
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT COUNT(*) FROM conversation_sessions").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0] == 0


def test_runtime_rejects_unknown_session_and_invalid_input(tmp_path):
    runtime = ScofoxRuntime(
        tmp_path / "scofox.db",
        CallableChatModel(lambda system, prompt: "answer"),
    )
    with pytest.raises(KeyError, match="Unknown conversation"):
        runtime.chat("Hello", session_id="missing")
    with pytest.raises(ValueError, match="cannot be empty"):
        runtime.chat("   ")
    with pytest.raises(ValueError, match="exceeds"):
        ScofoxRuntime(
            tmp_path / "other.db",
            CallableChatModel(lambda system, prompt: "answer"),
            max_message_chars=3,
        ).chat("four")
