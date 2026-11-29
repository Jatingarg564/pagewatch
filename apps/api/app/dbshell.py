"""`uv run dbshell`: open psql against DATABASE_URL.

The password is passed through the PGPASSWORD environment variable of the psql
child process only. It is never printed and never appears in the command line
(which other processes on the machine could see).
"""

import os
import subprocess
import sys

from sqlalchemy.engine import URL, make_url

from app.config import get_settings


def build_psql_command(database_url: str, psql_path: str) -> tuple[list[str], dict[str, str]]:
    """Return (argv, extra_env) for psql. extra_env holds only variables to add."""
    url = make_url(database_url)
    extra_env = {"PGPASSWORD": url.password} if url.password else {}
    # Rebuild the URL as "postgresql://" with no password. (url.set(password=None)
    # would NOT work: set() treats None as "keep the current value".)
    plain = URL.create(
        drivername="postgresql",
        username=url.username,
        host=url.host,
        port=url.port,
        database=url.database,
        query=url.query,
    )
    return [psql_path, plain.render_as_string(hide_password=False)], extra_env


def main() -> None:
    settings = get_settings()
    argv, extra_env = build_psql_command(settings.DATABASE_URL, settings.PSQL_PATH)
    try:
        result = subprocess.run(argv, env={**os.environ, **extra_env}, check=False)
    except FileNotFoundError:
        sys.exit(f"psql not found at {settings.PSQL_PATH!r}. Set PSQL_PATH in .env.")
    sys.exit(result.returncode)
