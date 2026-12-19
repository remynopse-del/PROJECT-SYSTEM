import json
from project_system.cli import main


def test_simulation_cli_round_trip(tmp_path, monkeypatch, capsys):
    save = tmp_path / "world.json"
    monkeypatch.setattr("sys.argv", ["project-system", "sim-init",
                                    "--world-id", "cli-world", "--seed", "19",
                                    "--save", str(save)])
    main()
    capsys.readouterr()
    monkeypatch.setattr("sys.argv", ["project-system", "sim-add-entity",
                                    "--save", str(save), "--entity-id", "hero",
                                    "--attributes", '{"strength": 10}'])
    main()
    capsys.readouterr()
    monkeypatch.setattr("sys.argv", ["project-system", "sim-act",
                                    "--save", str(save), "--entity-id", "hero",
                                    "--action", "adjust_attribute",
                                    "--attribute", "strength", "--delta", "2"])
    main()
    capsys.readouterr()
    monkeypatch.setattr("sys.argv", ["project-system", "sim-status",
                                    "--save", str(save)])
    main()
    result = json.loads(capsys.readouterr().out)
    assert result["event_count"] == 2
    assert result["state"]["entities"]["hero"]["strength"] == 12
