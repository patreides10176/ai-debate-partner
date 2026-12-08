"""The CLI keeps config and the database out of the install directory."""

import os
from pathlib import Path

from app.cli import main
from app.runtime import apply_config_to_environ, database_path


def test_show_config_creates_the_xdg_file(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.delenv("DATABASE_URL", raising=False)

    main(["--show-config"])

    config = tmp_path / "config" / "debate-partner" / "config.env"
    assert config.is_file()
    text = config.read_text(encoding="utf-8")
    assert "LLM_PROVIDER=mock" in text
    assert capsys.readouterr().out.strip() == str(config)


def test_apply_config_uses_the_data_dir_and_keeps_env(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("DATABASE_URL", raising=False)

    apply_config_to_environ()

    assert os.environ["LLM_PROVIDER"] == "openai"
    assert os.environ["DATABASE_URL"] == "sqlite:///" + database_path().as_posix()
    assert database_path().parent == tmp_path / "data" / "debate-partner"
    assert "site-packages" not in os.environ["DATABASE_URL"]


def test_version(capsys) -> None:
    try:
        main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    assert capsys.readouterr().out.startswith("debate-partner ")
