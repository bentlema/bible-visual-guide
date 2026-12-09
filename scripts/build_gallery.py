#!/usr/bin/env python3
"""Build a deterministic offline gallery from accepted artwork and saved scene images."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote


BOOKS = ("Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|"
         "2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|"
         "Psalms|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|Jeremiah|Lamentations|"
         "Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|"
         "Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|"
         "2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|"
         "2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|"
         "2 Peter|1 John|2 John|3 John|Jude|Revelation").split("|")
CSS = """
:root{color-scheme:light;--paper:#f6f0e3;--card:#fffdf7;--ink:#243b38;--muted:#64685a;--line:#d9d1bd;--gold:#8b692e;--navy:#23384a}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,sans-serif}
a{color:inherit;text-underline-offset:.2em}button,input,select{font:inherit}button,select{cursor:pointer}
:focus-visible{outline:3px solid var(--gold);outline-offset:4px}header,main,footer{max-width:1440px;margin:auto;padding:2rem 3rem}
header{padding-top:4rem;border-bottom:1px solid var(--line)}.eyebrow{color:var(--gold);text-transform:uppercase;letter-spacing:.2em;font-size:.74rem;font-weight:700}
h1,h2,h3,summary .book-name{font-family:Georgia,'Times New Roman',serif;font-weight:400;color:var(--navy)}h1{font-size:clamp(2.8rem,6vw,5rem);line-height:1.07;margin:.5rem 0 1.2rem}
header p{max-width:730px}.intro{font-size:1.12rem;color:var(--muted)}.stats{font-size:.85rem;letter-spacing:.04em;color:var(--gold)}
.tools{display:flex;flex-wrap:wrap;align-items:end;gap:1rem;margin:0 0 .7rem}.field{display:grid;gap:.3rem;flex:1 1 240px}.field label{font-size:.8rem;font-weight:650}
input,select,button{border:1px solid var(--line);background:var(--card);border-radius:7px;color:var(--ink);padding:.65rem .8rem}button:hover{border-color:var(--gold)}
.actions{display:flex;flex-wrap:wrap;gap:.5rem}.result{font-size:.8rem;color:var(--muted);margin:0 0 2rem}.new-work{border:1px solid #b7bfad;border-radius:12px;padding:1.5rem;margin-bottom:2.5rem;background:#eef0e6}
.section-heading{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:.6rem}.section-heading h2{font-size:2rem;margin:0}.section-note{color:var(--muted);font-size:.85rem;margin:.4rem 0 1.2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:1.3rem;align-items:start}.art-card{background:var(--card);border:1px solid var(--line);border-radius:9px;overflow:hidden;min-width:0}
.image-link{display:block;background:#eee8da}.art-card img{width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;display:block}.card-copy{padding:1.1rem 1.2rem}.card-copy h3{font-size:1.35rem;line-height:1.3;margin:0 0 .4rem}
.passage{color:var(--gold);font-size:.8rem;font-weight:650;margin:0 0 .65rem}.caption{font-size:.88rem;color:var(--muted);margin:0}.review{display:inline-block;font-size:.73rem;padding:.2rem .5rem;border-radius:4px;background:#eee3cc;color:#674a17;margin-bottom:.6rem}
.pending-card{border:1px dashed #b7bfad;border-radius:8px;padding:1rem 1.2rem}.pending-card h3{font-size:1.15rem;margin:0}.pending-card p{font-size:.8rem;margin:.3rem 0 0;color:var(--muted)}
.book-section{margin:0 0 1rem;border-top:1px solid var(--line);padding-top:.2rem}.book-section summary{cursor:pointer;display:flex;align-items:baseline;gap:.8rem;padding:1rem 0;list-style:none}.book-section summary::-webkit-details-marker{display:none}
.book-section summary:before{content:'+';font-size:1.2rem;color:var(--gold);width:1rem}.book-section[open] summary:before{content:'−'}.book-name{font-size:1.7rem}.book-count{font-size:.78rem;color:var(--muted);margin-left:auto}.book-section>.grid{padding-bottom:1.5rem}
footer{font-size:.8rem;color:var(--muted);border-top:1px solid var(--line);padding-bottom:3rem}.empty{color:var(--muted);padding:2rem 0}[hidden]{display:none!important}
@media(min-width:1200px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:650px){header,main,footer{padding:1.4rem 1rem}header{padding-top:2.5rem}.new-work{padding:1rem}.book-name{font-size:1.4rem}.tools{gap:.7rem}}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}@media print{.tools,.result,.actions{display:none}.grid{display:block}.art-card{break-inside:avoid;margin-bottom:1rem}details>.grid{display:grid!important}header,main,footer{padding:1rem}}
"""
SCRIPT = """
const search=document.getElementById('search'), book=document.getElementById('book');
const cards=[...document.querySelectorAll('[data-search]')], sections=[...document.querySelectorAll('.book-section')];
function filter(){const q=search.value.trim().toLowerCase(), b=book.value; let count=0;
 cards.forEach(card=>{const show=(!q||card.dataset.search.includes(q))&&(!b||card.dataset.book===b);card.hidden=!show;if(show&&card.classList.contains('art-card'))count++;});
 sections.forEach(section=>{section.hidden=![...section.querySelectorAll('.art-card')].some(card=>!card.hidden);if((q||b)&&!section.hidden)section.open=true;});
 const fresh=document.getElementById('new-work');fresh.hidden=![...fresh.querySelectorAll('[data-search]')].some(card=>!card.hidden);
 document.getElementById('result').textContent=`${count} painting${count===1?'':'s'} shown`;
 document.getElementById('empty').hidden=count>0||!fresh.hidden;
}
search.addEventListener('input',filter);book.addEventListener('change',filter);
document.getElementById('clear').addEventListener('click',()=>{search.value='';book.value='';filter();});
document.getElementById('expand').addEventListener('click',()=>sections.forEach(s=>{if(!s.hidden)s.open=true;}));
document.getElementById('collapse').addEventListener('click',()=>sections.forEach(s=>s.open=false));
filter();
"""


def esc(value):
    return html.escape(str(value or ""), quote=True)


def local_path(root, value, *, existing=True):
    path = Path(str(value))
    if not value or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe repository path: {value!r}")
    resolved = (root / path).resolve(strict=existing)
    if not resolved.is_relative_to(root):
        raise ValueError(f"Path leaves repository: {value!r}")
    return resolved


def local_url(root, output, value):
    path = local_path(root, value, existing=False)
    return quote(Path(os.path.relpath(path, output.parent)).as_posix(), safe="/")


def image_url(root, output, item):
    path = local_path(root, item["path"])
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif"} or not path.is_file():
        raise ValueError(f"Not a supported image file: {item['path']}")
    expected = item.get("sha256")
    if not isinstance(expected, str) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Image checksum mismatch: {item['path']}")
    return local_url(root, output, item["path"])


def card(root, output, item, review_label=""):
    title, passage = item.get("title", item["id"]), item.get("passage", "")
    search = " ".join(str(item.get(key) or "") for key in ("book", "title", "passage", "caption")).lower()
    label = f'<span class="review">{esc(review_label)}</span>' if review_label else ""
    url = image_url(root, output, item)
    return (f'<article class="art-card" data-book="{esc(item.get("book"))}" data-search="{esc(search)}">'
            f'<a class="image-link" href="{esc(url)}" aria-label="{esc("Open painting: " + title)}">'
            f'<img src="{esc(url)}" alt="{esc(item.get("alt_text") or title)}" loading="lazy" decoding="async"></a>'
            f'<div class="card-copy">{label}<h3>{esc(title)}</h3><p class="passage">{esc(passage)}</p>'
            f'<p class="caption">{esc(item.get("caption"))}</p></div></article>')


def build(root, output):
    catalog = json.loads((root / "catalog/artworks.json").read_text(encoding="utf-8"))
    queue = json.loads((root / "production/queue.json").read_text(encoding="utf-8"))
    inherited = [item for item in catalog["artworks"] if item.get("status") in {"accepted_inherited", "accepted"}]
    ids = [item["id"] for item in inherited]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate accepted artwork IDs")
    new_cards, pending, saved = [], [], 0
    allowed = set(queue.get("control", {}).get("allowed_scene_ids", []))
    scenes = sorted(queue.get("scenes", []), key=lambda s: (s.get("priority", 999), s["id"]))
    for scene in scenes:
        status, artifacts = scene.get("status"), scene.get("artifacts", [])
        if status in {"accepted", "generated", "needs_revision"}:
            if not artifacts:
                raise ValueError(f"Saved scene has no image: {scene['id']}")
            artifact = artifacts[-1]
            review = scene.get("review") or {}
            if status == "accepted" and not (review.get("decision") == "accept" and
                    review.get("pixels_inspected") is True and review.get("image_sha256") == artifact.get("sha256")):
                raise ValueError(f"Accepted scene lacks matching visual review: {scene['id']}")
            label = {"accepted": "", "generated": "Awaiting visual review", "needs_revision": "Revision requested"}[status]
            new_cards.append(card(root, output, {**scene, **artifact}, label))
            saved += 1
        elif scene["id"] in allowed:
            search = f'{scene.get("book", "")} {scene.get("title", "")} {scene.get("passage", "")}'.lower()
            pending.append(f'<article class="pending-card" data-book="{esc(scene.get("book"))}" data-search="{esc(search)}">'
                           f'<h3>{esc(scene.get("title"))}</h3><p>{esc(scene.get("passage"))} · Awaiting illustration</p></article>')
    books = [book for book in BOOKS if any(item.get("book") == book for item in inherited)]
    unknown = sorted({item.get("book", "") for item in inherited} - set(BOOKS))
    if unknown:
        raise ValueError(f"Unknown books in accepted catalog: {unknown}")
    sections = []
    for book in books:
        items = [item for item in inherited if item.get("book") == book]
        items.sort(key=lambda item: (int(item.get("chapter") or 0), item["id"]))
        content = "\n".join(card(root, output, item) for item in items)
        opened = " open" if book == "Genesis" else ""
        sections.append(f'<details class="book-section"{opened}><summary><span class="book-name">{esc(book)}</span>'
                        f'<span class="book-count">{len(items)} painting{"s" if len(items) != 1 else ""}</span></summary>'
                        f'<div class="grid">{content}</div></details>')
    options = "".join(f'<option value="{esc(book)}">{esc(book)}</option>' for book in books)
    note = "New illustrations from Genesis 5, alongside the established collection."
    if not saved:
        note = "Three passages from Genesis 5 are prepared for illustration. Their paintings will appear here as they are saved."
    count = len(inherited) + saved
    docs = esc(local_url(root, output, "docs/AUTOMATION.md"))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="An offline collection of Scripture-grounded watercolor paintings for the KJV Bible.">
<title>Visual Bible Guide</title><style>{CSS}</style></head><body>
<header><p class="eyebrow">The Visual Bible</p><h1>Scripture in watercolor.</h1>
<p class="intro">Explore the people, places, and passages of the Bible through paintings in watercolor and engraved pen detail. Read each image alongside its Scripture reference.</p>
<p class="stats">{count} paintings · {len(books)} books · KJV passages</p></header>
<main><div class="tools"><div class="field"><label for="search">Find a passage or painting</label><input id="search" type="search" placeholder="Try Genesis, Enoch, or the wilderness"></div>
<div class="field"><label for="book">Book</label><select id="book"><option value="">All books</option>{options}</select></div>
<div class="actions"><button id="clear" type="button">Clear</button><button id="expand" type="button">Open books</button><button id="collapse" type="button">Close books</button></div></div>
<p id="result" class="result" aria-live="polite">{count} paintings</p>
<section id="new-work" class="new-work" aria-labelledby="new-heading"><div class="section-heading"><h2 id="new-heading">New paintings</h2><span class="eyebrow">Genesis 5</span></div>
<p class="section-note">{note}</p><div class="grid">{"".join(new_cards + pending)}</div></section>
<section aria-label="Paintings by Bible book">{"".join(sections)}</section><p id="empty" class="empty" hidden>No paintings match this search.</p>
<noscript><p>All paintings remain available below the book headings. Search and filter controls require JavaScript.</p></noscript></main>
<footer><p>These paintings are artistic interpretations. Appearance, setting, and other unstated details should not be treated as historical certainty. The established collection retains its prior acceptance; new candidates are labeled until reviewed.</p>
<p>All images and controls work offline. Select a painting to open its saved image. <a href="{docs}">Project workflow and production notes</a>.</p></footer>
<script>{SCRIPT}</script></body></html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", default="index.html", help="Output path relative to the repository root")
    parser.add_argument("--check", action="store_true", help="Fail if the existing gallery differs from current sources")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        output = local_path(root, args.output, existing=False)
        rendered = build(root, output)
        if args.check:
            if not output.is_file() or output.read_text(encoding="utf-8") != rendered:
                raise ValueError("Gallery is missing or stale; rebuild it from current sources")
            print(f"Gallery is current: {output}")
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered, encoding="utf-8")
            print(f"Built gallery: {output}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Gallery error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
