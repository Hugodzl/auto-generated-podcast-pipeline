"""Missed-run alert, run daily by its own Scheduled Task.

The pipeline reports its own failures, but cannot report a run that never
started (machine off, task disabled, broken venv path or config). This checks
from the outside and posts to the same Discord webhook once MAX_AGE passes
without a successful run -- every day until one succeeds.
"""
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

import keyring

from rabbit_hole.config import load_config
from rabbit_hole.logging_config import post_discord

# Absolute, so the check doesn't depend on the task's working directory.
ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "config.toml"
DB_PATH = ROOT / "data" / "state.db"
KEYRING_SERVICE = "rabbit_hole"
DEFAULT_WEBHOOK_KEY = "discord_webhook_url"
MAX_AGE = timedelta(days=8)


def overdue_message(db_path: Path, now: datetime) -> str | None:
    """The alert to send, or None if there's nothing to report. `now` is naive
    UTC, like the timestamps State writes.

    A run succeeded if it finished "ok" or "partial" AND filed an episode.
    """
    try:
        # Read-only: never create an empty database, never block a live run.
        conn = sqlite3.connect(f"{Path(db_path).resolve().as_uri()}?mode=ro", uri=True)
        try:
            last_ok = conn.execute(
                "SELECT MAX(finished_at) FROM runs "
                "WHERE status IN ('ok','partial') AND episodes_generated > 0"
            ).fetchone()[0]
            first = conn.execute("SELECT MIN(started_at) FROM runs").fetchone()[0]
        finally:
            conn.close()
    except sqlite3.Error as e:
        return f"Rabbit Hole: missed-run check cannot read {db_path}: {e}"
    since = last_ok or first
    if since is None:
        return None  # nothing has ever run: no date to count from
    age = now - datetime.fromisoformat(since)
    if age < MAX_AGE:
        return None
    what = (f"last success {since[:10]}" if last_ok
            else f"no successful run since the first one on {since[:10]}")
    return (f"Rabbit Hole: no successful run for {age.days} days ({what}). "
            "Check the RabbitHoleWeekly task and logs/rabbit_hole.log.")


def main() -> int:
    message = overdue_message(DB_PATH, datetime.utcnow())
    if message is None:
        return 0
    try:
        key = load_config(CONFIG_PATH).notifications.discord_webhook_keyring_key
    except Exception:  # noqa: BLE001 - a broken config is one reason runs go missing
        key = DEFAULT_WEBHOOK_KEY
    webhook = keyring.get_password(KEYRING_SERVICE, key)
    if not webhook:
        return 1  # surfaces as the task's Last Run Result
    post_discord(webhook, message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
