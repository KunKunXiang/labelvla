"""平台数据库:SQLite 单文件,幂等建表,供 bridge_ext 各模块共用。"""
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path('/data/.platform/platform.db')

_SCHEMA = """
CREATE TABLE IF NOT EXISTS dataset_status(
    dataset TEXT NOT NULL,
    episode INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'untagged',
    assignee TEXT,
    reviewer TEXT,
    reject_reason TEXT,
    updated_at TEXT,
    updated_by TEXT,
    PRIMARY KEY (dataset, episode)
);
CREATE TABLE IF NOT EXISTS dict_entries(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    name TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    UNIQUE (kind, name)
);
CREATE TABLE IF NOT EXISTS qc_reports(
    dataset TEXT NOT NULL,
    episode INTEGER NOT NULL,
    rule TEXT NOT NULL,
    severity TEXT,
    detail TEXT,
    frame INTEGER NOT NULL DEFAULT -1,
    created_at TEXT,
    PRIMARY KEY (dataset, episode, rule, frame)
);
CREATE TABLE IF NOT EXISTS problem_marks(
    dataset TEXT NOT NULL,
    episode INTEGER NOT NULL,
    segment_idx INTEGER NOT NULL,
    reason TEXT,
    marked_by TEXT,
    marked_at TEXT,
    fixed_at TEXT,
    PRIMARY KEY (dataset, episode, segment_idx)
);
"""


def now():
    return datetime.now().isoformat(timespec='seconds')


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def _legacy_init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_db() as conn:
        conn.executescript(_SCHEMA)


def init_db():
    from .migrations import ensure
    ensure()
