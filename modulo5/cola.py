"""Cola mínima en SQLite para los ejercicios (en producción: Pub/Sub, Cloud Tasks u otra cola administrada)."""
import json
import sqlite3

DB = "cola.sqlite"


def _con():
    c = sqlite3.connect(DB)
    c.execute("create table if not exists cola (id integer primary key, cuerpo text, estado text default 'nuevo', intentos int default 0)")
    return c


def publicar(mensaje: dict) -> None:
    with _con() as c:
        c.execute("insert into cola (cuerpo) values (?)", (json.dumps(mensaje),))


def tomar() -> tuple[int, dict] | None:
    with _con() as c:
        fila = c.execute("select id, cuerpo from cola where estado='nuevo' order by id limit 1").fetchone()
        if not fila:
            return None
        c.execute("update cola set estado='en_proceso', intentos=intentos+1 where id=?", (fila[0],))
        return fila[0], json.loads(fila[1])


def terminar(id_: int, ok: bool) -> None:
    with _con() as c:
        c.execute("update cola set estado=? where id=?", ("hecho" if ok else "fallido", id_))
