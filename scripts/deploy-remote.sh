#!/usr/bin/env bash
set -Eeuo pipefail
target="$1"
compatible="$2"
[[ "$target" =~ ^[0-9a-f]{40}$ ]]
[[ "$compatible" = true || "$compatible" = false ]]
cd /home/myjobpilot/MyJobPilot_V2
export GIT_TERMINAL_PROMPT=0 PIP_NO_INPUT=1
exec 9>/home/myjobpilot/.myjobpilot-v2-deploy.lock
flock -n 9 || { echo "Un déploiement est déjà en cours" >&2; exit 1; }
marker=/home/myjobpilot/.myjobpilot-v2-deployed
python="$PWD/venv/bin/python"
test -x "$python"
git diff --quiet
git diff --cached --quiet
previous=$(git rev-parse HEAD)
git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
test "$(git rev-parse origin/main)" = "$target" || { echo "main a avancé, relancer sur le dernier SHA"; exit 1; }
check_health() {
  local status rc attempt
  for attempt in 1 2 3 4; do
    if status=$(curl --silent --show-error --max-time 20 --output /dev/null --write-out '%{http_code}' https://myjobpilot.adserv.fr/); then
      echo "Contrôle HTTP : $status (tentative $attempt)"
      if [[ "$status" == 200 ]]; then return 0; fi
    else
      rc=$?
      echo "Contrôle HTTP : curl a échoué (code $rc, tentative $attempt)" >&2
    fi
    if (( attempt < 4 )); then sleep 3; fi
  done
  return 1
}
if [[ "$previous" = "$target" && -f "$marker" && "$(cat "$marker")" = "$target" ]]; then
  echo "Commit déjà installé, vérification du service et du site"
  /usr/bin/systemctl is-active --quiet myjobpilot_v2
  check_health
  exit 0
fi
stage=backup
recover() {
  code=$?
  trap - ERR
  echo "Échec à l'étape $stage. Version précédente : $previous" >&2
  if [ "$stage" = post_migration ] && [ "$compatible" = true ]; then
    echo "Retour au code précédent, schéma conservé." >&2
    if git checkout --detach "$previous" &&
       "$python" -m pip install -r requirements.txt &&
       "$python" manage.py collectstatic --noinput &&
       sudo -n /usr/bin/systemctl restart myjobpilot_v2; then
      echo "Retour du code effectué, vérifier la santé du site." >&2
    else
      echo "Retour incomplet : intervention opérateur requise." >&2
    fi
  else
    echo "Intervention opérateur requise, aucune restauration SQL automatique." >&2
  fi
  exit "$code"
}
trap recover ERR
sudo -n /usr/local/sbin/myjobpilot-v2-backup
stage=pre_migration
git checkout --detach "$target"
"$python" -m pip install -r requirements.txt
"$python" manage.py check
"$python" manage.py migrate --plan
stage=migration
"$python" manage.py migrate --noinput
stage=post_migration
"$python" manage.py collectstatic --noinput
sudo -n /usr/bin/systemctl restart myjobpilot_v2
/usr/bin/systemctl is-active --quiet myjobpilot_v2
check_health
trap - ERR
marker_tmp=$(mktemp /home/myjobpilot/.myjobpilot-v2-deployed.XXXXXX)
printf "%s\n" "$target" > "$marker_tmp"
mv -f -- "$marker_tmp" "$marker"
echo "Déploiement vérifié : $target"
