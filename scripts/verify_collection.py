#!/usr/bin/env python3
"""Verify preserved bytes, Genesis coverage, and offline gallery references. No visual review."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


PCE_SHA256 = "ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5"
EXPECTED_ACCEPTED = 195
EXPECTED_GENESIS_SCENES = 261


class VerificationError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise VerificationError(message)


def local_file(root, name, base=None):
    require(isinstance(name, str) and name, "Missing local filename")
    parts = urlsplit(name)
    require(not parts.scheme and not parts.netloc and not parts.path.startswith("/"), f"Nonlocal resource: {name}")
    path = ((base or root) / unquote(parts.path)).resolve()
    require(path.is_relative_to(root), f"Path escapes repository: {name}")
    require(path.is_file(), f"Missing referenced file: {path.relative_to(root)}")
    return path


def load(root, name):
    def pairs(items):
        data = {}
        for key, value in items:
            require(key not in data, f"Duplicate JSON key in {name}: {key}")
            data[key] = value
        return data
    data = json.loads(local_file(root, name).read_text(encoding="utf-8"), object_pairs_hook=pairs)
    require(isinstance(data, dict) and data.get("schema_version") == 1, f"Unsupported schema: {name}")
    return data


def verify_asset(root, record, paths):
    name = record.get("path")
    path = local_file(root, name)
    require(name.startswith("assets/"), f"Catalog asset must be under assets/: {name}")
    require(path not in paths, f"Duplicate catalog asset path: {name}")
    paths.add(path)
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    require(digest == record.get("sha256"), f"SHA-256 mismatch: {name}")
    require(type(record.get("bytes")) is int and len(data) == record["bytes"], f"Byte-count mismatch: {name}")
    return len(data)


def verify_genesis(root, scripture):
    verses = defaultdict(set)
    for match in re.finditer(r"^Ge (\d+):(\d+) ", scripture, flags=re.MULTILINE):
        chapter, verse = map(int, match.groups())
        require(verse not in verses[chapter], f"Duplicate PCE verse: Genesis {chapter}:{verse}")
        verses[chapter].add(verse)
    require(set(verses) == set(range(1, 51)), "PCE Genesis must contain chapters 1–50")
    for chapter, numbers in verses.items():
        require(numbers == set(range(1, max(numbers) + 1)), f"PCE Genesis {chapter} has noncontiguous verse numbering")
    scenes = load(root, "catalog/genesis-scene-plan.json").get("scenes", [])
    require(len(scenes) == EXPECTED_GENESIS_SCENES, f"Expected exactly {EXPECTED_GENESIS_SCENES} primary Genesis scenes")
    ids, coverage = set(), defaultdict(Counter)
    for scene in scenes:
        chapter, first, last = (scene.get(name) for name in ("chapter", "verse_start", "verse_end"))
        require(all(type(value) is int for value in (chapter, first, last)) and chapter in verses
                and 1 <= first <= last <= max(verses[chapter]), f"Invalid Genesis scene range: {scene.get('id')}")
        expected_id = f"genesis-{chapter:03d}-v{first:03d}-v{last:03d}"
        require(scene.get("id") == expected_id, f"Scene ID does not match its range: {scene.get('id')}")
        require(expected_id not in ids, f"Duplicate Genesis scene ID: {expected_id}")
        ids.add(expected_id)
        local_file(root, scene.get("source_path"))
        coverage[chapter].update(range(first, last + 1))
    for chapter, numbers in verses.items():
        actual = coverage[chapter]
        require(set(actual) == numbers, f"Genesis {chapter} scene plan has missing or extra verses")
        require(all(count == 1 for count in actual.values()), f"Genesis {chapter} scene plan overlaps")
    return {"primary_scenes": len(scenes), "chapters": len(verses), "verses_covered_once": sum(map(len, verses.values()))}


class OfflineHTML(HTMLParser):
    def __init__(self, root):
        super().__init__(convert_charrefs=True)
        self.root = root
        self.resources = set()
        self.links = set()
        self.ids = set()
        self.local_fragments = set()
        self.script_depth = 0
        self.style_depth = 0

    def resource(self, value, base=None):
        # Embedded data uses no network; all other resources must be real local files.
        if value.startswith("data:"):
            return
        path = local_file(self.root, value, base)
        self.resources.add(path)
        if path.suffix.lower() == ".css":
            self.css(path.read_text(encoding="utf-8"), path.parent)
        if path.suffix.lower() in {".js", ".mjs"}:
            self.javascript(path.read_text(encoding="utf-8"))

    def css(self, text, base=None):
        for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", text, flags=re.IGNORECASE):
            value = match.group(1).strip()
            if not value.startswith("#"):
                self.resource(value, base)
        for match in re.finditer(r"@import\s+['\"]([^'\"]+)['\"]", text, flags=re.IGNORECASE):
            self.resource(match.group(1), base)

    @staticmethod
    def javascript(text):
        require(not re.search(r"\b(?:fetch|importScripts|WebSocket|EventSource)\s*\(|\bXMLHttpRequest\b|\bnavigator\.sendBeacon\s*\(", text),
                "Gallery JavaScript contains a network-request API")
        require(not re.search(r"\bimport\s*(?:\(|[^;]*?\bfrom\s*)['\"](?:https?:)?//", text),
                "Gallery JavaScript imports a remote module")

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            require(attrs["id"] not in self.ids, f"Duplicate HTML ID: {attrs['id']}")
            self.ids.add(attrs["id"])
        if attrs.get("style"):
            self.css(attrs["style"])
        require(tag != "base", "Gallery must not redirect relative URLs with a base element")
        if tag in {"img", "script", "source", "audio", "video", "iframe", "embed", "input", "track"} and attrs.get("src"):
            self.resource(attrs["src"])
        if tag == "video" and attrs.get("poster"):
            self.resource(attrs["poster"])
        if tag == "object" and attrs.get("data"):
            self.resource(attrs["data"])
        if tag == "link" and attrs.get("href"):
            self.resource(attrs["href"])
        if attrs.get("srcset"):
            require("data:" not in attrs["srcset"], "Use a local file for srcset entries")
            for candidate in attrs["srcset"].split(","):
                self.resource(candidate.strip().split()[0])
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            require(False, "Gallery must not use automatic meta refresh")
        if tag == "a" and attrs.get("href"):
            href = attrs["href"]
            parts = urlsplit(href)
            if parts.scheme or parts.netloc:
                require(parts.scheme in {"http", "https", "mailto", "tel"}, f"Unsupported hyperlink scheme: {href}")
            elif parts.path:
                self.links.add(local_file(self.root, href))
            elif parts.fragment:
                self.local_fragments.add(unquote(parts.fragment))
        if tag == "script":
            self.script_depth += 1
        if tag == "style":
            self.style_depth += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self.script_depth = max(0, self.script_depth - 1)
        if tag == "style":
            self.style_depth = max(0, self.style_depth - 1)

    def handle_data(self, data):
        if self.script_depth:
            self.javascript(data)
        if self.style_depth:
            self.css(data)


def verify(root):
    accepted = load(root, "catalog/artworks.json").get("artworks", [])
    require(len(accepted) == EXPECTED_ACCEPTED, f"Expected exactly {EXPECTED_ACCEPTED} inherited accepted assets")
    ids, paths, total_bytes = set(), set(), 0
    for artwork in accepted:
        identity = artwork.get("id")
        require(isinstance(identity, str) and identity and identity not in ids, f"Duplicate or absent artwork ID: {identity}")
        ids.add(identity)
        require(artwork.get("status") == "accepted_inherited", f"Unexpected legacy acceptance status: {identity}")
        total_bytes += verify_asset(root, artwork, paths)
    candidates, candidate_bytes = [], 0
    if (root / "catalog" / "recovered-candidates.json").exists():
        candidates = load(root, "catalog/recovered-candidates.json").get("artifacts", [])
        candidate_ids = set()
        for candidate in candidates:
            # A scene may intentionally have an original and a viewing copy; scene_id is not an artifact ID.
            if candidate.get("id") is not None:
                require(candidate["id"] not in candidate_ids, f"Duplicate candidate artifact ID: {candidate['id']}")
                candidate_ids.add(candidate["id"])
            require(candidate.get("scene_id"), "Recovered candidate has no scene ID")
            require(candidate.get("do_not_regenerate") is True, "Recovered candidate lost its preservation flag")
            candidate_bytes += verify_asset(root, candidate, paths)
    pce = local_file(root, "source/data/TEXT-PCE.txt").read_bytes()
    require(hashlib.sha256(pce).hexdigest() == PCE_SHA256, "Immutable KJV PCE checksum mismatch")
    coverage = verify_genesis(root, pce.decode("cp1252"))
    gallery = OfflineHTML(root)
    gallery.feed(local_file(root, "index.html").read_text(encoding="utf-8"))
    gallery.close()
    require(gallery.local_fragments <= gallery.ids, "Gallery contains unresolved same-page anchors")
    require(any(path.is_relative_to(root / "docs") for path in gallery.links), "Gallery has no working internal documentation link")
    return {"valid": True, "accepted_assets_verified": len(accepted), "accepted_asset_bytes": total_bytes,
            "recovered_candidate_assets_verified": len(candidates), "candidate_asset_bytes": candidate_bytes,
            "pce_sha256": PCE_SHA256, "genesis_coverage": coverage,
            "gallery": {"local_resource_files": len(gallery.resources), "local_hyperlink_files": len(gallery.links),
                        "same_page_anchors": len(gallery.local_fragments), "remote_resource_requests": 0},
            "scope": "Byte identity, scene coverage, and static offline-resource validation; no visual acceptance or browser-runtime test inferred."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    arguments = parser.parse_args()
    try:
        print(json.dumps(verify(arguments.root.resolve()), indent=2))
        return 0
    except (VerificationError, OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
