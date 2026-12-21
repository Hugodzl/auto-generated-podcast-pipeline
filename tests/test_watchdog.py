from datetime import datetime, timedelta
from pathlib import Path

import pytest

from rabbit_hole import watchdog
from rabbit_hole.state import State

MIGRATIONS = Path(__file__).parent.parent / "migrations"
NOW = datetime(2026, 12, 29, 17, 0)


def _db(tmp_path, *runs):
    """runs: (days_ago, status, episodes)."""
    state = State(tmp_path / "state.db", MIGRATIONS)
    state.init()
    for days_ago, status, episodes in runs:
        at = (NOW - timedelta(days=days_ago)).isoformat()
        state.conn.execute(
            "INSERT INTO runs (started_at, finished_at, status, episodes_generated) "
            "VALUES (?,?,?,?)", (at, at, status, episodes))
    state.conn.commit()
    state.conn.close()
    return tmp_path / "state.db"


def test_quiet_when_a_run_succeeded_within_8_days(tmp_path):
    assert watchdog.overdue_message(_db(tmp_path, (7.9, "ok", 2)), NOW) is None


def test_alerts_once_8_days_pass_without_success(tmp_path):
    msg = watchdog.overdue_message(_db(tmp_path, (8, "ok", 2)), NOW)
    assert "8 days" in msg and "2026-12-21" in msg


@pytest.mark.parametrize("status, episodes", [
    ("failed", None), ("aborted", None), ("running", None), ("partial", None),
])
def test_runs_that_filed_nothing_do_not_reset_the_clock(tmp_path, status, episodes):
    db = _db(tmp_path, (15, "ok", 2), (1, status, episodes))
    assert watchdog.overdue_message(db, NOW) is not None


def test_partial_run_with_an_episode_counts_as_success(tmp_path):
    db = _db(tmp_path, (15, "ok", 2), (1, "partial", 1))
    assert watchdog.overdue_message(db, NOW) is None


def test_never_succeeded_is_measured_from_the_first_run(tmp_path):
    assert watchdog.overdue_message(_db(tmp_path, (3, "failed", None)), NOW) is None
    msg = watchdog.overdue_message(_db(tmp_path, (9, "failed", None)), NOW)
    assert "no successful run" in msg


def test_fresh_install_with_no_runs_is_quiet(tmp_path):
    assert watchdog.overdue_message(_db(tmp_path), NOW) is None


def test_missing_database_alerts_and_is_not_created(tmp_path):
    db = tmp_path / "nope.db"
    assert "cannot read" in watchdog.overdue_message(db, NOW)
    assert not db.exists()


@pytest.fixture
def posted(tmp_path, monkeypatch):
    sent = []
    monkeypatch.setattr(watchdog, "DB_PATH", tmp_path / "state.db")
    monkeypatch.setattr(watchdog, "CONFIG_PATH", tmp_path / "missing.toml")
    monkeypatch.setattr(watchdog.keyring, "get_password",
                        lambda service, key: f"https://hook/{service}/{key}")
    monkeypatch.setattr(watchdog, "post_discord",
                        lambda hook, msg: sent.append((hook, msg)))
    return sent


def test_main_posts_even_if_config_is_broken(posted):
    # no database and no config: the alert must still reach the usual channel
    assert watchdog.main() == 0
    assert posted[0][0] == "https://hook/rabbit_hole/discord_webhook_url"


def test_main_posts_nothing_when_healthy(tmp_path, posted, monkeypatch):
    _db(tmp_path)
    assert watchdog.main() == 0
    assert posted == []
