"""Read-only audit of AGENTS.md blobs against the canonical main pointer."""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from urllib.request import Request, urlopen

REPO = "heatwaveqc/Too-Much-Magic-Modpack"
TARGETS = {
    "test/full-integration": {"AGENTS.md"},
    "dev/progression": {"AGENTS.md"},
    "dev/art": {"AGENTS.md", "art/AGENTS.md"},
}
SHA = re.compile(r"^[0-9a-f]{40}$")


def exact_sha(value):
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise ValueError("missing or invalid exact SHA")
    return value


def pointer_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def validate_tree(branch, tree, expected):
    if branch not in TARGETS:
        raise ValueError("unknown target")
    if tree.get("truncated") is not False or not isinstance(tree.get("tree"), list):
        raise ValueError("incomplete recursive Git tree")
    entries = [e for e in tree["tree"] if PurePosixPath(e["path"]).name.casefold() == "agents.md"]
    seen = set()
    errors = []
    for e in entries:
        path = e["path"]
        if path in seen:
            errors.append(f"{path}: duplicate tree path")
        seen.add(path)
        if e.get("type") != "blob" or e.get("mode") != "100644" or e.get("sha") != expected:
            errors.append(f"{path}: not the exact canonical pointer blob")
    errors.extend(f"{path}: required pointer absent" for path in sorted(TARGETS[branch] - seen))
    return errors


def api(path):
    request = Request("https://api.github.com/repos/" + REPO + path, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "tmm-agent-policy-audit",
    })
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def branch_tip(branch):
    return exact_sha(api("/git/ref/heads/" + quote(branch, safe="/"))["object"]["sha"])


def verify_commit(branch, commit, expected):
    details = api("/git/commits/" + exact_sha(commit))
    if details["sha"] != commit:
        raise ValueError("commit identity mismatch")
    tree_sha = exact_sha(details["tree"]["sha"])
    tree = api("/git/trees/" + tree_sha + "?recursive=1")
    if tree["sha"] != tree_sha:
        raise ValueError("tree identity mismatch")
    errors = validate_tree(branch, tree, expected)
    if errors:
        raise ValueError(branch + " at " + commit + ": " + "; ".join(errors))
    print(f"PASS {branch} {commit} tree {tree_sha}: canonical AGENTS pointers", flush=True)
    return details


def main():
    if os.environ.get("GITHUB_REPOSITORY") != REPO:
        raise ValueError("wrong consumer repository")
    policy = exact_sha(subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
    expected = pointer_blob(Path("docs/BRANCH-AGENT-POINTER.md").read_bytes())
    if branch_tip("main") != policy:
        raise ValueError("trusted main policy checkout stale; refresh audit")
    print(f"Policy main {policy}, canonical pointer blob {expected}", flush=True)
    event = os.environ["GITHUB_EVENT_NAME"]
    if event == "pull_request":
        payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        pr = payload["pull_request"]
        branch = pr["base"]["ref"]
        if branch not in TARGETS or pr["base"]["repo"]["full_name"] != REPO:
            raise ValueError("unexpected PR target")
        base, head = exact_sha(pr["base"]["sha"]), exact_sha(pr["head"]["sha"])
        candidate = exact_sha(os.environ["GITHUB_SHA"])
        details = verify_commit(branch, candidate, expected)
        if [p["sha"] for p in details["parents"]] != [base, head]:
            raise ValueError("prospective merge parents mismatch")
        live = api("/pulls/" + str(int(payload["number"])))
        if (live["state"] != "open" or live["base"]["ref"] != branch
                or live["head"]["sha"] != head or branch_tip(branch) != base
                or live["merge_commit_sha"] != candidate):
            raise ValueError("candidate stale or PR changed")
        print(f"Exact current candidate {candidate}; base {base}; head {head}", flush=True)
    elif event in {"schedule", "workflow_dispatch", "push"}:
        for branch in TARGETS:
            commit = branch_tip(branch)
            verify_commit(branch, commit, expected)
            if branch_tip(branch) != commit:
                raise ValueError(branch + ": changed during audit; refresh")
    else:
        raise ValueError("unsupported event")
    if branch_tip("main") != policy:
        raise ValueError("main policy changed during audit; refresh")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
