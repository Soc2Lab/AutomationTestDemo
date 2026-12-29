#!/usr/bin/env python3
"""Turn the latest Katalon JUnit report into (1) a Markdown summary for the
GitHub Actions run page and (2) a self-contained HTML dashboard report.

Usage:
  python3 katalon-summary.py <report-dir> [summary-md-output] [report-html-output]

- Markdown goes to stdout (pipe it into $GITHUB_STEP_SUMMARY) and, when given,
  to the md output file.
- The HTML dashboard (inline CSS/SVG, screenshots embedded as base64) is
  written to the html output path, e.g. inside the artifact folder.
Always exits 0: the job status is decided by the Katalon step's exit code.
"""
import base64
import datetime
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def clean(text: str, limit: int = 500) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


EXCEPTION_CLASS = re.compile(r"^(?:[A-Za-z_$][\w$]*\.)+[A-Za-z_$][\w$]*(?:Exception|Error|Throwable):\s*")
LOCATION_FRAME = re.compile(r"^at (.+?)\.run\(\1:(\d+)\)$")


def strip_exception_class(text: str) -> str:
    return EXCEPTION_CLASS.sub("", (text or "").strip())


def parse_failure(message: str) -> dict:
    """Pull the useful bits out of a Katalon JUnit failure message:
    the failed step, the root cause, expected vs actual text, and the script line."""
    lines = [ln.strip() for ln in (message or "").splitlines() if ln.strip()]
    step = ""
    for i, ln in enumerate(lines):
        if ln.lower().startswith("reason:"):
            step = ln.split(":", 1)[1].strip()
            if not step and i + 1 < len(lines):
                step = lines[i + 1]
            break
    step = strip_exception_class(step)

    causes = [strip_exception_class(ln[len("Caused by:"):]) for ln in lines if ln.startswith("Caused by:")]
    cause = causes[-1] if causes else ""
    if not step and not cause:
        step = next((ln for ln in lines if "Exception" in ln or "Error" in ln), lines[0] if lines else "")
        step = strip_exception_class(step)

    location = ""
    for ln in lines:
        m = LOCATION_FRAME.match(ln)
        if m:
            location = f"{m.group(1)} (script line {m.group(2)})"
            break

    expected = actual = ""
    m = re.search(r"Actual text ['\"](.+?)['\"] and expected text ['\"](.+?)['\"]", cause)
    if m:
        actual, expected = m.group(1), m.group(2)

    return {
        "step": clean(step, 300),
        "cause": clean(cause, 400),
        "expected": expected,
        "actual": actual,
        "location": location,
    }


def has_failure_info(info: dict) -> bool:
    return any(info.get(k) for k in ("step", "cause", "expected", "actual", "location"))


def failure_markdown(info: dict) -> str:
    if not has_failure_info(info):
        return ""
    parts = []
    has_expected_actual = bool(info["expected"] or info["actual"])
    if has_expected_actual:
        parts.append(f"**Expected:** `{info['expected']}` · **Actual:** `{info['actual']}`")
    if info["step"]:
        parts.append(f"**Step:** {info['step']}")
    if info["cause"] and not has_expected_actual and info["cause"] != info["step"]:
        parts.append(f"**Cause:** {info['cause']}")
    if info["location"]:
        parts.append(f"**Location:** {info['location']}")
    return "<br>".join(parts)


def failure_html(info: dict, raw: str) -> str:
    if not has_failure_info(info):
        return f'<div class="err">{html.escape(raw)}</div>' if raw else '<span class="muted">—</span>'
    parts = []
    has_expected_actual = bool(info["expected"] or info["actual"])
    if has_expected_actual:
        parts.append(
            f'<div><span class="lbl">Expected</span><code>{html.escape(info["expected"])}</code></div>'
            f'<div><span class="lbl">Actual</span><code>{html.escape(info["actual"])}</code></div>'
        )
    if info["step"]:
        parts.append(f'<div><span class="lbl">Step</span>{html.escape(info["step"])}</div>')
    if info["cause"] and not has_expected_actual and info["cause"] != info["step"]:
        parts.append(f'<div><span class="lbl">Cause</span>{html.escape(info["cause"])}</div>')
    if info["location"]:
        parts.append(f'<div><span class="lbl">Location</span>{html.escape(info["location"])}</div>')
    return '<div class="err">' + "".join(parts) + "</div>"


