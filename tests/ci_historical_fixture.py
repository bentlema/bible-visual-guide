"""Exercise legacy readers against a disposable CI fixture. No AWS or publishing."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

# Run with -I so scripts/queue.py cannot shadow the standard library.
sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
from media_guard import MARKER, MEDIA
from restore_historical_gallery import CATALOG, SOURCE, ThreadPoolExecutor, plan, require

RECEIPTS = "4b458714bdddceaa1847b5c3b45dcd0b5a696b40"


def git(*args, cwd=None, data=None):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=cwd, input=data)


def tree(ref):
    files = {}
    for row in git("ls-tree", "-rz", ref).split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, kind, oid = meta.split()
        require(mode in (b"100644", b"100755") and kind == b"blob", "Nonregular tree entry")
        files[path.decode()] = (mode, oid)
    return files


def check_inventory(candidate, source, names):
    present = names.intersection(candidate)
    require(present == names or (not present and MARKER in candidate),
            "Unexpected partial or premature retirement")
    require(all(candidate[p] == source[p] for p in present), "Historical file changed")
    require(all(p in names or Path(p).suffix.lower() not in MEDIA for p in candidate),
            "Uncatalogued media")
    return present


@contextmanager
def clean_candidate(parent, head, present):
    # No initial checkout. Remove only historical entries in this temporary
    # worktree's own index before materializing the candidate text.
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        root = Path(tmp) / "candidate"
        git("worktree", "add", "--quiet", "--detach", "--no-checkout", str(root), head)
        try:
            git("read-tree", "HEAD", cwd=root)
            if present:
                paths = b"".join(p.encode() + b"\0" for p in sorted(present))
                git("update-index", "--force-remove", "-z", "--stdin", cwd=root, data=paths)
            git("checkout-index", "--all", cwd=root)
            yield root
        finally:
            git("worktree", "remove", "--force", str(root))


def hydrate(root, source, tasks):
    with subprocess.Popen(["git", "--no-replace-objects", "cat-file", "--batch"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        for entry, names in tasks:
            oid = source[names[0]][1]
            require(all(source[p][1] == oid for p in names), "Alias mismatch")
            proc.stdin.write(oid + b"\n")
            proc.stdin.flush()
            actual, kind, size = proc.stdout.readline().split()
            require(actual == oid and kind == b"blob" and int(size) == entry["bytes"],
                    "Unexpected historical object")
            data = proc.stdout.read(int(size))
            require(proc.stdout.read(1) == b"\n" and len(data) == int(size)
                    and hashlib.sha256(data).hexdigest() == entry["sha256"], "Fixture hash mismatch")
            for name in names:
                path = root / name
                require(path.resolve() == path and root in path.parents, "Unsafe fixture path")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as dest:
                    dest.write(data)
        proc.stdin.close()
        require(proc.wait() == 0, "Historical read failed")


def main():
    require(os.environ.get("GITHUB_ACTIONS") == "true"
            and os.environ.get("GITHUB_REPOSITORY") == "bentlema/bible-visual-guide"
            and os.environ.get("GITHUB_EVENT_NAME") in {"push", "pull_request", "workflow_dispatch"}
            and not any(k.startswith("AWS_") or k in {"GH_TOKEN", "GITHUB_TOKEN",
                                                       "ACTIONS_ID_TOKEN_REQUEST_TOKEN"}
                        for k in os.environ), "Read-only guide CI only")
    tmp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    head = git("rev-parse", "HEAD").decode().strip()
    require(Path.cwd() == Path(os.environ["GITHUB_WORKSPACE"]).resolve()
            and not tmp.is_relative_to(Path.cwd()) and head == os.environ["GITHUB_SHA"],
            "Unexpected checkout or scratch directory")
    git("merge-base", "--is-ancestor", RECEIPTS, head)
    require(git("rev-parse", "HEAD:docs/asset-layout.json").decode().strip() == CATALOG
            and git("rev-parse", "HEAD:publication/migration") ==
            git("rev-parse", RECEIPTS + ":publication/migration"), "Historical records changed")
    # Validate the same 16 immutable S3 manifests as owner recovery, entirely offline.
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = plan(RECEIPTS, pool)
    source, candidate = tree(SOURCE), tree(head)
    names = {path for _, paths in tasks for path in paths}
    present = check_inventory(candidate, source, names)
    with clean_candidate(tmp, head, present) as root:
        require(not any((root / name).exists() for name in names), "Fixture was not empty")
        if not present:
            # Test the actual text-only entry point before exercising the old reader.
            page = (root / "index.html").read_text(encoding="utf-8")
            require('href="docs/S3-ACCESS.md"' in page and "<img" not in page.lower()
                    and (root / "docs/S3-ACCESS.md").is_file(), "Invalid recovery instructions")
            # Same pinned index the private restore exports. Only the temporary
            # checkout receives it. The legacy builder still has to match it.
            (root / "index.html").write_bytes(git("cat-file", "blob", SOURCE + ":index.html"))
        hydrate(root, source, tasks)
        print("Verified historical test fixture", len(tasks), "objects and", len(names), "paths", flush=True)
        # Before activation the full suite still runs on the actual checkout.
        for pattern in (["test*.py"] if MARKER in candidate else
                        ["test_isaac_owner_recovery.py", "test_new_book_portraits.py"]):
            subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests",
                            "-p", pattern, "-v"], cwd=root, check=True)
        for cmd in (["scripts/queue.py", "validate"], ["scripts/build_gallery.py", "--check"],
                    ["scripts/verify_collection.py"]):
            subprocess.run([sys.executable, "-B", *cmd], cwd=root, check=True)


if __name__ == "__main__":
    main()
