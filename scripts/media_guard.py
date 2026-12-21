"""Reject new/changed media or binary Git blobs, without reading unchanged history."""
import argparse
import re
import subprocess
import sys
from pathlib import PurePosixPath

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


def inspect(paths):
    problems = []
    for path, mode, sha in paths:
        suffix = PurePosixPath(path.lower()).suffix
        if suffix in MEDIA:
            problems.append((path, "media/archive extension"))
            continue
        if mode not in (b"100644", b"100755"):
            problems.append((path, "not a regular text file"))
            continue
        if int(git("cat-file", "-s", sha)) > MAX_TEXT:
            problems.append((path, "text size ceiling exceeded"))
            continue
        data = git("cat-file", "blob", sha)
        try:
            value = data.decode("utf-8")
        except UnicodeDecodeError:
            problems.append((path, "non-UTF-8 blob"))
            continue
        if any(ord(c) < 32 and c not in "\t\r\n\f" for c in value):
            problems.append((path, "binary control byte"))
        elif data.startswith(LFS):
            problems.append((path, "Git LFS pointer"))
        elif DATA_MEDIA.search(value):
            problems.append((path, "inline media data URI"))
    return problems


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
    if require_marker and not (active_before or active_after):
        return []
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
    parser.add_argument("--index", action="store_true",
                        help="Check staged changes before commit (not unstaged data)")
    parser.add_argument("--if-active", action="store_true",
                        help="Audit commits only if permanent cutover marker exists")
    args = parser.parse_args()
    try:
        if args.index:
            if args.before or args.after or args.if_active:
                parser.error("--index is standalone")
            problems = [("index", p, r) for p, r in inspect(changes("--cached", "HEAD"))]
        else:
            if not args.before or not args.after:
                parser.error("Supply before and after, or --index")
            problems = audit(args.before, args.after, args.if_active)
    except (ValueError, subprocess.CalledProcessError) as exc:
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
