"""Resolve a historical version to its exact evidence without reading the artwork."""

import json

import guide_history as h
from guide_admission import check
from legacy_pose import frontal_text

RECOVERY = "art-direction/reference-recovery/reconciliation.json"
RECOVERY_SHA = "b56cc7f6e06791d8be4e23c79bd223c1d446072de4dab091230648b24cfbcfc6"
BILHAH = "production/portraits/reviews/bilhah-foreground-import.source.json"
# Early proposals for these two men were superseded before the recorded commissions.
UNUSED = {
    "seth": "1b1e7018d004a2d9bc3efb6a7b3ae9bbf879d371482e050baf1a4ab2ea078e04",
    "enos": "90e738a276fd55518fe3648910bec6432890d09bbf7ac892b53e5175a9074490",
}


def read_text(root, pin):
    path = root / pin["path"]
    check(
        path.is_relative_to(root) and ".." not in path.parts and not path.is_symlink(),
        "Unexpected path",
    )
    data = path.read_bytes()
    check(
        h.digest(data) == pin["sha256"] and pin.get("bytes", len(data)) == len(data),
        "Unexpected prompt evidence " + pin["path"],
    )
    return data.decode("utf-8")


def study(root, prefix):
    record = json.loads(read_text(root, {"path": RECOVERY, "sha256": RECOVERY_SHA}))
    studies = {}
    for batch in record["batches"]:
        for m in batch["members"]:
            raw = read_text(root, m["draft_prompt"])
            for image in (m, m.get("initial")):
                if image is None:
                    continue
                key = m["character_id"], image["sha256"]
                check(key not in studies, "Repeated early study")
                studies[key] = (image, raw, m["draft_prompt"]["path"], m["reference"])
    unused = []
    for pid, digest in UNUSED.items():
        path = (
            f"art-direction/reference-batches/genesis-early-family-02/prompts/{pid}.txt"
        )
        old = read_text(root, {"path": path, "sha256": digest})
        unused.append(
            {
                "source": path,
                "sha256": digest,
                "prompt": old,
                "frontal_prompt": frontal_text(old) + " " + prefix,
            }
        )
    return studies, unused


def resolve(root, source, rows, front):
    """Join attempts to actual versions, never by name or by purchase count."""
    versions = {r["id"]: r for r in rows if r["kind"] == "version"}
    studies, unused = study(root, front)
    evidence = {}
    for row in rows:
        kind = row["kind"]
        if kind not in ("assignment", "charge"):
            continue
        ref = None
        if kind == "assignment":
            path = row["prompt"]["path"]
            text = read_text(root, row["prompt"])
        else:
            path = row["source"]["path"]
            charge = source.checked(row["source"])
            text = charge["prompt"]
            ref = charge.get("reference")
            check(
                h.digest(text.encode()) == row["prompt_sha256"], "Changed charge text"
            )
        uid = row["version"]
        if uid is None:
            continue
        pid = row["person_id"]
        check(
            uid not in evidence and versions[uid]["person_id"] == pid,
            "Ambiguous version",
        )
        receipt = source.checked(versions[uid]["receipt"])
        if kind == "assignment" and pid == "bilhah":
            check(
                source.read(BILHAH)["reported_prompt"] == row["prompt"],
                "Changed Bilhah report",
            )
            kind = "reported"
        elif kind == "assignment":
            check(receipt["parameters"]["prompt"] == text, "Dispatch text mismatch")
            kind = "receipt"
        evidence[uid] = (kind, path, text, None, ref)

    for uid, version in versions.items():
        if uid in evidence:
            continue
        pid, pin = version["person_id"], version["original"]
        if pid == "isaac":
            report = source.checked(version["receipt"])
            prompt = report["reported_prompt"]
            evidence[uid] = (
                "reported",
                prompt["path"],
                read_text(root, prompt),
                None,
                report["reference"],
            )
            continue
        image, text, path, ref = studies.pop((pid, pin["sha256"]))
        check(
            image["path"] in pin["paths"] and image["bytes"] == pin["bytes"],
            "Changed family study",
        )
        evidence[uid] = ("draft", path, text, image.get("observation"), ref)
    check(
        not studies and evidence.keys() == versions.keys(),
        "Unmatched historical version",
    )
    prompt_dirs = [
        root / path
        for path in (
            "production/portraits/prompts",
            "art-direction/character-priority/prompts",
            "art-direction/reference-batches/genesis-early-family-02/prompts",
            "art-direction/reference-batches/noah-household-01/prompts",
        )
    ]
    files = {
        p.relative_to(root).as_posix()
        for folder in prompt_dirs
        for p in folder.glob("*.txt")
    }
    accounted = {path for kind, path, *_ in evidence.values() if kind != "charge"} | {
        x["source"] for x in unused
    }
    lineup = (
        "art-direction/reference-batches/noah-household-01/prompts/household-lineup.txt"
    )
    check(
        files == accounted | {lineup},
        "Audit new individual portrait files before continuing",
    )
    return evidence, unused


def legacy_description(text, stage, name):
    """Capture appearance as intended. Keep actual observations in a separate field."""
    subject = text.partition("Subject: ")[2] or text
    for framing in (
        "Paint one unlettered, vertical, three-quarter head-and-shoulders reference portrait.",
        "Paint one unlettered vertical head-and-shoulders reference portrait.",
    ):
        subject = subject.replace(framing, "")
    for sep in (
        "Use transparent watercolor",
        "Paint one unlettered",
        "A single unlettered",
        "Create a vertical",
        "Use traditional transparent watercolor",
    ):
        subject = subject.partition(sep)[0]
    subject = " ".join(subject.split())
    if len(subject) < 24:
        subject = f"{name} · {stage}"
    return subject
