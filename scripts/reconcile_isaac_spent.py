"""Close Isaac's verified no-output attempt and release its worker, preserving the charge."""
import hashlib
import json
from pathlib import Path

from portrait_queue import BASE, PortraitQueue, UUID, q

INCIDENT = BASE / "incidents/isaac-spent.json"
REVIEW = BASE / "incidents/isaac-spent-review.json"
SCRIPT = "scripts/reconcile_isaac_spent.py"
INCIDENT_SHA = "f345f15a4a4b4c43e28887015987f6794353fada3f308582a9ac17dd4132b726"
ROW_SHA = "af873abda79b2a18492b1a696c1e41898ab286602ad4c1024b66b1812d0b82ee"


def reconcile(queue):
    with queue.transition() as (state, people, head):
        row = state["assignments"]["isaac"]
        raw = json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
        q.require(hashlib.sha256(raw).hexdigest() == ROW_SHA, "Unexpected Isaac dispatch")
        incident = queue.pin(INCIDENT)
        q.require(incident["sha256"] == INCIDENT_SHA, "Unexpected service or scheduler evidence")
        review = q.strict_json(queue.file(REVIEW))
        q.require(review["decision"] == "ready-spent-no-retry" and review["reviewer"] == "000006"
                  and UUID.fullmatch(review["scheduler_run"]) and review["scheduler_run"] != row["run"]
                  and review["incident"] == incident and review["adapter"] == queue.pin(SCRIPT),
                  "Require independent incident and adapter review")
        q.require(all(row[k] == people["isaac"][k] for k in ("profile", "prompt")), "Changed Isaac inputs")
        for folder, pattern in (("receipts", "isaac-*.json"), ("originals", "isaac.*")):
            q.require(not any(queue.file(BASE / folder).glob(pattern)), "Isaac output needs reconciliation")
        # Keep the identity occupied and budget timestamps in the stock accounting table.
        # No active worker owns a terminal attempt. Keep the complete original ownership record.
        state["assignments"]["isaac"] = dict(row, state="spent-no-original", worker=None,
                                              terminal_dispatch=row, incident=incident,
                                              independent_review=queue.pin(REVIEW), closed_from=head)
        queue.save(state)


if __name__ == "__main__":
    reconcile(PortraitQueue(Path(__file__).resolve().parents[1]))
