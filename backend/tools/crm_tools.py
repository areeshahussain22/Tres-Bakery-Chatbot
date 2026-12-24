# tools/crm_tool.py — CRM Tool
# Stores and retrieves customer info across sessions using SQLite

import asyncio
import aiosqlite
import json
import time
import os

DB_PATH = os.getenv("CRM_DB_PATH", "./crm.db")

# ── Schema ────────────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    user_id     TEXT PRIMARY KEY,
    name        TEXT,
    phone       TEXT,
    email       TEXT,
    preferences TEXT,
    allergy_notes TEXT,
    last_visit  TEXT,
    visit_count INTEGER DEFAULT 0,
    interactions TEXT DEFAULT '[]'
);
"""

async def _init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(SCHEMA)
        await db.commit()

# ── Tool definition (for orchestrator) ───────────────────

TOOL_DEF = {
    "name": "crm",
    "description": (
        "Manage customer information across sessions. "
        "Use get_user to retrieve a returning customer's profile. "
        "Use update_user to save new info (name, phone, email, preferences, allergy_notes). "
        "Use log_interaction to record a summary of the current visit."
    ),
    "schema": {
        "operation": "string — one of: get_user, update_user, log_interaction",
        "user_id":   "string — unique identifier (use customer name lowercased if no ID)",
        "field":     "string — field to update (for update_user only)",
        "value":     "string — value to set (for update_user only)",
        "summary":   "string — short summary of visit (for log_interaction only)"
    }
}

# ── Operations ────────────────────────────────────────────

async def get_user(user_id: str) -> dict:
    await _init_db()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM customers WHERE user_id = ?", (user_id.lower(),)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                return {"found": False, "user_id": user_id}
            return {
                "found":         True,
                "user_id":       row["user_id"],
                "name":          row["name"],
                "phone":         row["phone"],
                "email":         row["email"],
                "preferences":   row["preferences"],
                "allergy_notes": row["allergy_notes"],
                "last_visit":    row["last_visit"],
                "visit_count":   row["visit_count"],
            }

async def update_user(user_id: str, field: str, value: str) -> dict:
    await _init_db()
    allowed_fields = {"name", "phone", "email", "preferences", "allergy_notes"}
    if field not in allowed_fields:
        return {"error": f"Field '{field}' is not allowed. Use: {allowed_fields}"}

    uid = user_id.lower()
    async with aiosqlite.connect(DB_PATH) as db:
        # Upsert customer row
        await db.execute(
            "INSERT OR IGNORE INTO customers (user_id) VALUES (?)", (uid,)
        )
        await db.execute(
            f"UPDATE customers SET {field} = ? WHERE user_id = ?", (value, uid)
        )
        await db.commit()
    return {"success": True, "user_id": uid, "updated": {field: value}}

async def log_interaction(user_id: str, summary: str) -> dict:
    await _init_db()
    uid = user_id.lower()
    today = time.strftime("%Y-%m-%d")

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO customers (user_id, interactions) VALUES (?, '[]')", (uid,)
        )
        # Load existing interactions
        async with db.execute(
            "SELECT interactions, visit_count FROM customers WHERE user_id = ?", (uid,)
        ) as cursor:
            row = await cursor.fetchone()
            interactions = json.loads(row[0] or "[]")
            visit_count  = (row[1] or 0) + 1

        interactions.append({"date": today, "summary": summary})
        # Keep last 10 interactions only
        interactions = interactions[-10:]

        await db.execute(
            """UPDATE customers
               SET interactions = ?, last_visit = ?, visit_count = ?
               WHERE user_id = ?""",
            (json.dumps(interactions), today, visit_count, uid)
        )
        await db.commit()

    return {"success": True, "user_id": uid, "visit_count": visit_count}

# ── Main entry point called by orchestrator ───────────────

async def run(args: dict) -> str:
    try:
        op = args.get("operation", "")

        if op == "get_user":
            result = await asyncio.wait_for(
                get_user(args["user_id"]), timeout=5
            )
        elif op == "update_user":
            result = await asyncio.wait_for(
                update_user(args["user_id"], args["field"], args["value"]), timeout=5
            )
        elif op == "log_interaction":
            result = await asyncio.wait_for(
                log_interaction(args["user_id"], args["summary"]), timeout=5
            )
        else:
            return f"Unknown CRM operation: '{op}'. Use get_user, update_user, or log_interaction."

        return json.dumps(result)

    except asyncio.TimeoutError:
        return "CRM tool timed out. Please try again."
    except KeyError as e:
        return f"CRM tool missing required argument: {e}"
    except Exception as e:
        return f"CRM tool error: {str(e)}"