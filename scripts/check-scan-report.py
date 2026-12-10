#!/usr/bin/env python3
"""Apply the ai-skills gate policy to SkillSpector JSON reports.

Usage: check-scan-report.py [REPORT_DIR] [--llm] [--policy FILE] [--summary-md FILE]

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

--summary-md writes a human-readable Markdown table (used for the PR comment
and the GitHub Actions job summary).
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


def verdict(report, name, policy, expect_llm):
    """Return (status, notes): status is PASS, WARN or FAIL."""
    if report.get("execution_successful") is not True:
        return "FAIL", ["scan did not execute successfully"]

    notes = []
    status = "PASS"
    completeness = report.get("analysis_completeness", {})
    if completeness.get("is_complete") is not True:
        coverage = completeness.get("coverage_percent")
        exception = policy.get(name, {})
        floor = exception.get("min_coverage")
        if floor is not None and coverage is not None and coverage >= floor:
            status = "WARN"
            notes.append(
                f"partial coverage {coverage}% accepted (floor {floor}%): "
                f"{exception.get('note', 'no reason recorded')}"
            )
        else:
            return "FAIL", [
                f"incomplete analysis ({completeness.get('status')}, {coverage}%)"
            ]
    if expect_llm and report.get("metadata", {}).get("llm_requested") is not True:
        notes.append("LLM stage did not run")
        status = "FAIL"

    recommendation = report.get("risk_assessment", {}).get("recommendation")
    if recommendation == "DO_NOT_INSTALL":
        notes.append("recommendation DO_NOT_INSTALL")
        status = "FAIL"
    elif recommendation == "CAUTION":
        notes.append("CAUTION — review findings")
        if status != "FAIL":
            status = "WARN"
    return status, notes


def summarize(rows, expect_llm):
    """Build the Markdown summary for PR comments / job summaries."""
    failed = [r for r in rows if r["status"] == "FAIL"]
    warned = [r for r in rows if r["status"] == "WARN"]
    if failed:
        headline = f"FAILED — {len(failed)} of {len(rows)} skill(s) blocked"
    elif warned:
        headline = f"PASSED with warnings — {len(warned)} skill(s) need review"
    else:
        headline = f"PASSED — all {len(rows)} skill(s)"

    lines = [
        "## SkillSpector Gate",
        "",
        f"**{headline}**",
        "",
        "| Skill | Score | Severity | Recommendation | Findings | Coverage | Verdict |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        findings = str(r["issues"])
        if r["suppressed"]:
            findings += f" (+{r['suppressed']} baselined)"
        coverage = (
            f"{r['coverage']}%" if r["coverage"] is not None else "?"
        )
        lines.append(
            f"| {r['name']} | {r['score']} | {r['severity']} | {r['recommendation']} "
            f"| {findings} | {coverage} | {r['status']} |"
        )

    noted = [r for r in rows if r["notes"]]
    if noted:
        lines += ["", "**Notes:**"]
        for r in noted:
            for note in r["notes"]:
                lines.append(f"- `{r['name']}`: {note}")

    mode = "LLM semantic" if expect_llm else "static (`--no-llm`)"
    lines += [
        "",
        "<sub>Policy: `DO_NOT_INSTALL`, incomplete analysis and scan errors block the merge; `CAUTION` warns. "
        "Reviewed exceptions in `baselines/policy.json`, suppressed findings in `baselines/<skill>.yaml`. "
        f"Mode: {mode}. Full reports in the `skillspector-reports` job artifact.</sub>",
    ]
    return "\n".join(lines) + "\n"


def main():
    args = sys.argv[1:]
    expect_llm = "--llm" in args
    positional = [a for a in args if not a.startswith("--")]
    report_dir = positional[0] if positional else "reports"
    policy_path = (
        args[args.index("--policy") + 1] if "--policy" in args else DEFAULT_POLICY
    )
    summary_path = (
        args[args.index("--summary-md") + 1] if "--summary-md" in args else None
    )
    policy = load_policy(policy_path)

    reports = sorted(glob.glob(os.path.join(report_dir, "*.json")))
    if not reports:
        print(f"no JSON reports found in {report_dir}/", file=sys.stderr)
        return 2

    rows = []
    for path in reports:
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            with open(path) as f:
                r = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            annotate("error", f"{name}: unreadable report ({e})")
            rows.append(
                {
                    "name": name,
                    "score": "-",
                    "severity": "-",
                    "recommendation": "-",
                    "issues": "-",
                    "suppressed": 0,
                    "coverage": None,
                    "status": "FAIL",
                    "notes": ["unreadable report"],
                }
            )
            continue

        ra = r.get("risk_assessment", {})
        status, notes = verdict(r, name, policy, expect_llm)
        for note in notes:
            annotate("error" if status == "FAIL" else "warning", f"{name}: {note}")
        rows.append(
            {
                "name": name,
                "score": ra.get("score"),
                "severity": ra.get("severity"),
                "recommendation": ra.get("recommendation"),
                "issues": len(r.get("issues", [])),
                "suppressed": r.get("suppressed_count", len(r.get("suppressed", []))),
                "coverage": r.get("analysis_completeness", {}).get("coverage_percent"),
                "status": status,
                "notes": notes,
            }
        )

    print(f"\n{'skill':<32} {'score':>5} {'severity':<9} {'recommendation':<15} {'verdict':<6} findings")
    for r in rows:
        print(
            f"{r['name']:<32} {r['score']!s:>5} {r['severity']!s:<9} "
            f"{r['recommendation']!s:<15} {r['status']:<6} {r['issues']}"
        )

    if summary_path:
        with open(summary_path, "w") as f:
            f.write(summarize(rows, expect_llm))

    failed = [r["name"] for r in rows if r["status"] == "FAIL"]
    if failed:
        print(f"\nFAILED: {', '.join(failed)}")
        return 1
    print(f"\nAll {len(reports)} skill(s) passed the gate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
