"""Property-based tests for high-value PROJECT-SYSTEM invariants."""

import sqlite3
import tempfile
from pathlib import Path

from hypothesis import given, settings, strategies as st

from project_system.memory_backup import create_backup, restore_backup, verify_backup
from project_system.simulation import Ruleset, WorldSimulation
from project_system.sources import Source


@given(
    max_level=st.integers(min_value=1, max_value=200),
    xp_per_level=st.integers(min_value=1, max_value=1000),
    experiences=st.lists(st.integers(min_value=-10_000, max_value=1_000_000), min_size=1, max_size=50),
)
def test_level_for_xp_is_bounded_and_monotonic(max_level, xp_per_level, experiences):
    rules = Ruleset(xp_per_level=xp_per_level, max_level=max_level)
    levels = [rules.level_for_xp(xp) for xp in sorted(experiences)]

    assert all(1 <= level <= max_level for level in levels)
    assert levels == sorted(levels)


@given(
    actions=st.lists(
        st.one_of(
            st.tuples(st.just("adjust"), st.integers(min_value=-10, max_value=10)),
            st.tuples(st.just("skill"), st.integers(min_value=1, max_value=100)),
        ),
        min_size=0,
        max_size=30,
    ),
    seed=st.integers(min_value=0, max_value=2**32 - 1),
)
@settings(max_examples=60, deadline=None)
def test_generated_event_sequences_replay_to_identical_state(actions, seed):
    world = WorldSimulation.create("property-world", seed, Ruleset(attribute_max=1000))
    world.add_entity("hero", {"strength": 500})

    for action, value in actions:
        if action == "adjust":
            world.act("hero", "adjust_attribute", attribute="strength", delta=value)
        else:
            world.act("hero", "skill_check", difficulty=value)

    replayed = world.replay()
    assert replayed.state.to_dict() == world.state.to_dict()
    assert [event.to_dict() for event in replayed.events] == [
        event.to_dict() for event in world.events
    ]


@given(
    title=st.text(min_size=1, max_size=80).filter(lambda value: bool(value.strip())),
    replacement_title=st.text(min_size=1, max_size=80).filter(lambda value: bool(value.strip())),
    path=st.text(alphabet=st.characters(whitelist_categories=("Ll", "Lu", "Nd")), min_size=1, max_size=40),
)
def test_source_url_identity_does_not_depend_on_title(title, replacement_title, path):
    url = f"https://example.test/{path}"
    first = Source(title, url=url)
    second = Source(replacement_title, url=url)

    assert first.source_id == second.source_id
    assert first.title == title.strip()
    assert second.title == replacement_title.strip()


@given(note=st.text(max_size=500))
@settings(max_examples=30, deadline=None)
def test_backup_restore_preserves_arbitrary_sqlite_text(note):
    # Hypothesis generates multiple examples per test invocation, so each
    # example needs its own isolated filesystem rather than pytest tmp_path.
    with tempfile.TemporaryDirectory() as temporary_directory:
        tmp_path = Path(temporary_directory)
        database = tmp_path / "knowledge.db"
        archive = tmp_path / "backup.zip"
        restored = tmp_path / "restored.db"

        with sqlite3.connect(database) as db:
            db.execute("CREATE TABLE notes (note TEXT NOT NULL)")
            db.execute("INSERT INTO notes VALUES (?)", (note,))

        create_backup(database, archive)
        assert verify_backup(archive)["valid"] is True
        restore_backup(archive, restored)

        with sqlite3.connect(restored) as db:
            assert db.execute("SELECT note FROM notes").fetchone()[0] == note
