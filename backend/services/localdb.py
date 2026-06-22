from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "luna_nails.sqlite"


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_nombre TEXT NOT NULL,
            cliente_contacto TEXT NOT NULL,
            whatsapp TEXT NOT NULL,
            direccion TEXT NOT NULL,
            metodo_entrega TEXT NOT NULL,
            metodo_pago TEXT NOT NULL,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            estado TEXT NOT NULL DEFAULT 'pendiente',
            created TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def health() -> dict[str, Any]:
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
        return {"online": True, "path": str(DB_PATH)}
    except Exception as exc:
        return {"online": False, "path": str(DB_PATH), "error": str(exc)}


def create_order(payload: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now().isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO pedidos
            (cliente_nombre, cliente_contacto, whatsapp, direccion, metodo_entrega, metodo_pago, items, total, estado, created)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["cliente_nombre"],
                payload["cliente_contacto"],
                payload["whatsapp"],
                payload["direccion"],
                payload["metodo_entrega"],
                payload["metodo_pago"],
                json.dumps(payload["items"], ensure_ascii=False),
                float(payload["total"]),
                payload.get("estado", "pendiente"),
                now,
            ),
        )
        conn.commit()
        saved = {**payload, "id": cur.lastrowid, "created": now}
    return saved


def list_orders(limit: int = 50) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM pedidos ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    orders = []
    for row in rows:
        item = dict(row)
        item["items"] = json.loads(item.get("items") or "[]")
        orders.append(item)
    return orders
