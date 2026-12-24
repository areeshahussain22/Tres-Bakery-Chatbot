# tools/order_lookup_tool.py — Order lookup using local SQLite

import asyncio
import aiosqlite
import json
import os
import random
import string
import time

DB_PATH = os.getenv("ORDERS_DB_PATH", "./orders.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_id    TEXT PRIMARY KEY,
    customer    TEXT,
    items       TEXT,
    total       REAL,
    status      TEXT DEFAULT 'received',
    created_at  TEXT
);
"""

TOOL_DEF = {
    "name": "order_lookup",
    "description": (
        "Look up an existing order by Order ID or customer name. "
        "Use this when the customer asks about a previous order status or wants to track an order. "
        "Can also save a completed order to the database."
    ),
    "schema": {
        "query_type": "string — one of: by_order_id, by_name, save_order",
        "value":      "string — the Order ID or customer name to search",
        "items":      "string — comma separated items (for save_order only)",
        "total":      "number — order total in dollars (for save_order only)",
        "customer":   "string — customer name (for save_order only)"
    }
}

async def _init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(SCHEMA)
        await db.commit()
        # Seed some sample orders if empty
        async with db.execute("SELECT COUNT(*) FROM orders") as cursor:
            count = (await cursor.fetchone())[0]
        if count == 0:
            sample_orders = [
                ("ABC123", "Sarah", "Chocolate Cake, Latte", 31.50, "ready",     "2026-04-18"),
                ("XYZ789", "James", "12x Cupcakes, Coffee",  38.00, "preparing", "2026-04-19"),
                ("DEF456", "Maria", "Almond Croissant x2",    9.00, "delivered", "2026-04-17"),
            ]
            await db.executemany(
                "INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?)", sample_orders
            )
            await db.commit()

async def lookup_by_id(order_id: str) -> dict:
    await _init_db()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM orders WHERE order_id = ?", (order_id.upper(),)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                return {"found": False, "order_id": order_id}
            return {
                "found":      True,
                "order_id":   row["order_id"],
                "customer":   row["customer"],
                "items":      row["items"],
                "total":      row["total"],
                "status":     row["status"],
                "created_at": row["created_at"]
            }

async def lookup_by_name(name: str) -> dict:
    await _init_db()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM orders WHERE LOWER(customer) = ? ORDER BY created_at DESC LIMIT 3",
            (name.lower(),)
        ) as cursor:
            rows = await cursor.fetchall()
            if not rows:
                return {"found": False, "customer": name}
            return {
                "found":  True,
                "orders": [
                    {
                        "order_id": r["order_id"],
                        "items":    r["items"],
                        "total":    r["total"],
                        "status":   r["status"],
                        "date":     r["created_at"]
                    }
                    for r in rows
                ]
            }

async def save_order(order_id: str, customer: str, items: str, total: float) -> dict:
    await _init_db()
    today = time.strftime("%Y-%m-%d")
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO orders VALUES (?,?,?,?,?,?)",
            (order_id.upper(), customer, items, total, "received", today)
        )
        await db.commit()
    return {"success": True, "order_id": order_id, "status": "received"}

async def run(args: dict) -> str:
    try:
        query_type = args.get("query_type", "")

        if query_type == "by_order_id":
            result = await asyncio.wait_for(
                lookup_by_id(args["value"]), timeout=5
            )
        elif query_type == "by_name":
            result = await asyncio.wait_for(
                lookup_by_name(args["value"]), timeout=5
            )
        elif query_type == "save_order":
            result = await asyncio.wait_for(
                save_order(
                    args.get("value", ""),
                    args.get("customer", ""),
                    args.get("items", ""),
                    float(args.get("total", 0))
                ),
                timeout=5
            )
        else:
            return f"Unknown query_type: '{query_type}'. Use by_order_id, by_name, or save_order."

        return json.dumps(result)

    except asyncio.TimeoutError:
        return "Order lookup timed out."
    except KeyError as e:
        return f"Order lookup missing argument: {e}"
    except Exception as e:
        return f"Order lookup error: {str(e)}"