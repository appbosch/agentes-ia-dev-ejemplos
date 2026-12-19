"""Minimal SQLite queue for the exercises (in production: Pub/Sub, Cloud Tasks or another managed queue)."""
import json
import sqlite3

DB = "queue.sqlite"


def _con():
    c = sqlite3.connect(DB)
    c.execute("create table if not exists queue (id integer primary key, body text, status text default 'new', attempts int default 0)")
    return c


def publish(message: dict) -> None:
    with _con() as c:
        c.execute("insert into queue (body) values (?)", (json.dumps(message),))


def take() -> tuple[int, dict] | None:
    with _con() as c:
        row = c.execute("select id, body from queue where status='new' order by id limit 1").fetchone()
        if not row:
            return None
        c.execute("update queue set status='in_progress', attempts=attempts+1 where id=?", (row[0],))
        return row[0], json.loads(row[1])


def finish(id_: int, ok: bool) -> None:
    with _con() as c:
        c.execute("update queue set status=? where id=?", ("done" if ok else "failed", id_))
