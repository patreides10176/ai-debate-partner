"""User config and database locations for the installed app.

Development still reads ``.env`` from the working directory. The ``debate-partner``
command uses these XDG paths instead, so a pipx install does not write into
the install directory.
"""

import os
from pathlib import Path

from dotenv import dotenv_values

CONFIG_TEMPLATE = """\
# Debate Partner configuration.
# LLM_PROVIDER: mock, grok, anthropic, or openai.
# mock needs no API key and is the default.
LLM_PROVIDER=mock
LLM_MODEL=
LLM_API_KEY=
LLM_BASE_URL=
LLM_TIMEOUT_SECONDS=60
RESEARCH_PROVIDER=mock
"""


def config_dir() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "debate-partner"


def data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(base) / "debate-partner"


def config_file() -> Path:
    return config_dir() / "config.env"


def database_path() -> Path:
    return data_dir() / "debate.db"


def database_url() -> str:
    return "sqlite:///" + database_path().as_posix()


def ensure_config() -> Path:
    """Create the config file on first use and return its path."""
    path = config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(CONFIG_TEMPLATE, encoding="utf-8")
    return path


def ensure_data_dir() -> Path:
    path = data_dir()
    path.mkdir(parents=True, exist_ok=True)
    return path


def apply_config_to_environ() -> Path:
    """Load the user config into the environment without overriding real env vars.

    ``DATABASE_URL`` falls back to the XDG data directory when the config and
    the environment both leave it unset.
    """
    path = ensure_config()
    ensure_data_dir()
    loaded = dotenv_values(path)
    for key, value in loaded.items():
        if value is None:
            continue
        os.environ.setdefault(key, value)
    os.environ.setdefault("DATABASE_URL", database_url())
    return path
