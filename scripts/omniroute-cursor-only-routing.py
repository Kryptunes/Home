#!/usr/bin/env python3
"""Cursor-only OmniRoute routing: remove Cursor from Hermes combos, add flgw-cursor.

- flgw-auto / flgw-critical: drop cursor/* steps (Hermes must not use Cursor quota)
- flgw-critical: lead with Antigravity (Claude OAuth extra-usage is blocked)
- flgw-cursor: cursor/auto primary with cheap fallbacks (Cursor IDE only)
- auto_candidate_overrides: exclude Cursor connection from all auto/* channels
- provider_param_filters: allowlist reasonable cursor models through Opus 4.8
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("/home/kxplorer/docker/omniroute/data/storage.sqlite")
HERMES_API_KEY_ID = "9db3e067-9bf2-4912-b1a6-61c4c1e1de83"

CONNECTIONS = {
    "antigravity": "22ecbc6a-0bc8-4675-806b-fe5bfb9cb16b",
    "codex": "2755937f-a5ff-4480-ad58-0f61bdb147d7",
    "cursor": "b940f688-f139-4ddf-b3a9-61ebdb14e01a",
    "openrouter": "1ff5038e-6130-428c-8ad4-e47588fadf26",
    "opencode-go": "b2d1a084-6a8f-4206-bc38-c0f8fd821243",
}

AUTO_CHAIN = [
    {
        "slug": "antigravity-gemini-3-5-flash-low",
        "model": "antigravity/gemini-3.5-flash-low",
        "providerId": "antigravity",
        "connectionId": CONNECTIONS["antigravity"],
    },
    {
        "slug": "antigravity-gpt-oss-120b-medium",
        "model": "antigravity/gpt-oss-120b-medium",
        "providerId": "antigravity",
        "connectionId": CONNECTIONS["antigravity"],
    },
    {
        "slug": "codex-gpt-5-5-low",
        "model": "codex/gpt-5.5-low",
        "providerId": "codex",
        "connectionId": CONNECTIONS["codex"],
    },
    {
        "slug": "opencode-go-deepseek-v4-flash",
        "model": "opencode-go/deepseek-v4-flash",
        "providerId": "opencode-go",
        "connectionId": CONNECTIONS["opencode-go"],
    },
    {
        "slug": "openrouter-free",
        "model": "openrouter/free",
        "providerId": "openrouter",
        "connectionId": CONNECTIONS["openrouter"],
    },
]

CRITICAL_CHAIN = [
    {
        "slug": "antigravity-claude-sonnet-4-6",
        "model": "antigravity/claude-sonnet-4-6",
        "providerId": "antigravity",
        "connectionId": CONNECTIONS["antigravity"],
    },
    {
        "slug": "codex-gpt-5-5-low",
        "model": "codex/gpt-5.5-low",
        "providerId": "codex",
        "connectionId": CONNECTIONS["codex"],
    },
    {
        "slug": "antigravity-gpt-oss-120b-medium",
        "model": "antigravity/gpt-oss-120b-medium",
        "providerId": "antigravity",
        "connectionId": CONNECTIONS["antigravity"],
    },
    {
        "slug": "opencode-go-deepseek-v4-flash",
        "model": "opencode-go/deepseek-v4-flash",
        "providerId": "opencode-go",
        "connectionId": CONNECTIONS["opencode-go"],
    },
    {
        "slug": "openrouter-free",
        "model": "openrouter/free",
        "providerId": "openrouter",
        "connectionId": CONNECTIONS["openrouter"],
    },
]

CURSOR_CHAIN = [
    {
        "slug": "cursor-auto",
        "model": "cursor/auto",
        "providerId": "cursor",
        "connectionId": CONNECTIONS["cursor"],
    },
    {
        "slug": "cursor-composer-2-5-fast",
        "model": "cursor/composer-2.5-fast",
        "providerId": "cursor",
        "connectionId": CONNECTIONS["cursor"],
    },
    {
        "slug": "cursor-gpt-5-4-mini-none",
        "model": "cursor/gpt-5.4-mini-none",
        "providerId": "cursor",
        "connectionId": CONNECTIONS["cursor"],
    },
    {
        "slug": "cursor-claude-opus-4-8-low",
        "model": "cursor/claude-opus-4-8-low",
        "providerId": "cursor",
        "connectionId": CONNECTIONS["cursor"],
    },
]

CURSOR_ALLOWED_MODELS = [
    "auto",
    "composer-2.5-fast",
    "composer-2.5",
    "gpt-5.4-mini-none",
    "gpt-5.4-low",
    "gpt-5.4-medium",
    "gpt-5.5-low",
    "claude-opus-4-8-low",
    "claude-opus-4-8-medium",
    "claude-opus-4-8-high",
]

AUTO_CHANNELS = [
    "best-chaos",
    "best-chat",
    "best-coding",
    "best-coding-fast",
    "best-fast",
    "best-free",
    "best-reasoning",
    "best-vision",
    "chaos",
    "chat",
    "cheap",
    "claude-opus",
    "claude-sonnet",
    "coding",
    "coding:cheap",
    "coding:fast",
    "coding:free",
    "coding:pro",
    "coding:reliable",
    "fast",
    "gemini",
    "gemma",
    "glm",
    "llama",
    "mimo",
    "minimax",
    "multimodal",
    "offline",
    "pro-chat",
    "pro-coding",
    "pro-fast",
    "pro-reasoning",
    "pro-vision",
    "reasoning",
    "reasoning:pro",
    "smart",
    "vision",
    "zai",
    "auto-coding",
]

AUTO_DESCRIPTION = (
    "Auto/economy = Antigravity Gemini 3.5 flash-low → GPT-OSS 120b → "
    "Codex GPT 5.5-low → OpenCode Go flash → OpenRouter free (no Cursor)"
)
CRITICAL_DESCRIPTION = (
    "Critical = Antigravity Claude 4.6 → Codex GPT 5.5-low → GPT-OSS → "
    "OpenCode Go flash → OpenRouter free (no Cursor; Claude OAuth blocked)"
)
CURSOR_DESCRIPTION = (
    "Cursor IDE only = cursor/auto → composer-2.5-fast → gpt-5.4-mini-none → "
    "claude-opus-4-8-low"
)

AUTO_MAPPING_PATTERNS = (
    "flgw-auto",
    "hermes-auto",
    "hermes/auto",
    "hermes-economy",
    "hermes/economy",
    "hermes-coding",
    "hermes/coding",
)

CRITICAL_MAPPING_PATTERNS = (
    "flgw-critical",
    "hermes-critical",
    "hermes/critical",
    "hermes-complex",
    "hermes/complex",
)

CURSOR_MAPPING_PATTERNS = (
    "flgw-cursor",
    "cursor/auto",
)


def backup_db(db_path: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    dest = db_path.with_name(f"storage.sqlite.bak-cursor-only-{stamp}")
    shutil.copy2(db_path, dest)
    return dest


def build_models(combo_name: str, chain: list[dict]) -> list[dict]:
    models: list[dict] = []
    for index, step in enumerate(chain, start=1):
        models.append(
            {
                "id": f"{combo_name}-model-{index}-{step['slug']}",
                "kind": "model",
                "model": step["model"],
                "providerId": step["providerId"],
                "connectionId": step["connectionId"],
                "weight": 1,
            }
        )
    return models


def update_combo(cur: sqlite3.Cursor, combo_name: str, chain: list[dict]) -> str:
    row = cur.execute("SELECT id, data FROM combos WHERE name = ?", (combo_name,)).fetchone()
    if row is None:
        raise RuntimeError(f"combo not found: {combo_name}")
    data = json.loads(row["data"])
    data["models"] = build_models(combo_name, chain)
    data["strategy"] = "priority"
    data["version"] = int(data.get("version") or 0) + 1
    data["updatedAt"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    cur.execute(
        "UPDATE combos SET data = ?, updated_at = datetime('now') WHERE id = ?",
        (json.dumps(data), row["id"]),
    )
    return row["id"]


def ensure_cursor_combo(cur: sqlite3.Cursor) -> str:
    row = cur.execute("SELECT id, data FROM combos WHERE name = 'flgw-cursor'").fetchone()
    combo_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    payload = {
        "name": "flgw-cursor",
        "models": build_models("flgw-cursor", CURSOR_CHAIN),
        "strategy": "priority",
        "id": combo_id,
        "config": {},
        "isHidden": False,
        "sortOrder": 3,
        "createdAt": now,
        "updatedAt": now,
        "version": 1,
    }
    if row is None:
        cur.execute(
            "INSERT INTO combos (id, name, data, sort_order, created_at, updated_at) "
            "VALUES (?, 'flgw-cursor', ?, 3, datetime('now'), datetime('now'))",
            (combo_id, json.dumps(payload)),
        )
        return combo_id
    combo_id = row["id"]
    payload["id"] = combo_id
    payload["version"] = int(json.loads(row["data"]).get("version") or 0) + 1
    cur.execute(
        "UPDATE combos SET data = ?, updated_at = datetime('now') WHERE id = ?",
        (json.dumps(payload), combo_id),
    )
    return combo_id


def upsert_mapping(
    cur: sqlite3.Cursor,
    pattern: str,
    combo_id: str,
    description: str,
    priority: int = 20,
) -> None:
    row = cur.execute(
        "SELECT id FROM model_combo_mappings WHERE pattern = ?",
        (pattern,),
    ).fetchone()
    if row is None:
        cur.execute(
            "INSERT INTO model_combo_mappings "
            "(id, pattern, combo_id, priority, enabled, description, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, 1, ?, datetime('now'), datetime('now'))",
            (str(uuid.uuid4()), pattern, combo_id, priority, description),
        )
        return
    cur.execute(
        "UPDATE model_combo_mappings SET combo_id = ?, description = ?, "
        "priority = ?, enabled = 1, updated_at = datetime('now') WHERE pattern = ?",
        (combo_id, description, priority, pattern),
    )


def exclude_cursor_from_auto_channels(cur: sqlite3.Cursor) -> int:
    added = 0
    for channel in AUTO_CHANNELS:
        exists = cur.execute(
            "SELECT id FROM auto_candidate_overrides "
            "WHERE api_key_id = ? AND auto_channel = ? AND connection_id = ?",
            (HERMES_API_KEY_ID, channel, CONNECTIONS["cursor"]),
        ).fetchone()
        if exists:
            continue
        cur.execute(
            "INSERT INTO auto_candidate_overrides "
            "(id, api_key_id, auto_channel, connection_id, excluded, created_at) "
            "VALUES (?, ?, ?, ?, 1, datetime('now'))",
            (str(uuid.uuid4()), HERMES_API_KEY_ID, channel, CONNECTIONS["cursor"]),
        )
        added += 1
    return added


def set_cursor_model_allowlist(cur: sqlite3.Cursor) -> None:
    payload = json.dumps(
        {
            "block": [],
            "allow": CURSOR_ALLOWED_MODELS,
            "autoLearn": False,
        }
    )
    row = cur.execute(
        "SELECT 1 FROM key_value WHERE namespace = 'provider_param_filters' AND key = 'cursor'"
    ).fetchone()
    if row:
        cur.execute(
            "UPDATE key_value SET value = ? WHERE namespace = 'provider_param_filters' AND key = 'cursor'",
            (payload,),
        )
        return
    cur.execute(
        "INSERT INTO key_value (namespace, key, value) VALUES ('provider_param_filters', 'cursor', ?)",
        (payload,),
    )


def main() -> int:
    if not DB_PATH.is_file():
        print(f"ERROR: OmniRoute DB not found: {DB_PATH}", file=sys.stderr)
        return 1

    backup = backup_db(DB_PATH)
    print(f"Backup: {backup}")

    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    update_combo(cur, "flgw-auto", AUTO_CHAIN)
    update_combo(cur, "flgw-critical", CRITICAL_CHAIN)
    cursor_combo_id = ensure_cursor_combo(cur)

    auto_combo_id = cur.execute("SELECT id FROM combos WHERE name='flgw-auto'").fetchone()["id"]
    critical_combo_id = cur.execute("SELECT id FROM combos WHERE name='flgw-critical'").fetchone()["id"]

    for pattern in AUTO_MAPPING_PATTERNS:
        upsert_mapping(cur, pattern, auto_combo_id, AUTO_DESCRIPTION)
    for pattern in CRITICAL_MAPPING_PATTERNS:
        upsert_mapping(cur, pattern, critical_combo_id, CRITICAL_DESCRIPTION)
    for pattern in CURSOR_MAPPING_PATTERNS:
        upsert_mapping(cur, pattern, cursor_combo_id, CURSOR_DESCRIPTION, priority=15)

    added = exclude_cursor_from_auto_channels(cur)
    set_cursor_model_allowlist(cur)

    con.commit()
    con.close()

    print("\nUpdated flgw-auto:")
    for step in AUTO_CHAIN:
        print(f"  → {step['model']}")
    print("\nUpdated flgw-critical:")
    for step in CRITICAL_CHAIN:
        print(f"  → {step['model']}")
    print("\nCreated/updated flgw-cursor:")
    for step in CURSOR_CHAIN:
        print(f"  → {step['model']}")
    print(f"\nExcluded Cursor from {added} auto channels for hermes-gateway")
    print(f"Cursor allowlist ({len(CURSOR_ALLOWED_MODELS)} models): {', '.join(CURSOR_ALLOWED_MODELS)}")
    print("\nDone. Restart omniroute to reload.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
