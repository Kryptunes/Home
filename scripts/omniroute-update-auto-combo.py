#!/usr/bin/env python3
"""Set flgw-auto (hermes-auto / hermes-economy) to low-cost subscription fallbacks.

OpenCode Go weekly cap is often exhausted, so the chain leads with Antigravity
Gemini, then GPT-OSS, Codex cheap, then OpenRouter free. Cursor is excluded
(Hermes must not consume Cursor quota; use flgw-cursor for Cursor IDE).
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("/home/kxplorer/docker/omniroute/data/storage.sqlite")
COMBO_NAME = "flgw-auto"

CONNECTIONS = {
    "antigravity": "22ecbc6a-0bc8-4675-806b-fe5bfb9cb16b",
    "codex": "2755937f-a5ff-4480-ad58-0f61bdb147d7",
    "openrouter": "1ff5038e-6130-428c-8ad4-e47588fadf26",
    "opencode-go": "b2d1a084-6a8f-4206-bc38-c0f8fd821243",
}

# Codex has no gpt-5.4-mini slug; use Cursor gpt-5.4-mini-none (works) + Codex gpt-5.5-low.
CHAIN = [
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

DESCRIPTION = (
    "Auto/economy = Antigravity Gemini 3.5 flash-low → GPT-OSS 120b → "
    "Codex GPT 5.5-low → OpenCode Go flash → OpenRouter free (no Cursor)"
)

MAPPING_PATTERNS = (
    "flgw-auto",
    "hermes-auto",
    "hermes/auto",
    "hermes-economy",
    "hermes/economy",
    "hermes-coding",
    "hermes/coding",
)


def backup_db(db_path: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    dest = db_path.with_name(f"storage.sqlite.bak-auto-chain-{stamp}")
    shutil.copy2(db_path, dest)
    return dest


def build_models() -> list[dict]:
    models: list[dict] = []
    for index, step in enumerate(CHAIN, start=1):
        models.append(
            {
                "id": f"{COMBO_NAME}-model-{index}-{step['slug']}",
                "kind": "model",
                "model": step["model"],
                "providerId": step["providerId"],
                "connectionId": step["connectionId"],
                "weight": 1,
            }
        )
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

    placeholders = ",".join("?" * len(MAPPING_PATTERNS))
    cur.execute(
        f"UPDATE model_combo_mappings SET description = ?, updated_at = datetime('now') "
        f"WHERE pattern IN ({placeholders})",
        (DESCRIPTION, *MAPPING_PATTERNS),
    )

    con.commit()
    con.close()

    print(f"\nUpdated {COMBO_NAME}:")
    for step in CHAIN:
        print(f"  → {step['model']}")
    print("\nDone. Restart omniroute to reload combo cache.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
