#!/bin/sh
# Run in each serving container's PID namespace. Never sum the individual RSS fields.
set -eu
printf 'uptime_seconds='; cut -d ' ' -f 1 /proc/uptime
for item in memory.current memory.peak cpu.max cpu.stat; do
    file=/sys/fs/cgroup/$item
    if [ -r "$file" ]; then printf '\n%s\n' "$item"; cat "$file"; fi
done
printf '\nprocess: pid start_ticks rss_KiB command\n'
for p in /proc/[0-9]*; do
    [ -r "$p/cmdline" ] || continue
    cmd=$(tr '\000' ' ' < "$p/cmdline" 2>/dev/null) || continue
    case "$cmd" in php-fpm*|frankenphp*|caddy*) ;; *) continue ;; esac
    stat=$(cat "$p/stat" 2>/dev/null) || continue
    stat=${stat##*) }
    set -- $stat
    rss=$(awk '/^VmRSS:/ {print $2}' "$p/status" 2>/dev/null) || continue
    printf '%s %s %s %s\n' "${p##*/}" "${20}" "$rss" "$cmd"
done
