#!/usr/bin/env python3
"""Set flgw-critical (hermes-critical) to subscription fallback chain.

Order: Antigravity Claude 4.6 → Codex GPT 5.5-low → GPT-OSS → OpenCode Go flash → OpenRouter free.
Cursor excluded (IDE-only via flgw-cursor). Claude OAuth extra-usage blocked.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("/home/kxplorer/docker/omniroute/data/storage.sqlite")
COMBO_NAME = "flgw-critical"

CONNECTIONS = {
    "antigravity": "22ecbc6a-0bc8-4675-806b-fe5bfb9cb16b",
    "codex": "2755937f-a5ff-4480-ad58-0f61bdb147d7",
    "openrouter": "1ff5038e-6130-428c-8ad4-e47588fadf26",
    "opencode-go": "b2d1a084-6a8f-4206-bc38-c0f8fd821243",
}

CHAIN = [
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

DESCRIPTION = (
    "Critical = Antigravity Claude 4.6 → Codex GPT 5.5-low → GPT-OSS → "
    "OpenCode Go flash → OpenRouter free (no Cursor)"
)


def backup_db(db_path: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    dest = db_path.with_name(f"storage.sqlite.bak-critical-chain-{stamp}")
    shutil.copy2(db_path, dest)
    return dest


def build_models() -> list[dict]:
    models: list[dict] = []
    for index, step in enumerate(CHAIN, start=1):
        entry: dict = {
            "id": f"{COMBO_NAME}-model-{index}-{step['slug']}",
            "kind": "model",
            "model": step["model"],
            "providerId": step["providerId"],
            "connectionId": step["connectionId"],
            "weight": 1,
        }
        models.append(entry)
    return models


def main() -> int:
    if not DB_PATH.is_file():
        print(f"ERROR: OmniRoute DB not found: {DB_PATH}", file=sys.stderr)
        return 1

    backup = backup_db(DB_PATH)
    print(f"Backup: {backup}")

    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    row = cur.execute("SELECT id, data FROM combos WHERE name = ?", (COMBO_NAME,)).fetchone()
    if row is None:
        print(f"ERROR: combo not found: {COMBO_NAME}", file=sys.stderr)
        return 1

    data = json.loads(row["data"])
    data["models"] = build_models()
    data["strategy"] = "priority"
    data["version"] = int(data.get("version") or 0) + 1
    data["updatedAt"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

    cur.execute(
        "UPDATE combos SET data = ?, updated_at = datetime('now') WHERE id = ?",
        (json.dumps(data), row["id"]),
    )

    cur.execute(
        "UPDATE model_combo_mappings SET description = ? "
        "WHERE pattern IN ('hermes-critical', 'hermes/critical', 'hermes/complex', 'flgw-critical')",
        (DESCRIPTION,),
    )

    con.commit()

    print(f"\nUpdated {COMBO_NAME}:")
    for step in CHAIN:
        print(f"  → {step['model']}")

    con.close()
    print("\nDone. Restart omniroute to reload combo cache.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
