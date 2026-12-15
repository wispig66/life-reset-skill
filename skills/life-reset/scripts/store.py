"""Local-only journal. Publish new files without replacing existing paths."""

import hashlib
import os
import sqlite3
import stat
import tempfile
from contextlib import closing, contextmanager
from pathlib import Path

from core import dumps, integer, loads, need
from ledger import Ledger

_APP_ID = 0x4E595250
_SCHEMA = 1
_SQL = "CREATE TABLE events (seq INTEGER PRIMARY KEY, eid TEXT UNIQUE, payload TEXT, digest TEXT)"


def target(s):
    need(type(s) is str and 0 < len(s) <= 4096 and "\x00" not in s, "path")
    p = Path(s)
    need(p.is_absolute() and ".." not in p.parts and not p.is_symlink(), "path")
    parent = p.parent.resolve(strict=True)
    need(parent.is_dir(), "path")
    return parent / p.name


def regular(path):
    need(stat.S_ISREG(path.lstat().st_mode), "path")


def digest(data):
    return hashlib.sha256(data).hexdigest()


@contextmanager
def publish(path):
    need(not path.exists(), "exists")
    fd, name = tempfile.mkstemp(prefix=".reset-", dir=str(path.parent))
    os.close(fd)
    try:
        yield Path(name)
        # Same-volume link is atomic and never clobbers a concurrent creator.
        os.link(name, path)
    finally:
        os.unlink(name)


def write_new(path, blob):
    with publish(path) as tmp:
        with tmp.open("wb") as f:
            f.write(blob)
            f.flush()
            os.fsync(f.fileno())
        need(tmp.read_bytes() == blob, "verify")


def _hash(previous, seq, eid, raw):
    return digest(dumps([previous, seq, eid, raw]).encode("utf-8"))


def _append(db, seq, eid, event, previous):
    raw = dumps(event)
    chain = _hash(previous, seq, eid, raw)
    db.execute("INSERT INTO events VALUES (?,?,?,?)", (seq, eid, raw, chain))
    db.execute("UPDATE head SET digest=?", (chain,))


def create(path, event):
    with publish(path) as tmp, closing(sqlite3.connect(str(tmp))) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(f"PRAGMA application_id={_APP_ID}")
        db.execute(f"PRAGMA user_version={_SCHEMA}")
        db.execute(_SQL)
        db.execute("CREATE TABLE head (digest TEXT)")
        db.execute("INSERT INTO head VALUES ('')")
        _append(db, 1, "@create", event, "")


@contextmanager
def journal(path, write=False, revision=None):
    regular(path)
    details = path.stat()
    if os.name == "posix":
        need(
            details.st_uid == os.getuid() and not details.st_mode & 0o077, "private_db"
        )
    need(details.st_nlink == 1 and details.st_size <= 64 * 1024 * 1024, "db_limit")
    uri = path.as_uri() + ("?mode=rw" if write else "?mode=ro")
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db, db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        need(
            db.execute("PRAGMA application_id").fetchone()[0] == _APP_ID, "not_journal"
        )
        need(db.execute("PRAGMA user_version").fetchone()[0] == _SCHEMA, "schema")
        objects = db.execute(
            "SELECT type,name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"
        ).fetchall()
        need(sorted(objects) == [("table", "events"), ("table", "head")], "schema")
        state, previous, seen = Ledger(), "", {}
        if revision is not None:
            integer(revision, 1, 2147483647)
        for seq, eid, payload, stored in db.execute(
            "SELECT * FROM events ORDER BY seq"
        ):
            need(
                seq == state.rev + 1
                and eid not in seen
                and stored == _hash(previous, seq, eid, payload),
                "bad_stream",
            )
            event = loads(payload)
            state.apply(event)
            seen[eid] = (seq, event)
            previous = stored
            if seq == revision:
                break
        need(state.rev > 0, "bad_stream")
        if revision is not None:
            need(not write and revision == state.rev, "revision")
        else:
            need(
                db.execute("SELECT digest FROM head").fetchall() == [(previous,)],
                "bad_stream",
            )

        def append(eid, event):
            need(write and state.rev == len(seen) + 1, "revision")
            _append(db, state.rev, eid, event, previous)

        yield state, seen, append
