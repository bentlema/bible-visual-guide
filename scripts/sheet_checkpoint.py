"""Private review outputs. No network, credentials, signed tickets or originals."""
from pathlib import Path
import hashlib
import json
import os
import re
import sys
import zipfile


def require(ok):
    if not ok:
        raise ValueError("Checkpoint mismatch. Reconcile without replay.")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def private(path):
    path = Path(path).resolve()
    require(all(not (p / ".git").exists() for p in (path, *path.parents)))
    return path


def expected(plan):
    packet = json.loads(plan)
    scope = packet["packet_id"]
    require(re.fullmatch(r"[0-9]{8}-[a-z0-9]+-[a-z0-9-]+", scope))
    book = scope.split("-")[1]
    people = [x["person_id"] for x in packet["members"]]
    require(len(set(people)) == len(people) == 8)
    result = {}
    for stem, item in zip([p + "-key" for p in people] + ["comparison", "preview"],
                          packet["assets"], strict=True):
        require(re.fullmatch("[a-z0-9-]+", stem))
        ext = "jpg" if stem == "comparison" else "png"
        require(item["key"] == f"people/comparison-keys/{book}/{scope}/{stem}/v001/original.{ext}")
        require(0 < item["size"] <= 20 * 1024 * 1024)
        result[stem + "." + ext] = item
    return result


def validate(data, item):
    require(len(data) == item["size"] and digest(data) == item["sha256"])


def save(plan, folder, archive):
    folder, archive = private(folder), private(archive)
    files = expected(plan)
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_STORED) as out:
        out.writestr("asset-plan.json", plan)
        for name, item in files.items():
            require(not (folder / name).is_symlink())
            data = (folder / name).read_bytes()
            validate(data, item)
            out.writestr(name, data)
    return digest(archive.read_bytes())


def restore(plan, archive, target, sha):
    archive, target = private(archive), private(target)
    files = expected(plan)
    require(archive.stat().st_size <= 210 * 1024 * 1024 and digest(archive.read_bytes()) == sha)
    with zipfile.ZipFile(archive) as z:
        require(z.namelist() == ["asset-plan.json", *files])
        require(z.getinfo("asset-plan.json").file_size == len(plan))
        require(z.read("asset-plan.json") == plan)
        for name, item in files.items():
            require(z.getinfo(name).file_size == item["size"])
            validate(z.read(name), item)
        target.mkdir(mode=0o700)
        for name in files:
            with (target / name).open("xb") as f:
                f.write(z.read(name))


def next_slot(plan, issued, verified, verify):
    """Inputs must be authenticated and reconciled in plan order by the caller."""
    items = list(expected(plan).values())
    require(len(issued) == len(verified) <= 10)
    seen, versions = set(), set()
    for item, request, evidence in zip(items[:len(issued)], issued, verified, strict=True):
        vr, safe = verify(evidence)
        require(vr["request"] == request and safe == evidence)
        require(request["source_sha256"] == digest(plan))
        require(request["asset"]["packet_id"] == json.loads(plan)["packet_id"])
        require(evidence["version_id"] not in versions)
        versions.add(evidence["version_id"])
        uid = request["request_id"]
        require(uid not in seen and evidence["request_id"] == uid)
        seen.add(uid)
        require(request["asset"]["asset_id"] == item["key"].split("/")[-3])
        require(evidence["key"] == item["key"] and evidence["status"] == "verified")
        require(evidence["sha256"] == request["sha256"] == item["sha256"])
        require(evidence["bytes"] == request["size"] == item["size"])
        require(evidence["version_id"] and evidence["version_id"] != "null")
    return None if len(issued) == 10 else items[len(issued)]["key"].split("/")[-3]


if __name__ == "__main__":
    os.umask(0o077)
    mode, path, *args = sys.argv[1:]
    raw = Path(path).read_bytes()
    if mode == "save":
        print(save(raw, *args))
    elif mode == "restore":
        restore(raw, *args)
        print("Verified all ten private review outputs")
    elif mode == "next":
        requests, results = [json.loads(Path(p).read_bytes()) for p in args]
        from series_producer import verified_request
        print(next_slot(raw, requests, results, verified_request) or "finalize")
    else:
        raise SystemExit("Expected save, restore or next")
