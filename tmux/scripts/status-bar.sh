#!/usr/bin/env bash
# Lightweight status line: CPU | RAM | disk (/) | load | time
# Used by ~/kxbrain/tmux/tmux.conf

cpu_pct() {
  local a b idle1 idle2 total1 total2
  read -r _ a b c d e f g h i j k l m <<<"$(awk '/^cpu / {print}' /proc/stat)"
  idle1=$((d + e))
  total1=$((a + b + c + d + e + f + g + h + i + j))
  sleep 0.15
  read -r _ a b c d e f g h i j k l m <<<"$(awk '/^cpu / {print}' /proc/stat)"
  idle2=$((d + e))
  total2=$((a + b + c + d + e + f + g + h + i + j))
  if (( total2 - total1 > 0 )); then
    echo $((100 * (total2 - total1 - (idle2 - idle1)) / (total2 - total1)))
  else
    echo 0
  fi
}

mem_line() {
  awk '
    /MemTotal:/ { t=$2 }
    /MemAvailable:/ { a=$2 }
    END {
      if (t == 0) { print "—"; exit }
      u = t - a
      pct = int(u * 100 / t)
      if (t > 1048576) printf "%d%% %.1f/%.1fG", pct, u/1048576, t/1048576
      else printf "%d%% %.0f/%.0fM", pct, u/1024, t/1024
    }' /proc/meminfo
}

disk_line() {
  df -P / 2>/dev/null | awk 'NR==2 {
    pct=$5; gsub(/%/,"",pct)
    if ($2 > 1048576) printf "%s%% %.1f/%.1fG", pct, $3/1048576, $2/1048576
    else printf "%s%% %.0f/%.0fM", pct, $3/1024, $2/1024
  }'
}

load_line() {
  cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || echo "—"
}

printf 'CPU %s%% | RAM %s | DISK %s | load %s | %s' \
  "$(cpu_pct)" \
  "$(mem_line)" \
  "$(disk_line)" \
  "$(load_line)" \
  "$(date +%H:%M)"
