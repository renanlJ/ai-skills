#!/usr/bin/env bash
# Scan every skill in skills/ with SkillSpector (NVIDIA).
# Usage: scripts/scan-skills.sh [--llm] [--report-dir DIR]
#
# Exit code: non-zero only if a scan could not execute (scanner error, rc=2).
# The gate policy lives in scripts/check-scan-report.py — findings and
# coverage are enforced there, so rc=1 from the scanner is reported as FLAG.
#
# Install: uv tool install --python 3.13 'git+https://github.com/NVIDIA/SkillSpector.git'
# Pin the same ref as .github/workflows/skill-scan.yml for matching results.
set -uo pipefail

USE_LLM=0
REPORT_DIR=reports
SKILLS_DIR=skills
BASELINES_DIR=baselines

while [[ $# -gt 0 ]]; do
  case "$1" in
    --llm) USE_LLM=1; shift ;;
    --report-dir) REPORT_DIR="$2"; shift 2 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if ! command -v skillspector >/dev/null 2>&1; then
  echo "skillspector not found. Install with:" >&2
  echo "  uv tool install --python 3.13 'git+https://github.com/NVIDIA/SkillSpector.git'" >&2
  exit 2
fi

mkdir -p "$REPORT_DIR"
fail=0

for skill_dir in "$SKILLS_DIR"/*/; do
  name=$(basename "$skill_dir")
  args=(scan "$skill_dir" --fail-on-incomplete
        --format sarif --output "$REPORT_DIR/$name.sarif"
        --report "json=$REPORT_DIR/$name.json")
  [[ $USE_LLM -eq 0 ]] && args+=(--no-llm)
  [[ -f "$BASELINES_DIR/$name.yaml" ]] && args+=(--baseline "$BASELINES_DIR/$name.yaml")

  # Scanner output is kept visible: with SKILLSPECTOR_LOG_LEVEL=INFO the
  # per-analyzer progress shows up in CI logs; on failure the error is
  # diagnosable instead of being swallowed.
  echo "=== scanning $name"
  skillspector "${args[@]}" 2>&1 | sed 's/^/  /'
  rc=${PIPESTATUS[0]}
  case $rc in
    0) echo "PASS  $name" ;;
    1) echo "FLAG  $name (findings/coverage — verdict in check-scan-report.py)" ;;
    *) echo "ERROR $name (exit $rc)"; fail=1 ;;
  esac
done

exit $fail
