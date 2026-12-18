#!/usr/bin/env bash
# sysinfo.sh — report the machine's hostname, OS, cores, memory and free disk.
# Usage: sysinfo.sh [root]
set -euo pipefail

die() {
  printf '%s\n' "$1" >&2
  exit "$2"
}

if [ "$#" -gt 1 ]; then
  die "usage: sysinfo.sh [root]" 64
fi

root="${1:-/}"

[ -d "$root" ] || die "not a directory: $root" 66

cpuinfo="$root/proc/cpuinfo"
meminfo="$root/proc/meminfo"
osrelease="$root/etc/os-release"
dfout="$root/df.txt"

for f in "$cpuinfo" "$meminfo" "$osrelease" "$dfout"; do
  [ -r "$f" ] || die "missing input: $f" 66
done

host="$(uname -n)"

os="$(sed -n 's/^PRETTY_NAME="\(.*\)"$/\1/p' "$osrelease" | head -n 1)"
[ -n "$os" ] || os="unknown"

cores="$(grep -c '^processor' "$cpuinfo")"

mem_kb="$(awk '/^MemTotal:/ {print $2}' "$meminfo" | head -n 1)"
[ -n "$mem_kb" ] || die "no MemTotal in $meminfo" 66
mem_mb=$((mem_kb / 1024))

disk_kb="$(awk 'NR==2 {print $4}' "$dfout")"
case "$disk_kb" in
  ''|*[!0-9]*) die "unreadable df.txt: $dfout" 66 ;;
esac
disk_mb=$((disk_kb / 1024))

printf 'host\t%s\n' "$host"
printf 'os\t%s\n' "$os"
printf 'cores\t%s\n' "$cores"
printf 'mem_mb\t%s\n' "$mem_mb"
printf 'disk_free_mb\t%s\n' "$disk_mb"

printf 'checks: 5\n' >&2
