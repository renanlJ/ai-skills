#!/usr/bin/env python3
"""Merge per-skill SARIF reports into a single-run SARIF for code scanning.

GitHub code scanning no longer combines multiple SARIF runs under one
category, so each reports/<skill>.sarif (one run each, artifact URIs relative
to the skill dir) is folded into a single run with URIs rebased to
skills/<skill>/.

Usage: merge-sarif.py [REPORT_DIR] [OUT_FILE]
"""
import glob
import json
import os
import sys


def rebase_uris(node, prefix):
    """Rewrite every relative artifactLocation.uri under node with prefix."""
    if isinstance(node, dict):
        for key, value in node.items():
            if (
                key == "artifactLocation"
                and isinstance(value, dict)
                and "uriBaseId" not in value
                and isinstance(value.get("uri"), str)
                and not value["uri"].startswith(("file://", "https://", "http://", "/"))
            ):
                value["uri"] = prefix + value["uri"]
            else:
                rebase_uris(value, prefix)
    elif isinstance(node, list):
        for item in node:
            rebase_uris(item, prefix)


def main():
    report_dir = sys.argv[1] if len(sys.argv) > 1 else "reports"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(report_dir, "combined.sarif")

    files = sorted(
        f
        for f in glob.glob(os.path.join(report_dir, "*.sarif"))
        if os.path.realpath(f) != os.path.realpath(out)
    )
    if not files:
        print(f"no SARIF files in {report_dir}/", file=sys.stderr)
        return 2

    merged_run = None
    rules = {}
    results = []

    for path in files:
        skill = os.path.splitext(os.path.basename(path))[0]
        with open(path) as f:
            doc = json.load(f)
        for run in doc.get("runs", []):
            if merged_run is None:
                merged_run = run
            for rule in run.get("tool", {}).get("driver", {}).get("rules", []):
                rules.setdefault(rule.get("id"), rule)
            for result in run.get("results", []):
                # Baselined (human-reviewed) findings are already visible in the
                # JSON reports; dropping them here keeps code scanning focused
                # on unresolved alerts.
                if result.get("suppressions"):
                    continue
                rebase_uris(result, f"skills/{skill}/")
                results.append(result)

    if merged_run is None:
        print("no SARIF runs found", file=sys.stderr)
        return 2

    merged_run["tool"]["driver"]["rules"] = list(rules.values())
    merged_run["results"] = results
    doc = {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0", "runs": [merged_run]}
    with open(out, "w") as f:
        json.dump(doc, f, indent=2)
    print(f"wrote {out}: {len(results)} result(s), {len(rules)} rule(s), {len(files)} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