def to_float(value: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def coverage_bar(passed: int, total: int) -> str:
    if total <= 0:
        return ""
    cells = total if total <= 20 else 20
    filled = round(cells * passed / total)
    return "".join("🟩" if i < filled else "🟥" for i in range(cells))


def build_markdown(cases, passed, failed, total, total_time, shots):
    md = []
    if failed:
        md.append(f"## Katalon UI Tests — ❌ {passed}/{total} passed, {failed} failed")
    else:
        md.append(f"## Katalon UI Tests — ✅ {passed}/{total} passed")
    md.append("")
    pct = (100.0 * passed / total) if total else 0.0
    md.append(f"### Test coverage: {pct:.1f}%")
    md.append("")
    md.append(f"{coverage_bar(passed, total)} **{passed}/{total} passed** · {failed} failed · {total_time:.1f}s total")
    md.append("")
    md.append("| Test | Result | Duration | Failure details |")
    md.append("|---|---|---|---|")
    for name, status, time_, info in cases:
        icon = "✅ PASSED" if status == "PASSED" else f"❌ {status}"
        detail = failure_markdown(info).replace("|", "\\|") if status != "PASSED" else ""
        md.append(f"| {name} | {icon} | {time_}s | {detail} |")
    md.append("")
    if shots:
        if failed:
            md.append(f"**Failure screenshots ({len(shots)}):** " + ", ".join(f"`{s}`" for s in shots))
        else:
            md.append(f"**Screenshots ({len(shots)}):** " + ", ".join(f"`{s}`" for s in shots))
        md.append("")
    md.append(
        "Open **`Test-Report.html`** in the **katalon-reports** artifact for the visual report "
        "(coverage chart, test table, embedded screenshots)."
    )
    md.append("")
    return "\n".join(md) + "\n"


CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f1f5f9;color:#0f172a;font-family:'Segoe UI',system-ui,-apple-system,Roboto,Arial,sans-serif;line-height:1.5}
.wrap{max-width:1040px;margin:0 auto;padding:28px 20px 48px}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;justify-content:space-between;margin-bottom:20px}
h1{margin:0;font-size:24px;letter-spacing:-.01em}
.sub{color:#64748b;font-size:13px;margin-top:4px}
.badge{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:999px;font-weight:700;font-size:14px}
.badge.ok{background:#dcfce7;color:#166534}
.badge.bad{background:#fee2e2;color:#991b1b}
.badge.warn{background:#fef3c7;color:#92400e}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin-bottom:18px}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:16px 18px;box-shadow:0 1px 2px rgba(15,23,42,.05)}
.card .label{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:#64748b;font-weight:600}
.card .value{font-size:28px;font-weight:800;margin-top:4px}
.card.pass .value{color:#16a34a}.card.fail .value{color:#dc2626}.card.time .value{color:#2563eb}
.coverage{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:20px;margin-bottom:18px;display:flex;flex-wrap:wrap;gap:26px;align-items:center;box-shadow:0 1px 2px rgba(15,23,42,.05)}
.donut{flex:0 0 140px}
.donut svg{display:block}
.coverage .info h2{margin:0 0 6px;font-size:17px}
.coverage .info p{margin:0;color:#475569;font-size:14px}
.bar{height:12px;background:#e2e8f0;border-radius:999px;overflow:hidden;margin-top:12px;max-width:520px}
.bar > span{display:block;height:100%;background:linear-gradient(90deg,#22c55e,#16a34a);border-radius:999px}
.tablecard{background:#fff;border:1px solid #e2e8f0;border-radius:14px;overflow:hidden;box-shadow:0 1px 2px rgba(15,23,42,.05);margin-bottom:18px}
table{width:100%;border-collapse:collapse;font-size:14px}
th{text-align:left;background:#f8fafc;color:#475569;font-size:12px;letter-spacing:.05em;text-transform:uppercase;padding:11px 14px;border-bottom:1px solid #e2e8f0}
td{padding:12px 14px;border-bottom:1px solid #f1f5f9;vertical-align:top}
tr:last-child td{border-bottom:none}
tr.failed td{background:#fff5f5}
.pill{display:inline-block;padding:3px 10px;border-radius:999px;font-weight:700;font-size:12px;white-space:nowrap}
.pill.ok{background:#dcfce7;color:#166534}.pill.bad{background:#fee2e2;color:#991b1b}.pill.other{background:#fef3c7;color:#92400e}
.err{font-family:Consolas,Menlo,monospace;font-size:12px;color:#b91c1c;word-break:break-word}
.err > div{padding:2px 0}
.err .lbl{display:inline-block;min-width:68px;margin-right:8px;color:#64748b;font-family:'Segoe UI',system-ui,Arial,sans-serif;font-weight:700;font-size:10px;letter-spacing:.06em;text-transform:uppercase}
.err code{background:#fee2e2;border-radius:4px;padding:1px 5px;color:#991b1b}
.muted{color:#64748b}
.shots h2{font-size:17px;margin:0 0 12px}
.shot-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.shot{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:10px;box-shadow:0 1px 2px rgba(15,23,42,.05)}
.shot img{width:100%;height:auto;display:block;border-radius:8px;border:1px solid #e2e8f0}
.shot .cap{font-size:12px;color:#64748b;margin-top:6px;font-family:Consolas,Menlo,monospace}
footer{margin-top:22px;color:#64748b;font-size:12px;display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between}
a{color:#2563eb}
@media (max-width:640px){.card .value{font-size:22px}td,th{padding:9px 10px}}
"""


def build_html(cases, passed, failed, total, total_time, shots, screenshot_dir):
    pct = (100.0 * passed / total) if total else 0.0
    radius = 54
    circ = 2 * 3.141592653589793 * radius
    dash = circ * pct / 100.0
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    server = os.environ.get("GITHUB_SERVER_URL", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    run_url = f"{server}/{repo}/actions/runs/{run_id}" if server and repo and run_id else ""
    run_link = f'<a href="{html.escape(run_url)}">View workflow run ↗</a>' if run_url else ""

    if failed:
        badge = f'<span class="badge bad">✖ {passed}/{total} passed · {failed} failed</span>'
        status_text, status_color = "FAILED", "#dc2626"
    else:
        badge = f'<span class="badge ok">✔ {passed}/{total} passed</span>'
        status_text, status_color = "PASSED", "#16a34a"

    rows = []
    for name, status, time_, info in cases:
        if status == "PASSED":
            pill = '<span class="pill ok">PASSED</span>'
            row_cls = "passed-row"
            err = '<span class="muted">—</span>'
        else:
            pill = f'<span class="pill bad">{html.escape(status)}</span>'
            row_cls = "failed"
            err = failure_html(info, info.get("raw", "") if isinstance(info, dict) else "")
        rows.append(
            f'<tr class="{row_cls}"><td>{html.escape(name)}</td><td>{pill}</td>'
            f'<td class="muted">{html.escape(time_)}s</td><td>{err}</td></tr>'
        )

    shot_html = ""
    if shots:
        items = []
        for shot in shots:
            try:
                data = base64.b64encode((screenshot_dir / shot).read_bytes()).decode("ascii")
                items.append(
                    f'<div class="shot"><a href="data:image/png;base64,{data}" target="_blank">'
                    f'<img alt="{html.escape(shot)}" src="data:image/png;base64,{data}"></a>'
                    f'<div class="cap">{html.escape(shot)}</div></div>'
                )
            except OSError:
                items.append(f'<div class="shot"><div class="cap">{html.escape(shot)} (unreadable)</div></div>')
        title = "Screenshots captured on failure" if failed else "Screenshots"
        shot_html = (
            f'<section class="shots"><h2>{title} ({len(shots)})</h2>'
            f'<div class="shot-grid">{"".join(items)}</div></section>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Katalon UI Tests — Test Report</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Katalon UI Tests — Test Report</h1>
      <div class="sub">{html.escape(now)}{(" · " + html.escape(repo)) if repo else ""}</div>
    </div>
    {badge}
  </header>

  <section class="grid">
    <div class="card"><div class="label">Total tests</div><div class="value">{total}</div></div>
    <div class="card pass"><div class="label">Passed</div><div class="value">{passed}</div></div>
    <div class="card fail"><div class="label">Failed</div><div class="value">{failed}</div></div>
    <div class="card time"><div class="label">Duration</div><div class="value">{total_time:.1f}s</div></div>
  </section>

  <section class="coverage">
    <div class="donut">
      <svg width="140" height="140" viewBox="0 0 140 140" role="img" aria-label="Test coverage {pct:.1f}%">
        <circle cx="70" cy="70" r="{radius}" fill="none" stroke="#e2e8f0" stroke-width="16"/>
        <circle cx="70" cy="70" r="{radius}" fill="none" stroke="{status_color}" stroke-width="16"
                stroke-dasharray="{dash:.2f} {circ - dash:.2f}" stroke-linecap="round"
                transform="rotate(-90 70 70)"/>
        <text x="70" y="66" text-anchor="middle" font-size="24" font-weight="800" fill="#0f172a">{pct:.1f}%</text>
        <text x="70" y="86" text-anchor="middle" font-size="11" fill="#64748b">coverage</text>
      </svg>
    </div>
    <div class="info">
      <h2>Test coverage — {pct:.1f}%</h2>
      <p>{passed} of {total} tests passed ({status_text}).</p>
      <div class="bar"><span style="width:{pct:.1f}%"></span></div>
    </div>
  </section>

  <section class="tablecard">
    <table>
      <thead><tr><th>Test</th><th>Result</th><th>Duration</th><th>Failure details</th></tr></thead>
      <tbody>
        {"".join(rows)}
      </tbody>
    </table>
  </section>

  {shot_html}

  <footer>
    <span>Generated from JUnit_Report.xml · renderer: .github/scripts/katalon-summary.py</span>
    {run_link}
  </footer>
</div>
</body>
</html>
"""


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    report_dir = Path(args[0]) if len(args) > 0 else Path("")
    md_file = Path(args[1]) if len(args) > 1 and args[1] else None
    html_file = Path(args[2]) if len(args) > 2 and args[2] else None

    junit_files = (
        sorted(report_dir.rglob("JUnit_Report.xml"), key=lambda p: p.stat().st_mtime, reverse=True)
        if report_dir.exists()
        else []
    )

    if not junit_files:
        md = (
            "## Katalon UI Tests — ⚠️ Report not found\n\n"
            "The Katalon step did not produce `JUnit_Report.xml`. Check the **Run Katalon UI tests** step log.\n"
        )
        sys.stdout.write(md)
        if md_file:
            md_file.write_text(md, encoding="utf-8")
        if html_file:
            html_file.parent.mkdir(parents=True, exist_ok=True)
            html_file.write_text(
                "<!DOCTYPE html><meta charset='utf-8'><title>Katalon UI Tests — Report not found</title>"
                "<body style='font-family:Segoe UI,Arial,sans-serif;padding:32px'>"
                "<h1>Katalon UI Tests — Report not found</h1>"
                "<p>The Katalon step did not produce JUnit_Report.xml. Check the workflow log.</p></body>",
                encoding="utf-8",
            )
        return 0

    junit = junit_files[0]
    root = ET.parse(junit).getroot()

    cases = []
    for tc in root.iter("testcase"):
        name = re.sub(r"^Test Cases/", "", tc.get("name", ""))
        status = tc.get("status", "UNKNOWN")
        failure = tc.find("failure")
        error = tc.find("error")
        info = {}
        if failure is not None:
            info = parse_failure(failure.get("message", ""))
        elif error is not None:
            info = parse_failure(error.get("message", ""))
        if status != "PASSED" and not info:
            info = {"step": "", "cause": "", "expected": "", "actual": "", "location": ""}
        info["raw"] = clean((failure if failure is not None else error).get("message", "") if (failure is not None or error is not None) else "", 400)
        cases.append((name, status, tc.get("time", ""), info))

    total = len(cases)
    passed = sum(1 for c in cases if c[1] == "PASSED")
    failed = total - passed
    total_time = sum(to_float(c[2]) for c in cases)
    shots = sorted(p.name for p in junit.parent.glob("*.png"))

    md = build_markdown(cases, passed, failed, total, total_time, shots)
    sys.stdout.write(md)
    if md_file:
        md_file.write_text(md, encoding="utf-8")

    if html_file:
        html_file.parent.mkdir(parents=True, exist_ok=True)
        html_file.write_text(
            build_html(cases, passed, failed, total, total_time, shots, junit.parent),
            encoding="utf-8",
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
