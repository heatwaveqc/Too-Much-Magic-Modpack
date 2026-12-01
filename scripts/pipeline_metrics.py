#!/usr/bin/env python3
"""Read-only weekly engineering baseline. No merge or build authority."""
import collections
import datetime as dt
import json
import math
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request

UTC = dt.timezone.utc
READY = "status: ready-for-integration"
TARGETS = {"main", "test/full-integration", "dev/progression", "dev/art"}

def stamp(value):
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None

def in_window(value, start, end):
    t = stamp(value)
    return t is not None and start <= t < end

def distribution(values):
    values = sorted(values)
    if not values:
        return {"n": 0, "median_hours": None, "p90_hours": None}
    return {"n": len(values), "median_hours": round(statistics.median(values), 2),
            "p90_hours": round(values[math.ceil(.9 * len(values)) - 1], 2)}

def hours(start, end):
    return (end - start).total_seconds() / 3600

def ready_label(pr):
    return any(x.get("name") == READY for x in pr.get("labels", []))

def valid_handoff(pr):
    if pr.get("draft") or not ready_label(pr):
        return False
    blocks = re.findall(r"<!-- tyr-integration\s+(.*?)\s*-->", pr.get("body") or "", re.S)
    if len(blocks) != 1:
        return False
    try:
        b = json.loads(blocks[0])
    except (ValueError, TypeError):
        return False
    if not isinstance(b, dict):
        return False
    deps = b.get("depends_on")
    return (b.get("schema") == 1 and
            b.get("head") == pr["head"]["sha"] and
            b.get("target") == pr["base"]["ref"] and
            all(isinstance(b.get(k), str) and b[k].strip()
                for k in ("writer", "acceptance", "scope")) and
            isinstance(deps, list) and
            all(type(x) is int and x > 0 for x in deps) and
            len(set(deps)) == len(deps))

def last_ready_label(events, cutoff):
    """Label-entry proxy only; does not certify an exact-head handoff."""
    active = None
    for e in sorted(events, key=lambda x: (x["created_at"], x.get("id", 0))):
        when = stamp(e["created_at"])
        if when > cutoff or (e.get("label") or {}).get("name") != READY:
            continue
        if e["event"] == "labeled":
            active = when
        elif e["event"] == "unlabeled":
            active = None
    return active

class GitHub:
    def __init__(self):
        self.repo = os.environ["GITHUB_REPOSITORY"]
        self.root = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        self.token = os.environ["GH_TOKEN"]
        self.warnings = []
        self.events = {}

    def get(self, path, **query):
        url = self.root + "/repos/" + self.repo + path + "?" + urllib.parse.urlencode(query)
        req = urllib.request.Request(url, headers={
            "Authorization": "Bearer " + self.token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "tmm-pipeline-metrics",
        })
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)

    def pages(self, path, key=None, stop=None, limit=100, **query):
        for page in range(1, limit + 1):
            data = self.get(path, page=page, per_page=100, **query)
            rows = data[key] if key else data
            for row in rows:
                if stop and stop(row):
                    return
                yield row
            if len(rows) < 100:
                return
        self.warnings.append(f"Pagination limit reached: {path}; {query}")

    def pr_events(self, n):
        if n not in self.events:
            self.events[n] = list(self.pages(f"/issues/{n}/events"))
        return self.events[n]

def period(prs, runs, start, end, api):
    merged = [p for p in prs if in_window(p.get("merged_at"), start, end)]
    closed = [p for p in prs if in_window(p.get("closed_at"), start, end)
              and not p.get("merged_at")]
    opened = [p for p in prs if in_window(p["created_at"], start, end)]
    ready_times = []
    for p in merged:
        until = stamp(p["merged_at"])
        ready = last_ready_label(api.pr_events(p["number"]), until)
        if ready is not None:
            ready_times.append(hours(ready, until))
    workflows = {}
    for r in runs:
        if not in_window(r["created_at"], start, end):
            continue
        path = r.get("path") or "(unknown)"
        w = workflows.setdefault(path, {"runs_created": 0, "conclusions": {},
                                       "latest_attempt_elapsed_minutes": 0,
                                       "elapsed_samples": 0, "additional_attempts": 0})
        w["runs_created"] += 1
        conclusion = r.get("conclusion") or r.get("status") or "unknown"
        w["conclusions"][conclusion] = w["conclusions"].get(conclusion, 0) + 1
        w["additional_attempts"] += max(0, (r.get("run_attempt") or 1) - 1)
        if r.get("status") == "completed" and r.get("conclusion") not in ("skipped", "cancelled"):
            first, last = stamp(r.get("run_started_at")), stamp(r.get("updated_at"))
            if first and last and last >= first:
                w["latest_attempt_elapsed_minutes"] += round(hours(first, last) * 60, 2)
                w["elapsed_samples"] += 1
    return {"start_utc": start.isoformat(), "end_exclusive_utc": end.isoformat(),
            "opened": len(opened), "merged": len(merged), "closed_unmerged": len(closed),
            "net_prs": len(opened) - len(merged) - len(closed),
            "merged_by_target": dict(collections.Counter(p["base"]["ref"] for p in merged)),
            "merged_batch_prs": sum(p["head"]["ref"].startswith("integration/candidate/") for p in merged),
            "opened_to_merge": distribution([hours(stamp(p["created_at"]), stamp(p["merged_at"])) for p in merged]),
            "ready_label_to_merge_proxy": distribution(ready_times),
            "ready_label_sample_eligible": len(merged),
            "workflows": workflows}

