#!/usr/bin/env python3
"""Apply the ai-skills gate policy to SkillSpector JSON reports.

Usage: check-scan-report.py [REPORT_DIR] [--llm] [--policy FILE]

Policy (single place to tune):
  - the scan must have executed and analysis must be complete (fail-closed)
  - recommendation DO_NOT_INSTALL fails; CAUTION warns; SAFE passes
  - with --llm: metadata.llm_requested must be true

Per-skill exceptions live in baselines/policy.json:

  {
    "<skill-name>": {
      "min_coverage": 90,
      "note": "why partial coverage is accepted (required)"
    }
  }

min_coverage accepts is_complete=false when coverage_percent >= the floor.
"""
import glob
import json
import os
import sys

DEFAULT_POLICY = os.path.join("baselines", "policy.json")


def annotate(level, msg):
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::{level}::{msg}")
    else:
        print(f"{level.upper()}: {msg}")


def load_policy(path):
    if not os.path.isfile(path):
        return {}
    with open(path) as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: expected a JSON object keyed by skill name")
    return data


def main():
    args = sys.argv[1:]
    expect_llm = "--llm" in args
    positional = [a for a in args if not a.startswith("--")]
    report_dir = positional[0] if positional else "reports"
    policy_path = (
        args[args.index("--policy") + 1] if "--policy" in args else DEFAULT_POLICY
    )
    policy = load_policy(policy_path)

    reports = sorted(glob.glob(os.path.join(report_dir, "*.json")))
    if not reports:
        print(f"no JSON reports found in {report_dir}/", file=sys.stderr)
        return 2

    failed = []
    rows = []
    for path in reports:
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            with open(path) as f:
                r = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            annotate("error", f"{name}: unreadable report ({e})")
            failed.append(name)
            continue

        ra = r.get("risk_assessment", {})
        score = ra.get("score")
        severity = ra.get("severity")
        recommendation = ra.get("recommendation")
        n_issues = len(r.get("issues", []))
        rows.append((name, score, severity, recommendation, n_issues))

        ok = True
        if r.get("execution_successful") is not True:
            annotate("error", f"{name}: scan did not execute successfully")
            ok = False
        elif r.get("analysis_completeness", {}).get("is_complete") is not True:
            completeness = r.get("analysis_completeness", {})
            coverage = completeness.get("coverage_percent")
            exception = policy.get(name, {})
            floor = exception.get("min_coverage")
            if floor is not None and coverage is not None and coverage >= floor:
                annotate(
                    "warning",
                    f"{name}: partial coverage {coverage}% accepted "
                    f"(policy floor {floor}%): {exception.get('note', 'no reason recorded')}",
                )
            else:
                annotate(
                    "error",
                    f"{name}: incomplete analysis "
                    f"(coverage {completeness.get('status')}, {coverage}%)",
                )
                ok = False
        if expect_llm and r.get("metadata", {}).get("llm_requested") is not True:
            annotate("error", f"{name}: LLM stage did not run")
            ok = False

        if ok and recommendation == "DO_NOT_INSTALL":
            annotate(
                "error",
                f"{name}: recommendation DO_NOT_INSTALL (score {score}, {n_issues} findings)",
            )
            ok = False
        elif ok and recommendation == "CAUTION":
            annotate(
                "warning",
                f"{name}: CAUTION (score {score}, {n_issues} findings) — review before merging",
            )
        if not ok:
            failed.append(name)

    print(f"\n{'skill':<32} {'score':>5} {'severity':<9} {'recommendation':<15} findings")
    for name, score, severity, recommendation, n in rows:
        print(f"{name:<32} {score!s:>5} {severity!s:<9} {recommendation!s:<15} {n}")

    if failed:
        print(f"\nFAILED: {', '.join(failed)}")
        return 1
    print(f"\nAll {len(reports)} skill(s) passed the gate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
