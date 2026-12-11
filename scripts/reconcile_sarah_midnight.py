"""Coordinator-only recovery for Sarah's documented December 10 zero-call stop."""
import hashlib
import json
from pathlib import Path
import uuid
from zoneinfo import ZoneInfo

from portrait_queue import BASE, PortraitQueue, UUID, q

INCIDENT = BASE / "incidents/sarah-midnight.json"
REVIEW = BASE / "incidents/sarah-midnight-review.json"
SCRIPT = "scripts/reconcile_sarah_midnight.py"
SOURCE = "39003b833c2dc4645d9dde2f752806e9ed24492c2742b7e2e1aca60e9abb9d73"
EVIDENCE = "0f5ae326b68e5b44e78148c17fbf29a95a9d2ab29e617d04034ef3c9a090706d"


def reconcile(queue):
    with queue.transition() as (state, people, head):
        row = state["assignments"]["sarah"]
        digest = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        q.require(digest == SOURCE and row["state"] == "dispatched", "Unexpected prior attempt")
        q.require(queue.pin(INCIDENT)["sha256"] == EVIDENCE, "Unexpected scheduler evidence")
        review = q.strict_json(queue.file(REVIEW))
        q.require(review["decision"] == "ready-zero-call-recovery" and review["reviewer"] == "000006"
                  and UUID.fullmatch(review["scheduler_run"]) and review["scheduler_run"] != row["run"]
                  and review["incident"] == queue.pin(INCIDENT)
                  and review["adapter"] == queue.pin(SCRIPT), "Need independent exact recovery review")
        today = q.parse_time(queue.now()).astimezone(ZoneInfo("America/Boise")).date()
        q.require(today > q.parse_time(row["authorized_at"]).astimezone(ZoneInfo("America/Boise")).date(),
                  "Old dispatch still within its original budget day")
        for folder, pattern in (("receipts", "sarah-*.json"), ("originals", "sarah.*")):
            q.require(not any(queue.file(BASE / folder).glob(pattern)), "Existing Sarah output needs reconciliation")
        q.require(row["prompt"] == people["sarah"]["prompt"] and row["profile"] == people["sarah"]["profile"],
                  "Sarah inputs changed")
        archive = state.setdefault("retired_zero_call_assignments", {})
        q.require(row["id"] not in archive, "Already retired")
        archive[row["id"]] = {"person_id": "sarah", "assignment": row, "incident": queue.pin(INCIDENT),
                               "review": queue.pin(REVIEW), "retired_from": head}
        # Retaining the terminal occurrence in the assigned row makes the stock claim reject that UUID.
        fresh = {"id": uuid.uuid4().hex, "worker": row["worker"], "state": "assigned",
                 "assigned_from": head, "run": row["run"]}
        state["assignments"]["sarah"] = fresh
        queue.save(state)
        return fresh


if __name__ == "__main__":
    print(json.dumps(reconcile(PortraitQueue(Path(__file__).resolve().parents[1]))))
