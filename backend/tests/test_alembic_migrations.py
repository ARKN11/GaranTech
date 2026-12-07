import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, inspect


def run_alembic(backend_dir: Path, database_url: str, *arguments: str) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["DATABASE_URL"] = database_url
    return subprocess.run(
        [sys.executable, "-m", "alembic", *arguments],
        cwd=backend_dir,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def test_initial_migration_upgrades_and_downgrades(tmp_path: Path) -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    database_url = f"sqlite:///{(tmp_path / 'migration.db').as_posix()}"

    upgrade = run_alembic(backend_dir, database_url, "upgrade", "head")
    assert upgrade.returncode == 0, upgrade.stdout + upgrade.stderr

    engine = create_engine(database_url)
    try:
        inspector = inspect(engine)
        assert {"customers", "devices", "repair_requests", "alembic_version"} <= set(
            inspector.get_table_names()
        )
        device_indexes = {
            index["name"] for index in inspector.get_indexes("devices")
        }
        assert "uq_devices_customer_serial_not_null" in device_indexes

        request_foreign_keys = inspector.get_foreign_keys("repair_requests")
        assert any(
            fk["constrained_columns"] == ["device_id", "customer_id"]
            and fk["referred_columns"] == ["device_id", "customer_id"]
            for fk in request_foreign_keys
        )
    finally:
        engine.dispose()

    downgrade = run_alembic(backend_dir, database_url, "downgrade", "base")
    assert downgrade.returncode == 0, downgrade.stdout + downgrade.stderr

    engine = create_engine(database_url)
    try:
        assert not {"customers", "devices", "repair_requests"} & set(
            inspect(engine).get_table_names()
        )
    finally:
        engine.dispose()
