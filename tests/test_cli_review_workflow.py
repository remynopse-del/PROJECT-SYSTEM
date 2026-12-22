import json
import sys

from project_system.cli import main


def _run_cli(monkeypatch, database, *arguments):
    monkeypatch.setattr(sys, "argv", ["project-system", "--db", str(database), *arguments])
    main()


def test_cli_can_link_review_and_export_a_claim(tmp_path, monkeypatch, capsys):
    database = tmp_path / "knowledge.db"

    _run_cli(monkeypatch, database, "add-claim", "--text", "A documented claim")
    claim_output = capsys.readouterr().out.strip()
    claim_id = claim_output.split()[-1]

    _run_cli(
        monkeypatch, database, "add-source",
        "--title", "Primary source", "--url", "https://example.org/primary",
    )
    source_id = capsys.readouterr().out.strip().split()[-1]

    _run_cli(
        monkeypatch, database, "link-source",
        "--claim-id", claim_id, "--source-id", source_id,
        "--relationship", "supports", "--locator", "page 12",
    )
    assert "as supports" in capsys.readouterr().out

    _run_cli(
        monkeypatch, database, "review-source-link",
        "--claim-id", claim_id, "--source-id", source_id,
        "--relationship", "supports", "--assessment", "supports",
        "--rationale", "Inspected source passage directly supports the claim.",
        "--reviewer", "human",
    )
    assert "inspection" in capsys.readouterr().out

    _run_cli(
        monkeypatch, database, "set-claim-review",
        "--claim-id", claim_id, "--status", "approved", "--reviewer", "human",
    )
    assert "approved" in capsys.readouterr().out

    _run_cli(monkeypatch, database, "export-reviewed")
    payload = json.loads(capsys.readouterr().out)
    assert len(payload["items"]) == 1
    assert payload["items"][0]["claim_id"] == claim_id
    assert payload["items"][0]["sources"][0]["locator"] == "page 12"
