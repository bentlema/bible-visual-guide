"""Exercise real charge/save code against a disposable local Git remote and synthetic native returns."""
import hashlib
from concurrent.futures import Future
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from portrait_batch_claimants import BatchClaimants
from portrait_pair_controller import CheckedPublication, ForegroundOperations, PairController
from portrait_queue import LEDGER, REPO, PortraitQueue, q


def run(source):
    def git(root, *args):
        return subprocess.check_output(["git", "-C", str(root), *map(str, args)], stderr=subprocess.PIPE).decode().strip()

    with TemporaryDirectory() as temp:
        base = Path(temp)
        remote = base / "origin.git"
        root = base / "clone"
        git(base, "clone", "--bare", "--shared", source, remote)
        git(remote, "update-ref", "refs/heads/main", git(source, "rev-parse", "HEAD"))
        git(base, "clone", "--shared", "-b", "main", remote, root)
        git(root, "config", "user.name", "Qualification")
        git(root, "config", "user.email", "qualification@example.invalid")
        now = "2026-12-14T03:10:00Z"
        queue = PortraitQueue(root, now=lambda: now,
                              publication=lambda *args: git(remote, "rev-parse", "refs/heads/main"))
        lists = {"first": ["levi", "judah", "dan", "naphtali", "gad"],
                 "second": ["asher", "issachar", "zebulun", "dinah", "joseph"]}
        admission = dict(session="fixture", groups=lists, holds={"A":"held", "B":"held",
                         "C":"paused", "watchdog":"paused"}, provider_remaining_calls="unknown",
                         observed_at="2026-12-14T03:00:00Z", expires_at="2026-12-14T04:00:00Z",
                         source_pin={"fixture":True})
        baseline = q.strict_json(root / LEDGER)["assignments"]
        manifest = queue.manifest()
        def observe(slot, person):
            path = base / (person + ".json")
            prompt = (root / manifest[person]["prompt"]["path"]).read_text()
            path.write_text(json.dumps(dict(access="available", tool="image_gen__imagegen",
                original_access="local_file", parameters=dict(prompt=prompt, transparent_background=False),
                scratch_directory=str(base), provider_remaining_calls="unknown", service_limit_reached=False)))
            return admission, path, admission["holds"]

        def exchange(request):
            if request["action"] == "publish":
                git(root, "push", "--force-with-lease=refs/heads/main:" + request["expected"],
                    "origin", request["draft"] + ":refs/heads/main")
                return {"published": git(remote, "rev-parse", "refs/heads/main")}
            assert request["action"] == "verify-push-ci"
            return {"workflow_run":dict(head_sha=request["commit"], head_branch="main", event="push",
                repository={"full_name":REPO}, head_repository={"full_name":REPO},
                path=".github/workflows/validate.yml",status="completed",conclusion="success",id=1)}

        futures = {}
        def submit(slot, person, head, row):
            future = Future()
            futures[slot] = (row, future)
            return future

        publisher = CheckedPublication(queue, exchange)
        ops = ForegroundOperations(queue, publisher, admission, observe, submit)
        broker = BatchClaimants(base / "claims", lists)
        controller = PairController(lists, {s:broker.claim(s, broker.issue(s)) for s in lists}, ops)
        for slot in lists:
            controller.dispatch(slot)
        for index, slot in enumerate(reversed(lists)):
            row, future = futures[slot]
            data = BytesIO()
            Image.new("RGB", (120, 160), (index, 0, 127)).save(data, "PNG")
            data = data.getvalue()
            future.set_result(dict(origin_url="https://example.invalid/fixture", submitted_at=now,
                returned_at=now, outcome="original-returned", bytes=len(data), dispatch=row["dispatch"],
                sha256=hashlib.sha256(data).hexdigest(), original_bytes=data))
            controller.settle(slot)
        final = q.strict_json(root / LEDGER)["assignments"]
        for slot in lists:
            row = final.pop(lists[slot][0])
            assert row["worker"] == slot and row["state"] == "saved" and row["execution_kind"] == "two-worker-trial"
            assert queue.pin(row["receipt"]["path"]) == row["receipt"]
            assert queue.pin(row["original"]["path"]) == row["original"]
        assert baseline == final
        print("Two real-schema charges and reverse-order saves verified against disposable Git.")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else ROOT)
