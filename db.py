"""SQLite persistence for cuponera tickets."""

import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "cuponeras.db"


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cupones (
            numero_cupon TEXT PRIMARY KEY,
            cuponera_reserva TEXT NOT NULL,
            numero INTEGER NOT NULL,
            origen TEXT NOT NULL,
            destino TEXT NOT NULL,
            clave TEXT NOT NULL,
            pasajero TEXT NOT NULL,
            precio_total INTEGER NOT NULL,
            usado INTEGER NOT NULL DEFAULT 0,
            fecha_uso TEXT,
            nota TEXT NOT NULL DEFAULT '',
            fecha_ingreso TEXT NOT NULL
        )
        """
    )
    # Migrate: add nota column if missing
    cols = {r[1] for r in conn.execute("PRAGMA table_info(cupones)").fetchall()}
    if "nota" not in cols:
        conn.execute("ALTER TABLE cupones ADD COLUMN nota TEXT NOT NULL DEFAULT ''")
        conn.commit()

    conn.commit()
    return conn


def upsert_cuponera(cuponera) -> int:
    """Insert or update coupons from a parsed cuponera. Returns count of new."""
    conn = _conn()
    new = 0
    for c in cuponera.cupones:
        existing = conn.execute(
            "SELECT numero_cupon, usado FROM cupones WHERE numero_cupon = ?",
            (c.numero_cupon,),
        ).fetchone()
        if existing:
            # Don't overwrite usage status
            continue
        conn.execute(
            """
            INSERT INTO cupones
                (numero_cupon, cuponera_reserva, numero, origen, destino,
                 clave, pasajero, precio_total, usado, fecha_ingreso)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                c.numero_cupon,
                cuponera.reserva,
                c.numero,
                c.origen,
                c.destino,
                c.clave,
                cuponera.pasajero,
                cuponera.precio,
                datetime.now().isoformat(),
            ),
        )
        new += 1
    conn.commit()
    conn.close()
    return new


def get_all_cupones() -> list[dict]:
    """Return all coupons ordered by date ingested then number."""
    conn = _conn()
    rows = conn.execute(
        "SELECT * FROM cupones ORDER BY fecha_ingreso DESC, numero"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def toggle_usado(numero_cupon: str, usado: bool, fecha_uso: str | None = None, nota: str = "") -> None:
    """Mark a coupon as used or pending, with optional date and note."""
    conn = _conn()
    conn.execute(
        "UPDATE cupones SET usado = ?, fecha_uso = ?, nota = ? WHERE numero_cupon = ?",
        (int(usado), fecha_uso if usado else None, nota if usado else "", numero_cupon),
    )
    conn.commit()
    conn.close()


def get_stats() -> dict:
    """Summary stats across all cuponeras."""
    conn = _conn()
    total = conn.execute("SELECT COUNT(*) FROM cupones").fetchone()[0]
    usados = conn.execute("SELECT COUNT(*) FROM cupones WHERE usado = 1").fetchone()[0]
    reservas = conn.execute(
        "SELECT COUNT(DISTINCT cuponera_reserva) FROM cupones"
    ).fetchone()[0]
    conn.close()
    return {"total": total, "usados": usados, "pendientes": total - usados, "cuponeras": reservas}


def delete_cuponera(reserva: str) -> int:
    """Delete all coupons for a given reserva. Returns count deleted."""
    conn = _conn()
    cur = conn.execute("DELETE FROM cupones WHERE cuponera_reserva = ?", (reserva,))
    count = cur.rowcount
    conn.commit()
    conn.close()
    return count
