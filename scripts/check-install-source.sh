#!/usr/bin/env bash
# Audit: every skill installed via `npx skills` must come from renanlJ/ai-skills.
#
# Usage: check-install-source.sh [repo-dir]
#
# Env overrides:
#   SKILLS_AUDIT_LOCK    lockfile path      (default: <repo>/skills-lock.json)
#   SKILLS_AUDIT_DIR     installed dir      (default: <repo>/.agents/skills)
#   SKILLS_AUDIT_STRICT=1  also FAIL on untracked dirs in the skills dir
#                        (default: warn — project-local skills are allowed)
#
# Global installs:
#   SKILLS_AUDIT_LOCK=~/.agents/.skill-lock.json \
#   SKILLS_AUDIT_DIR=~/.agents/skills \
#     check-install-source.sh
set -uo pipefail

repo="${1:-.}"
lock="${SKILLS_AUDIT_LOCK:-$repo/skills-lock.json}"
skills_dir="${SKILLS_AUDIT_DIR:-$repo/.agents/skills}"
allowed_source="renanlJ/ai-skills"
fail=0

if [[ -f "$lock" ]]; then
  bad=$(python3 - "$lock" "$allowed_source" <<'PY'
import json
import sys

with open(sys.argv[1]) as f:
    data = json.load(f)
for name, meta in data.get("skills", {}).items():
    if meta.get("source") != sys.argv[2]:
        print(f"{name}\t{meta.get('source')}")
PY
)
  if [[ -n "$bad" ]]; then
    echo "FAIL: skills installed from sources other than $allowed_source:"
    echo "$bad" | while IFS=$'\t' read -r n s; do echo "  - $n (source: $s)"; done
    fail=1
  fi
elif [[ -d "$skills_dir" ]] && find "$skills_dir" -mindepth 1 -maxdepth 1 | grep -q .; then
  echo "FAIL: $skills_dir has skills but $lock does not exist — nothing is tracked by npx skills"
  fail=1
fi

if [[ -d "$skills_dir" ]]; then
  orphans=$(python3 - "$lock" "$skills_dir" <<'PY'
import json
import os
import sys

tracked = set()
if os.path.isfile(sys.argv[1]):
    with open(sys.argv[1]) as f:
        tracked = set(json.load(f).get("skills", {}))
for d in sorted(os.listdir(sys.argv[2])):
    if os.path.isdir(os.path.join(sys.argv[2], d)) and d not in tracked:
        print(d)
PY
)
  if [[ -n "$orphans" ]]; then
    msg="not tracked by $(basename "$lock") (project-local or installed outside npx skills):"
    if [[ "${SKILLS_AUDIT_STRICT:-0}" == "1" ]]; then
      echo "FAIL: $msg"
      echo "$orphans" | sed 's/^/  - /'
      fail=1
    else
      echo "WARN: $msg"
      echo "$orphans" | sed 's/^/  - /'
    fi
  fi
fi

if [[ $fail -eq 0 ]]; then
  echo "OK: skill sources compliant with the ai-skills gate policy"
fi
exit $fail
