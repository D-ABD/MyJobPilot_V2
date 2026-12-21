#!/usr/bin/env bash
# Contrôle de lecture seule pour Ubuntu. Sortie 1 si un seuil ou service échoue.
set -u
export LC_ALL=C
failed=0
check() {
  if "$@"; then return 0; fi
  failed=1
  return 0
}
check_service() {
  if systemctl is-active --quiet "$1"; then
    printf '%s active\n' "$1"
  else
    printf '%s inactive ou inaccessible\n' "$1" >&2
    return 1
  fi
}
check_resources() {
  local disk memory
  disk=$(df -P / | awk 'NR==2 {gsub(/%/, "", $5); print $5}') || return 1
  memory=$(awk '/^MemTotal:/ {t=$2} /^MemAvailable:/ {a=$2} END {if(t>0 && a>=0) printf "%d", 100*(t-a)/t; else exit 1}' /proc/meminfo) || return 1
  [[ "$disk" =~ ^[0-9]+$ && "$memory" =~ ^[0-9]+$ ]] || return 1
  printf 'Disque / : %s%% ; mémoire utilisée : %s%%\n' "$disk" "$memory"
  (( disk < 85 && memory < 90 ))
}
check_http() {
  local code
  code=$(curl --silent --show-error --max-time 20 --output /dev/null --write-out '%{http_code}' https://myjobpilot.adserv.fr/) || return 1
  printf 'HTTP %s\n' "$code"
  [[ "$code" == 200 ]]
}
check check_service myjobpilot_v2
check check_resources
check check_http
if (( failed )); then
  echo 'Contrôle en échec' >&2
  exit 1
fi
echo 'Contrôles réussis'
