"""Build a private, offline review gallery from an exact S3 packet receipt."""
import argparse
import html
import os
from pathlib import Path
import re
import shutil
import tempfile

import recover_s3_version as recovery
from recover_s3_version import require


def plan(path, doc):
    match = recovery.COMPARISON.fullmatch(path)
    require(match and doc["scope"] == match[1], "Unexpected packet")
    people = doc["members"]
    ids = [row["person_id"] for row in people]
    require(len(ids) == len(set(ids)) == 8 and all(
        re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", p) for p in ids), "Invalid people")
    files = ["preview.png", "comparison.jpg"] + [p+"-key.png" for p in ids]
    require(len(doc["assets"]) == len(files), "Unexpected asset count")
    requests = {}
    for filename in files:
        stem, ext = filename.split(".")
        key = f"people/comparison-keys/numbers/{match[1]}/{stem}/v001/original.{ext}"
        recovery.select(path, doc, key)
        requests[filename] = key
    return requests


def build(commit, path):
    doc = recovery.pinned(commit, path)
    requests = plan(path, doc)
    home = Path.home().resolve()
    require(not any((d/".git").exists() for d in (home, *home.parents)), "Home inside Git")
    folder = Path(tempfile.mkdtemp(prefix="visual-review-", dir=home))
    try:
        for filename, key in requests.items():
            source = recovery.recover(commit, path, key)
            source.rename(folder/filename)
            source.parent.rmdir()
        page = ['<!doctype html><meta charset="utf-8">',
                """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">""",
                '<title>Numbers | Portrait review</title>',
                '<style>body{margin:3% auto;max-width:1080px;background:#faf6ed;color:#23384a;font:18px Georgia}img{width:100%}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}a{color:inherit}</style>',
                '<h1>Numbers · Portrait review</h1>',
                '<a href="comparison.jpg"><img src="preview.png" alt="Open full comparison"></a><main>']
        for row in doc["members"]:
            filename = row["person_id"]+"-key.png"
            label = html.escape(row["name"]+" · "+row["reference"])
            page.append(f'<a href="{filename}"><img src="{filename}" alt="{label}">{label}</a>')
        target = folder/"index.html"
        target.write_text("\n".join(page+["</main>"]), encoding="utf-8")
        return target
    except BaseException:
        shutil.rmtree(folder)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--profile", choices=["admin"], required=True)
    args = parser.parse_args()
    os.umask(0o077)
    print(build(args.commit, args.receipt))
