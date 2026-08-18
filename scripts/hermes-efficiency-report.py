#!/usr/bin/env python3
"""Weekly Hermes efficiency report (no secrets).

Writes markdown to stdout. Optional: --vault-append via Obsidian REST if env is set.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

HERMES_HOME = Path(os.environ.get("HERMES_HOME", str(Path.home() / ".hermes"))).expanduser()
PROFILES = {
    "hexa": HERMES_HOME / "state.db",
    "vini": HERMES_HOME / "profiles" / "vini" / "state.db",
    "kathie": HERMES_HOME / "profiles" / "kathie" / "state.db",
    "rex": HERMES_HOME / "profiles" / "rex" / "state.db",
    "safa": HERMES_HOME / "profiles" / "safa" / "state.db",
}

PREMIUM_HINTS = ("opus", "gpt-5.5", "gpt-5.6", "hermes-critical", "hermes-complex", "claude-opus")


def status_for(row: dict) -> str:
    long_sessions = row["sessions_over_1m"]
    tool_loops = row["sessions_over_50_tools"]
    tok_session = row["tokens_per_session"]
    if long_sessions or tool_loops >= 3:
        return "ORANGE"
    if tok_session > 400_000:
        return "YELLOW"
    return "GREEN"


def profile_metrics(db: Path, days: int) -> dict | None:
    if not db.exists():
        return None
    cutoff = time.time() - days * 86400
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    tot = conn.execute(
        """SELECT COUNT(*) sessions, SUM(message_count) msgs,
                  SUM(input_tokens) inn, SUM(output_tokens) outt,
                  SUM(cache_read_tokens) cache_r, SUM(tool_call_count) tools
           FROM sessions WHERE started_at >= ?""",
        (cutoff,),
    ).fetchone()
    sessions = tot["sessions"] or 0
    inn = tot["inn"] or 0
    outt = tot["outt"] or 0
    tools = tot["tools"] or 0
    cron = conn.execute(
        """SELECT SUM(input_tokens+output_tokens) tok FROM sessions
           WHERE started_at >= ? AND source='cron'""",
        (cutoff,),
    ).fetchone()[0] or 0
    interactive = conn.execute(
        """SELECT SUM(input_tokens+output_tokens) tok FROM sessions
           WHERE started_at >= ? AND source IN ('discord','telegram','cli','tui','desktop')""",
        (cutoff,),
    ).fetchone()[0] or 0
    top = conn.execute(
        """SELECT model, SUM(input_tokens+output_tokens) tok FROM sessions
           WHERE started_at >= ? GROUP BY model ORDER BY tok DESC LIMIT 1""",
        (cutoff,),
    ).fetchone()
    over_1m = conn.execute(
        """SELECT COUNT(*) FROM sessions WHERE started_at >= ?
           AND (input_tokens+output_tokens) > 1000000""",
        (cutoff,),
    ).fetchone()[0]
    over_50 = conn.execute(
        """SELECT COUNT(*) FROM sessions WHERE started_at >= ?
           AND tool_call_count > 50""",
        (cutoff,),
    ).fetchone()[0]
    longest = conn.execute(
        """SELECT id, source, model, started_at, input_tokens+output_tokens tok, tool_call_count
           FROM sessions WHERE started_at >= ? ORDER BY tok DESC LIMIT 1""",
        (cutoff,),
    ).fetchone()
    prem_tok = 0
    for r in conn.execute(
        "SELECT model, SUM(input_tokens+output_tokens) tok FROM sessions WHERE started_at >= ? GROUP BY model",
        (cutoff,),
    ):
        m = str(r["model"] or "").lower()
        if any(h in m for h in PREMIUM_HINTS):
            prem_tok += r["tok"] or 0
    conn.close()
    total = inn + outt
    return {
        "sessions": sessions,
        "messages": tot["msgs"] or 0,
        "input": inn,
        "output": outt,
        "cache_read": tot["cache_r"] or 0,
        "tokens": total,
        "tokens_per_session": (total / sessions) if sessions else 0,
        "tools_per_session": (tools / sessions) if sessions else 0,
        "cron_tokens": cron,
        "interactive_tokens": interactive,
        "top_model": (top["model"] if top else None),
        "premium_pct": (100.0 * prem_tok / total) if total else 0,
        "sessions_over_1m": over_1m,
        "sessions_over_50_tools": over_50,
        "longest": dict(longest) if longest else None,
    }


def render(days: int) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"## Hermes efficiency ({days}d) — {now}",
        "",
        "| Profile | Status | Sessions | Tokens | Tok/sess | Cache-read | Cron | Interactive | Top model | Premium% | >1M sess | >50 tools |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|",
    ]
    for name, db in PROFILES.items():
        m = profile_metrics(db, days)
        if not m:
            lines.append(f"| {name} | — | missing db |")
            continue
        st = status_for(m)
        lines.append(
            "| {name} | {st} | {sessions} | {tokens:,} | {tps:,.0f} | {cache:,} | {cron:,} | {inter:,} | {top} | {prem:.0f}% | {m1} | {t50} |".format(
                name=name,
                st=st,
                sessions=m["sessions"],
                tokens=m["tokens"],
                tps=m["tokens_per_session"],
                cache=m["cache_read"],
                cron=m["cron_tokens"],
                inter=m["interactive_tokens"],
                top=m["top_model"] or "—",
                prem=m["premium_pct"],
                m1=m["sessions_over_1m"],
                t50=m["sessions_over_50_tools"],
            )
        )
    lines += [
        "",
        "GREEN = healthy. YELLOW = tokens/session high. ORANGE = >1M token sessions or tool loops.",
        "RED is reserved for budget exceeded / provider failure (see OmniRoute dashboard).",
        "",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.json:
        out = {n: profile_metrics(p, args.days) for n, p in PROFILES.items()}
        print(json.dumps(out, indent=2, default=str))
        return 0
    print(render(args.days))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
