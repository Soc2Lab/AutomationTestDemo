#!/usr/bin/env python3
"""Build a Markdown summary of the latest Katalon JUnit report.

Usage: python3 katalon-summary.py <report-dir> [summary-output-file]

Prints the Markdown summary to stdout (feed it to $GITHUB_STEP_SUMMARY) and,
when the output file is given, also writes it there (used for the PR comment).
Always exits 0: the job status is decided by the Katalon step's exit code.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def clean(text: str, limit: int = 500) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def failure_detail(message: str) -> str:
    lines = [ln.strip() for ln in (message or "").splitlines() if ln.strip()]
    reason = ""
    for i, ln in enumerate(lines):
        if ln.lower().startswith("reason:"):
            reason = lines[i + 1] if i + 1 < len(lines) else ""
            break
    if not reason:
        reason = next((ln for ln in lines if "Exception" in ln or "Error" in ln), lines[0] if lines else "")
    return clean(reason, 400)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    report_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("")
    out_file = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    junit_files = sorted(report_dir.rglob("JUnit_Report.xml"), key=lambda p: p.stat().st_mtime, reverse=True) if report_dir.exists() else []
    md: list[str] = []

    if not junit_files:
        md.append("## Katalon UI Tests — ⚠️ Report not found")
        md.append("")
        md.append("The Katalon step did not produce `JUnit_Report.xml`. Check the **Run Katalon UI tests** step log.")
        text = "\n".join(md) + "\n"
        sys.stdout.write(text)
        if out_file:
            out_file.write_text(text, encoding="utf-8")
        return 0

    junit = junit_files[0]
    root = ET.parse(junit).getroot()

    cases = []
    for tc in root.iter("testcase"):
        name = tc.get("name", "")
        name = re.sub(r"^Test Cases/", "", name)
        status = tc.get("status", "UNKNOWN")
        failure = tc.find("failure")
        error = tc.find("error")
        detail = ""
        if failure is not None:
            detail = failure_detail(failure.get("message", ""))
        elif error is not None:
            detail = clean(error.get("message", ""), 400)
        cases.append((name, status, tc.get("time", ""), detail))

    passed = sum(1 for c in cases if c[1] == "PASSED")
    failed_cases = [c for c in cases if c[1] != "PASSED"]
    total = len(cases)

    if failed_cases:
        md.append(f"## Katalon UI Tests — ❌ {passed}/{total} passed, {len(failed_cases)} failed")
    else:
        md.append(f"## Katalon UI Tests — ✅ {passed}/{total} passed")
    md.append("")
    md.append("| Test | Result | Duration | Failure details |")
    md.append("|---|---|---|---|")
    for name, status, time_, detail in cases:
        icon = "✅ PASSED" if status == "PASSED" else f"❌ {status}"
        md.append(f"| {name} | {icon} | {time_}s | {detail.replace('|', '\\|')} |")
    md.append("")

    shots = sorted(p.name for p in junit.parent.glob("*.png"))
    if failed_cases:
        if shots:
            md.append(f"**Failure screenshots ({len(shots)}):** " + ", ".join(f"`{s}`" for s in shots))
        else:
            md.append("**Failure screenshots:** none found.")
        md.append("")
        md.append("Download the **katalon-reports** artifact from this run to view the screenshots, the HTML report and `execution0.log`.")
        md.append("")
    elif shots:
        md.append(f"Screenshots in report: {len(shots)} file(s) (see the **katalon-reports** artifact).")
        md.append("")

    text = "\n".join(md) + "\n"
    sys.stdout.write(text)
    if out_file:
        out_file.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
