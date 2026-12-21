"""Reject new/changed media or binary Git blobs, without reading unchanged history."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

MEDIA = frozenset("""
.png .jpg .jpeg .jfif .gif .webp .avif .heic .heif .tif .tiff .bmp .ico
.svg .svgz .eps .psd .xcf .raw .dng .pdf .mp4 .mov .mkv .webm .avi
.m4v .mpeg .mpg .mp3 .wav .flac .ogg .opus .aac .m4a .zip .7z .tar .gz
""".split())
MARKER = "publication/off-git-media-required"
MAX_TEXT = 16 * 1024 * 1024
LFS = b"version https://git-lfs.github.com/spec/v1"
DATA_MEDIA = re.compile(r"data:(?:image|audio|video)/[^,;\s]+(?:;[^,\s]*)?,", re.I)


def git(*args):
    return subprocess.check_output(["git", *args])


def has_marker(ref):
    result = subprocess.run(["git", "cat-file", "-e", f"{ref}:{MARKER}"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return result.returncode == 0


def changes(*args):
    """Raw -z records have one metadata field and one uninterpreted path."""
    fields = git("diff", "--raw", "--no-abbrev", "--no-renames",
                 "--diff-filter=AMT", "-z", *args).split(b"\0")
    if fields[-1] != b"" or (len(fields) - 1) % 2:
        raise ValueError("Invalid raw Git diff")
    for i in range(0, len(fields) - 1, 2):
        meta, raw_path = fields[i:i + 2]
        oldmode, newmode, oldsha, newsha, status = meta.split()
        path = raw_path.decode("utf-8", errors="surrogateescape")
        yield path, newmode, newsha.decode("ascii")


def problem(path, mode, data):
    if PurePosixPath(path.lower()).suffix in MEDIA:
        return "media/archive extension"
    if mode not in (b"100644", b"100755"):
        return "not a regular text file"
    if len(data) > MAX_TEXT:
        return "text size ceiling exceeded"
    try:
        value = data.decode("utf-8")
    except UnicodeDecodeError:
        return "non-UTF-8 blob"
    if any(ord(c) < 32 and c not in "\t\r\n\f" for c in value):
        return "binary control byte"
    if data.startswith(LFS):
        return "Git LFS pointer"
    if DATA_MEDIA.search(value):
        return "inline media data URI"
    return None


def inspect(paths):
    problems = []
    for path, mode, sha in paths:
        why = problem(path, mode, b"")
        if not why:
            if int(git("cat-file", "-s", sha)) > MAX_TEXT:
                why = "text size ceiling exceeded"
            else:
                why = problem(path, mode, git("cat-file", "blob", sha))
        if why:
            problems.append((path, why))
    return problems


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("Duplicate JSON field")
        result[k] = v
    return result


def invalid_number(_):
    raise ValueError("Non-finite number")


def check_proposal(raw):
    """Validate the exact inline tree entries before uploading anything to GitHub."""
    if not 0 < len(raw) <= MAX_TEXT:
        raise ValueError("Invalid proposal size")
    entries = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid_number)
    if type(entries) is not list or not 1 <= len(entries) <= 256:
        raise ValueError("Expected a bounded array of inline Git tree entries")
    paths = set()
    for item in entries:
        if (type(item) is not dict or set(item) != {"path", "mode", "type", "content"}
                or item["mode"] != "100644" or item["type"] != "blob"
                or not isinstance(item["content"], str)):
            raise ValueError("Expected only regular inline text entries")
        path, value = item["path"], item["content"]
        if (not isinstance(path, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", path)
                or any(part in (".", "..", ".git", ".github") for part in path.lower().split("/"))
                or path.lower() in paths or PurePosixPath(path).suffix not in {".json", ".md", ".txt"}):
            raise ValueError("Disallowed metadata path or duplicate")
        paths.add(path.lower())
        why = problem(path, b"100644", value.encode("utf-8"))
        if why:
            raise ValueError(why)
        if path.endswith(".json"):
            decoded = json.loads(value, object_pairs_hook=unique, parse_constant=invalid_number)
            # Inspect decoded JSON strings too, including escaped data-URI syntax.
            value = json.dumps(decoded, ensure_ascii=False)
            value.encode("utf-8")
        if (DATA_MEDIA.search(value) or re.search(r"(?:x-amz-(?:signature|security-token|credential)=|"
                r"-----BEGIN [A-Z ]*PRIVATE KEY-----|[A-Za-z0-9+/_-]{512,}={0,2})", value, re.I)):
            raise ValueError("Possible bearer material or embedded payload")
    return entries


def audit(before, after, require_marker=False):
    # Both endpoints must exist; never treat a force push, missing parent or
    # zero SHA as an empty diff.
    before = git("rev-parse", "--verify", before + "^{commit}").decode().strip()
    after = git("rev-parse", "--verify", after + "^{commit}").decode().strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", before, after], check=True)
    active_before = has_marker(before)
    active_after = has_marker(after)
    if active_before and not active_after:
        raise ValueError("Permanent media boundary marker removed")
    if not active_before and not active_after:
        if git("rev-list", "--full-history", f"{before}..{after}", "--", MARKER):
            raise ValueError("Transient marker change")
        if require_marker:
            return []
    if active_before and git("log", "--full-history", "-m", "--format=%H", "--no-renames",
                             "--diff-filter=D", f"{before}..{after}", "--", MARKER):
        raise ValueError("Permanent media boundary marker removed in history")
    problems = []
    # Inspect every introduced commit against its first parent, not just the
    # net diff. An add followed by delete or a media-bearing merged branch fails.
    for commit in git("rev-list", "--reverse", f"{before}..{after}").decode().splitlines():
        parents = git("rev-list", "--parents", "-n", "1", commit).decode().split()[1:]
        if not parents:
            raise ValueError("Unexpected root commit in introduced range")
        for path, reason in inspect(changes(parents[0], commit)):
            problems.append((commit, path, reason))
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", nargs="?")
    parser.add_argument("after", nargs="?")
    parser.add_argument("--proposal", type=Path,
                        help="Check an inline metadata tree before creating Git objects")
    parser.add_argument("--index", action="store_true",
                        help="Check staged changes before commit (not unstaged data)")
    parser.add_argument("--if-active", action="store_true",
                        help="Audit commits only if permanent cutover marker exists")
    args = parser.parse_args()
    try:
        if args.proposal:
            if args.before or args.after or args.if_active or args.index:
                parser.error("--proposal is standalone")
            with args.proposal.open("rb") as stream:
                raw = stream.read(MAX_TEXT + 1)
            entries = check_proposal(raw)
            print("Checked inline metadata entries", len(entries), "SHA-256", hashlib.sha256(raw).hexdigest())
            return 0
        if args.index:
            if args.before or args.after or args.if_active:
                parser.error("--index is standalone")
            problems = [("index", p, r) for p, r in inspect(changes("--cached", "HEAD"))]
        else:
            if not args.before or not args.after:
                parser.error("Supply before and after, or --index")
            problems = audit(args.before, args.after, args.if_active)
    except (OSError, ValueError, RecursionError, subprocess.CalledProcessError) as exc:
        print(f"Media guard failed closed: {exc}", file=sys.stderr)
        return 1
    for commit, path, reason in problems:
        print(f"REJECT {commit} {path!r}: {reason}", file=sys.stderr)
    if problems:
        return 1
    print("Media guard passed (unchanged historical files excluded)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
