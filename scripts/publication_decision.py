"""Classify one worker CAS response from Git history. Never writes state or calls a provider."""
import argparse
import json
import re
import random
import time
import subprocess
from pathlib import Path

MAX_TRIES = 5


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def projection(root, commit, scene, worker):
    state = json.loads(git(root, "show", commit + ":production/queue.json"))
    batch = state["parallel_batch"]
    if batch["id"] not in {"parallel-test-03", "phase-4-genesis-48", "genesis-100-final-52"}:
        raise ValueError("Wrong batch")
    return (state["control"], batch["assignments"][worker], batch.get("correction") if worker == "000004" else None,
            [r for r in state["runs"] if r.get("worker") == worker],
            [s for s in state["scenes"] if s["id"] == scene])


def decide(root, draft, scene, worker, number):
    if not 1 <= number <= MAX_TRIES or not re.fullmatch("[0-9a-f]{40}", draft):
        raise ValueError("Invalid attempt number or draft")
    base = git(root, "rev-parse", draft + "^")
    live = git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main").split()[0]
    git(root, "fetch", "--quiet", "origin", live)
    git(root, "merge-base", "--is-ancestor", base, live)
    paths = git(root, "diff", "--name-only", base, draft).splitlines()
    state = json.loads(git(root, "show", base + ":production/queue.json"))
    correction = state["parallel_batch"].get("correction")
    original = f"assets/originals/{scene}"
    if correction and scene == "genesis-007-v006-v010" and worker == correction["worker"]:
        original += "-attempt-02"
    if not paths or any(p not in {"production/queue.json", "index.html", original + ".png", original + ".jpg"}
                        and not re.fullmatch(r"production/runs/[a-zA-Z0-9_.-]+\.json", p) for p in paths):
        raise ValueError("Unexpected worker draft paths")
    def observed(commit):
        extras = [git(root, "ls-tree", commit, "--", path)
                  for path in paths if path not in {"index.html", "production/queue.json"}]
        return projection(root, commit, scene, worker), extras
    expected = observed(draft)
    before = observed(base)
    if not expected[0][-1] or scene not in [a["scene_id"] for a in before[0][1]] or expected == before:
        raise ValueError("Draft lacks distinct evidence for this assigned operation")
    # Even a connector-created commit with different author metadata has the same tree.
    history = git(root, "rev-list", "--first-parent", "--reverse", base + ".." + live).splitlines()
    landed = False
    for commit in history:
        snapshot = observed(commit)
        if snapshot == expected:
            landed = True
        elif landed or snapshot != before:
            return "stop_changed_ownership_or_state", live
    if landed:
        return "published_read_back", live
    if not history:
        return "stop_uncertain_or_transport_error", live
    # Old expected SHA can no longer succeed. No intervening commit contains the operation.
    return ("reapply_on_live" if number < MAX_TRIES else "stop_retry_limit"), live


def publication_loop(root, scene, worker, first_draft, next_draft, report, pause=time.sleep):
    """The caller publishes each guarded draft with its own connector. Only bookkeeping is retried."""
    draft = first_draft
    for number in range(1, MAX_TRIES + 1):
        action, live = decide(root, draft, scene, worker, number)
        report(number, action, live)
        if action != "reapply_on_live":
            return action
        pause(random.uniform(0.2, 1))
        # The caller keeps the previous draft and regenerates bookkeeping using the CLI.
        draft = next_draft()
        if not re.fullmatch("[0-9a-f]{40}", draft) or git(root, "rev-parse", draft + "^") != live:
            raise ValueError("Replacement draft must descend directly from the verified live parent")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--draft", required=True)
    p.add_argument("--scene", required=True)
    p.add_argument("--worker", choices=["000004", "000005"], required=True)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--try-number", type=int)
    mode.add_argument("--follow", action="store_true", help="Read each next published draft SHA on stdin after a retry decision")
    args = p.parse_args()
    def report(number, action, head):
        print(json.dumps({"try": number, "action": action, "live_head": head, "generation_authorized": False}), flush=True)

    if args.follow:
        publication_loop(Path.cwd(), args.scene, args.worker, args.draft, input, report)
    else:
        action, head = decide(Path.cwd(), args.draft, args.scene, args.worker, args.try_number)
        report(args.try_number, action, head)