def collect(api, now):
    end = now.replace(hour=0, minute=0, second=0, microsecond=0)
    middle, start = end - dt.timedelta(days=7), end - dt.timedelta(days=14)
    prs = list(api.pages("/pulls", state="all", sort="updated", direction="desc",
                         stop=lambda p: stamp(p["updated_at"]) < start))
    # Open backlog includes older PRs; not limited to the reporting interval.
    opened = list(api.pages("/pulls", state="open"))
    runs = {}
    for i in range(14):
        day = (start + dt.timedelta(days=i)).date().isoformat()
        # REST filtered workflow-run searches have a 1,000-result cap.
        for r in api.pages("/actions/runs", key="workflow_runs", limit=10, created=day):
            runs[r["id"]] = r
    eligible = [p for p in opened if p["base"]["ref"] in TARGETS and valid_handoff(p)]
    age = []
    for p in eligible:
        since = last_ready_label(api.pr_events(p["number"]), now)
        if since:
            age.append(hours(since, now))
    return {"schema": 1, "generated_utc": now.isoformat(),
            "previous": period(prs, runs.values(), start, middle, api),
            "latest": period(prs, runs.values(), middle, end, api),
            "backlog": {"open": len(opened), "ready_labelled": sum(ready_label(p) for p in opened),
                        "current_handoff_proxy": len(eligible),
                        "ready_label_age_proxy": distribution(age)},
            "coverage_warnings": api.warnings,
            "limits": [
                "PR counts include all targets, not distinct workstreams; batch PRs are counted once.",
                "Ready-label time and structured handoff counts are proxies, not exact readiness or merge eligibility.",
                "Runs are grouped by creation date and latest reported attempt; elapsed time is wall-clock, not billed runner minutes.",
                "Skipped/cancelled runs are counted separately; successful selector runs are not validated candidate passes.",
                "No exact candidate first-pass, duplicate candidate inputs, full-build first-pass, escaped regression or owner-intervention metric yet. Do not infer them from workflow conclusions.",
                "A pagination warning makes affected totals incomplete; missing API access fails the report."
            ]}

def summary(data):
    lines = ["# Weekly pipeline metrics (UTC)", "",
             "Two complete seven-day windows; current backlog is a point-in-time snapshot.",
             "", "| Metric | Previous | Latest |", "|---|---:|---:|"]
    p, q = data["previous"], data["latest"]
    for key in ("opened", "merged", "closed_unmerged", "net_prs", "merged_batch_prs"):
        lines.append(f"| {key} | {p[key]} | {q[key]} |")
    for key in ("opened_to_merge", "ready_label_to_merge_proxy"):
        for field in ("n", "median_hours", "p90_hours"):
            lines.append(f"| {key} {field} | {p[key][field]} | {q[key][field]} |")
    lines += ["", "## Backlog", "", json.dumps(data["backlog"], indent=2),
              "", "## Workflow executions (latest window)", "",
              "| Workflow path | Runs | Success | Failure | Skipped | Cancelled | Elapsed minutes (proxy) |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for path, w in sorted(q["workflows"].items()):
        safe = path.replace("|", "/").replace("\n", " ")
        c = w["conclusions"]
        lines.append(f"| {safe} | {w['runs_created']} | {c.get('success', 0)} | {c.get('failure', 0)} | {c.get('skipped', 0)} | {c.get('cancelled', 0)} | {w['latest_attempt_elapsed_minutes']:.1f} |")
    lines += ["", "## Limits", ""] + ["- " + x for x in data["limits"]]
    if data["coverage_warnings"]:
        lines += ["", "## INCOMPLETE COVERAGE"] + ["- " + x for x in data["coverage_warnings"]]
    return "\n".join(lines) + "\n"

def self_test():
    assert distribution([])["median_hours"] is None
    assert distribution([10, 1, 2]) == {"n": 3, "median_hours": 2, "p90_hours": 10}
    now = stamp("2026-12-01T00:00:00Z")
    label = {"name": READY}
    events = [{"event": "labeled", "label": label, "created_at": "2026-11-28T00:00:00Z"},
              {"event": "unlabeled", "label": label, "created_at": "2026-11-29T00:00:00Z"}]
    assert last_ready_label(events, now) is None
    assert last_ready_label(events[:1], now) == stamp(events[0]["created_at"])
    assert not in_window(now.isoformat(), now - dt.timedelta(days=7), now)
    pr = {"draft": False, "labels": [label], "head": {"sha": "a"*40},
          "base": {"ref": "main"}, "body": "<!-- tyr-integration\n" + json.dumps(
          {"schema": 1, "head": "a"*40, "target": "main", "writer": "QA",
           "acceptance": "#991", "scope": "pilot", "depends_on": []}) + "\n-->"}
    assert valid_handoff(pr)
    pr["head"]["sha"] = "b"*40
    assert not valid_handoff(pr)
    print("PASS: metric calculation and readiness proxy fixtures")

if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        data = collect(GitHub(), dt.datetime.now(UTC))
        with open("pipeline-metrics.json", "w", encoding="utf-8") as out:
            json.dump(data, out, indent=2, sort_keys=True)
        report = summary(data)
        with open("pipeline-metrics.md", "w", encoding="utf-8") as out:
            out.write(report)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(report)
    else:
        sys.exit("Usage: pipeline_metrics.py [--self-test]")
