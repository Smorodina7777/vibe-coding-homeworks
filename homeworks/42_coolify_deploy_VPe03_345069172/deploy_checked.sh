#!/usr/bin/env bash
set -euo pipefail
umask 077

# Run in a dedicated directory. Only this demo container is managed here.
repo='Smorodina7777/vibe-coding-homeworks'
path='homeworks/42_coolify_deploy_VPe03_345069172'
service='vpe03-calculator-demo'
port=15003
api="https://api.github.com/repos/$repo/actions/workflows/vpe03-ci.yml/runs?branch=main&event=push&status=success&per_page=1"
exec 9>deploy.lock
flock -n 9 || exit 0
sha=$(curl --fail --silent --show-error --max-time 15 "$api" | python3 -c 'import json,re,sys; runs=json.load(sys.stdin)["workflow_runs"]; sha=runs[0]["head_sha"] if runs and runs[0]["conclusion"]=="success" and runs[0]["head_branch"]=="main" else ""; sys.exit("No verified GitHub Actions commit") if not re.fullmatch(r"[a-f0-9]{40}",sha) else print(sha)')
image="vpe03-calculator:$sha"
active=$(docker inspect --format '{{.Config.Image}}' "$service" 2>/dev/null || true)
if [ "$active" = "$image" ] && curl --noproxy '*' --fail --silent --max-time 3 "http://127.0.0.1:$port/health" >/dev/null; then exit 0; fi

if [ ! -d source.git ]; then git init --bare source.git >/dev/null; fi
git --git-dir=source.git fetch --no-tags "https://github.com/$repo.git" refs/heads/main
git --git-dir=source.git merge-base --is-ancestor "$sha" FETCH_HEAD
source_dir=$(mktemp -d)
cleanup() { rm -f -- "$source_dir/Dockerfile" "$source_dir/app.py" "$source_dir/requirements.txt"; rmdir -- "$source_dir"; }
trap cleanup EXIT
for file in Dockerfile app.py requirements.txt; do
  git --git-dir=source.git show "$sha:$path/$file" > "$source_dir/$file"
done
docker build --tag "$image" "$source_dir"

run() {
  docker run -d --name "$service" --restart unless-stopped --read-only --tmpfs /tmp \
    --cap-drop ALL --security-opt no-new-privileges --memory 128m --cpus 0.5 --pids-limit 32 \
    -p "127.0.0.1:$port:5000" -e "APP_REVISION=${1##*:}" "$1" >/dev/null
}
if [ -n "$active" ]; then
  [[ "$active" =~ ^vpe03-calculator:[0-9a-f]{40}$ ]] || { echo 'Unrelated container name collision'; exit 1; }
  docker stop "$service" >/dev/null
  docker rm "$service" >/dev/null
elif ss -H -ltn "sport = :$port" | grep -q .; then
  echo 'The demo port is already in use'; exit 1
fi

if run "$image" && curl --noproxy '*' --fail --silent --show-error --max-time 18 --retry 6 --retry-all-errors --retry-delay 1 \
  "http://127.0.0.1:$port/health" | python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("revision")==sys.argv[1] and d.get("status")=="ok" else 1)' "$sha"; then
  printf 'Deployed %s\n' "$sha"
else
  docker logs --tail 12 "$service" >&2 || true
  docker rm -f "$service" >/dev/null 2>&1 || true
  if [ -n "$active" ]; then run "$active"; fi
  echo 'Health check failed; previous revision restored when available' >&2
  exit 1
fi
