from app.dbshell import build_psql_command

URL = "postgresql+asyncpg://pagewatcher:s3cret-pw@localhost:5432/pagewatch"


def test_dbshell_drops_asyncpg_driver() -> None:
    argv, _env = build_psql_command(URL, "psql")
    assert argv[1] == "postgresql://pagewatcher@localhost:5432/pagewatch"


def test_dbshell_password_not_in_argv() -> None:
    argv, env = build_psql_command(URL, "psql")
    assert all("s3cret-pw" not in arg for arg in argv)
    assert env["PGPASSWORD"] == "s3cret-pw"


def test_dbshell_without_password_adds_no_env() -> None:
    # The second value is only the variables dbshell *adds*; main() merges them
    # into the current environment.
    _argv, extra_env = build_psql_command("postgresql+asyncpg://u@localhost/db", "psql")
    assert extra_env == {}


def test_dbshell_uses_psql_path() -> None:
    argv, _env = build_psql_command(URL, r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    assert argv[0] == r"C:\Program Files\PostgreSQL\18\bin\psql.exe"
