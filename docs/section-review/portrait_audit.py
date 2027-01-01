"""Run beside coverage.py with the same three private inputs. Print aggregate counts only."""
import json
import re
import sys
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location("section_review", Path(__file__).with_name("coverage.py"))
review = module_from_spec(spec)
spec.loader.exec_module(review)
HERE = review.HERE
approved_people = review.approved_people
audit = review.audit
require = review.require


def offscreen_review(register, selected, books):
    """Report inventory drift without adding cast or changing approval state."""
    cast = {key for scenes in books.values() for scene in scenes for key in scene[4]}
    tracked = set()
    for item in register:
        key = item["id"]
        require(key and key not in tracked, "invalid or repeated offscreen ID")
        tracked.add(key)
        require(item["treatment"].strip() and item["anchors"], "missing offscreen decision")
        for anchor in item["anchors"]:
            book, ref = anchor.rsplit(" ", 1)
            chapter, verse = map(int, ref.split(":"))
            require(sum(scene[0] == chapter and scene[1] <= verse <= scene[2]
                        for scene in books.get(book, [])) == 1, "unmatched offscreen anchor")
    outside = selected - cast
    return dict(outside_cast=len(outside), documented=len(outside & tracked),
                unreviewed=len(outside - tracked), now_cast=len(tracked & cast),
                no_longer_selected=len(tracked - selected))


def conditional_cast(guidance, books, stages):
    """An unrelated age study cannot substitute for an identity decision."""
    identities = {row["id"] for row in guidance if row["treatment"] == "Identity review"}
    seen = set()
    sections = appearances = 0
    for book, scenes in books.items():
        for chapter, first, last, _, people, _ in scenes:
            affected = identities.intersection(people)
            if not affected:
                continue
            labels = stages[book].get(f"{chapter}:{first}-{last}", {})
            require(all("identity-review" in labels.get(key, []) for key in affected),
                    "conditional portrait lacks identity hold")
            seen.update(affected)
            sections += 1
            appearances += len(affected)
    return dict(in_cast=len(seen), outside_cast=len(identities - seen),
                sections=sections, appearances=appearances)


def check_stages(books, stages, studies):
    known = {(item["id"], item["stage"]) for item in studies}
    require(set(books) == set(stages), "stage book mismatch")
    sections = people = labels = 0
    for book, scenes in books.items():
        expected = {f"{c}:{a}-{b}": set(held) for c, a, b, _, _, held in scenes if held}
        require(set(stages[book]) == set(expected), "stage range mismatch")
        sections += len(expected)
        for ref, entries in stages[book].items():
            require(set(entries) == expected[ref], "stage cast mismatch")
            people += len(entries)
            for person, names in entries.items():
                require(isinstance(names, list) and names and len(names) == len(set(names))
                        and all((person, name) in known for name in names), "invalid study")
                labels += len(names)
    return {"sections": sections, "appearances": people, "labels": labels}


def summarize(rows, questions, studies, selected, books):
    roster = {r["id"] for r in rows}
    require(len(roster) == len(rows), "duplicate roster ID")
    require(selected <= roster, "selected ID outside roster")
    intake = {q["id"] for q in questions}
    require(len(intake) == len(questions), "duplicate question ID")
    prompts = [r["frontal"]["prompt_sha256"] for r in rows if r.get("frontal")]
    missing = {r["id"] for r in rows if not r.get("frontal")}
    referenced = {q for study in studies for q in study.get("reconciles", [])}
    proposals = {study["id"] for study in studies}
    cast, holds = Counter(), Counter()
    blocked = Counter()
    single = Counter()
    by_book = {}
    for title, scenes in books.items():
        counts = Counter(matched=0, held=0, unassigned=0)
        for _, _, _, _, people, pending in scenes:
            people, pending = set(people), set(pending)
            require(pending <= people, "study outside cast")
            require(people <= roster | proposals, "unregistered cast")
            require(people - roster <= pending, "unheld proposal")
            cast.update(people)
            holds.update(pending)
            needs = people - selected | pending
            if not people:
                counts["unassigned"] += 1
            elif not needs:
                counts["matched"] += 1
            else:
                counts["held"] += 1
                if needs & missing:
                    blocked["includes_missing_prompt"] += 1
                if len(needs) == 1:
                    blocked["one_outstanding_identity"] += 1
                    if not pending and not needs & missing:
                        blocked["one_existing_prompt_no_study"] += 1
                        single.update(needs)
        require(sum(counts.values()) == len(scenes), "book section count mismatch")
        by_book[title] = dict(counts)
        blocked.update(counts)
    return {
        "sections_by_book": by_book,
        "roster": len(roster), "checked_prompts": len(prompts),
        "distinct_prompt_digests": len(set(prompts)),
        "missing_prompts": len(missing), "missing_in_cast": len(missing & cast.keys()),
        "missing_with_study": len(missing & proposals),
        "selected": len(selected), "selected_in_cast": len(selected & cast.keys()),
        "roster_in_cast": len(roster & cast.keys()),
        "roster_without_cast_token": len(roster - cast.keys()),
        "proposed_ids_in_cast_outside_roster": len(cast.keys() - roster),
        "unique_pending_study_ids_in_cast": len(holds),
        "questions": len(intake), "questions_with_study_reference": len(intake & referenced),
        "questions_without_study_reference": len(intake - referenced),
        "sections": dict(blocked),
        "unique_single_prompt_candidates": len(single),
        "top_five_section_counts": sorted(single.values(), reverse=True)[:5],
    }


def check_routes(questions, studies, register):
    intake = {item["id"]: item["anchors"] for item in questions}
    links = {key for study in studies for key in study.get("reconciles", [])}
    require(links <= intake.keys(), "unknown study question")
    require(len(register) == len(intake) == len(questions) and
            {item["id"] for item in register} == intake.keys(), "question register mismatch")
    routes = Counter()
    for item in register:
        key, route = item["id"], item["route"]
        require(route in {"study", "group", "collective_or_place", "lineage", "identity",
                          "vision_or_symbol", "role_only", "subscription"}, "unknown route")
        require((key in links) == (route == "study"), "study route mismatch")
        require(item["anchor"] in intake[key], "question anchor mismatch")
        routes[route] += 1
    return dict(routes)


def reviewed_rows(rows, changes, books):
    """Project reviewed canon lookups without editing registry evidence or decisions."""
    require(changes.keys() <= {row["id"] for row in rows}, "unknown lookup identity")
    result = []
    for row in rows:
        patch = changes.get(row["id"])
        if patch is None:
            result.append(row)
            continue
        remove, add = set(patch["remove"]), set(patch["add"])
        require(not remove & add, "conflicting lookup corrections")
        for ref in remove | add:
            book, address = ref.rsplit(" ", 1)
            ch, verse = map(int, address.split(":"))
            require(any(c == ch and lo <= verse <= hi for c, lo, hi, *_ in books.get(book, ())),
                    "unknown lookup verse")
        anchors = (set(row.get("anchors", [])) - remove) | add
        result.append(dict(row, anchors=sorted(anchors)))
    return result


def review_candidates(rows, selected, books, matched_sections=None):
    """Count reference overlaps only. Mentions never assign a cast."""
    index = {}
    for row in rows:
        for field in ("anchors", "registry_anchors"):
            for ref in row.get(field, []):
                index.setdefault(ref, set()).add(row["id"])
    counts = Counter()
    for book, scenes in books.items():
        for chapter, start, end, _, people, _ in scenes:
            if people:
                continue
            found = set()
            for verse in range(start, end + 1):
                found.update(index.get(f"{book} {chapter}:{verse}", ()))
            if found and matched_sections is not None:
                matched_sections.add(f"{book} {chapter}:{start}-{end}")
            if not found:
                counts["no_reference"] += 1
            elif found <= selected:
                counts["all_selected"] += 1
            elif found & selected:
                counts["some_selected"] += 1
            else:
                counts["none_selected"] += 1
    return dict(counts)


def check_findings(register, pce):
    verses = {tuple(line.split(" ", 2)[:2])
              for line in pce.read_bytes().decode("cp1252").splitlines() if line.strip()}
    seen = set()
    for item in register:
        key = item["id"]
        require(key.startswith("question/") and key not in seen, "invalid question ID")
        seen.add(key)
        finding = item.get("finding")
        require(isinstance(finding, str) and finding.strip(), "missing finding")
        book, location = item["anchor"].rsplit(" ", 1)
        require((review.CODES.get(book), location) in verses, item["anchor"])
    return len(seen)


def check_guidance(register, rows, studies, books, pce):
    """Separate presentation choices from actual production prompt availability."""
    verses = {}
    for line in pce.read_bytes().decode("cp1252").splitlines():
        if line.strip():
            code, loc, body = line.split(" ", 2)
            verses[code, loc] = body
    roster = {r["id"] for r in rows}
    missing = {r["id"] for r in rows if not r.get("frontal")}
    identities = {s["id"]: s for s in studies if s["stage"] == "identity-review"}
    cast = {key for scenes in books.values() for scene in scenes for key in scene[4]}
    seen = set()
    counts = Counter()
    for item in register:
        key = item["id"]
        require(key in roster and key not in seen, "unknown or repeated guidance ID")
        seen.add(key)
        mode = item["treatment"]
        require(item["note"].strip(), "empty guidance")
        if mode == "Lettering only":
            require(key not in cast and key not in identities, "lettering conflicts with portrait")
            primary, parallel = item["reference"].split(" and ")
            for ref in (primary, parallel):
                book, loc = ref.rsplit(" ", 1)
                require((review.CODES.get(book), loc) in verses, "unknown register reference")
            book, loc = primary.rsplit(" ", 1)
            name = key.split("/")[-1]
            words = re.findall(r"[a-z]+", verses[review.CODES[book], loc].lower())
            require(name in words, "name absent from primary verse")
            other_book, other_loc = parallel.rsplit(" ", 1)
            other = re.findall(r"[a-z]+", verses[review.CODES[other_book], other_loc].lower())
            if name in {"asshurim", "letushim", "leummim"}:
                require(parallel == "1 Chronicles 1:32" and other[-1:] == ["dedan"]
                        and name not in other, "unexpected Dedan continuation")
            else:
                spelling = "caphthorim" if name == "caphtorim" else name
                require(other_book == "1 Chronicles" and spelling in other,
                        "parallel lettering mismatch")
        else:
            require(mode == "Identity review" and key in identities, "missing identity study")
            book, address = item["reference"].rsplit(" ", 1)
            chapter, interval = address.split(":")
            ends = interval.split("-")
            locations = [(review.CODES.get(book), f"{chapter}:{v}")
                         for v in range(int(ends[0]), int(ends[-1]) + 1)]
            require(locations and all(loc in verses for loc in locations),
                    "unknown identity passage")
            passage = " ".join(verses[loc] for loc in locations)
            cues = item.get("cues", [])
            require(isinstance(cues, list) and cues and all(
                cue.strip() and re.search(r"\b" + re.escape(cue) + r"\b", passage, re.I)
                for cue in cues), "identity cue absent from passage")
            checks = item.get("comparisons", [])
            require(isinstance(checks, list) and checks, "missing comparison passage")
            checked = set()
            for check in checks:
                other_book, loc = check["reference"].rsplit(" ", 1)
                target = (review.CODES.get(other_book), loc)
                require(target in verses and target not in locations and target not in checked,
                        "invalid comparison passage")
                checked.add(target)
                cue = check["cue"].strip()
                require(cue and re.search(r"(?<!\w)" + re.escape(cue) + r"(?!\w)",
                                          verses[target], re.I), "comparison cue absent")
            study = identities[key]
            require(item["reference"] in study["evidence"] and item["note"] == study["decision"],
                    "guidance differs from study")
        if key in missing:
            counts[mode] += 1
    return {"missing_by_treatment": dict(counts), "missing_without_guidance": len(missing - seen),
            "guided_with_prompt": len(seen - missing)}


def check_treatments(register, books):
    index = review.index_treatments(register, books)
    return dict(Counter(mode for ranges in index.values() for mode in ranges.values()))


def psalm_headings(lines):
    """Index names in the heading only. This makes no authorship claim."""
    names = ("David", "Solomon", "Moses", "sons of Korah", "Asaph", "Jeduthun", "Heman", "Ethan")
    result = {label: [] for label in (*names, "other heading", "no heading")}
    for line in lines:
        if not line.startswith("Ps "):
            continue
        _, location, text = line.split(" ", 2)
        chapter, verse = map(int, location.split(":"))
        if verse != 1:
            continue
        if not text.startswith("<<"):
            result["no heading"].append(chapter)
            continue
        heading, end, _ = text.partition(">>")
        require(end, "unclosed psalm heading")
        matches = [name for name in names if name in heading]
        for label in matches or ["other heading"]:
            result[label].append(chapter)
    return result


def run(pce, inventory, snapshot):
    with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
        export = Path(temp) / "sections.json"
        totals = audit(pce, inventory, snapshot, export)
        data = json.loads(inventory.read_text(encoding="utf-8"))
        rows = data["characters"]
        selected = approved_people({r["id"]: r for r in rows}, snapshot)
        studies = json.loads((HERE / "family-review.json").read_text(encoding="utf-8"))["proposals"]
        payload = json.loads(export.read_text(encoding="utf-8"))
        books = payload["books"]
        summary = summarize(rows, data["questions"], studies, selected,
                            books)
        offscreen = json.loads((HERE / "offscreen-review.json").read_text(encoding="utf8"))
        summary["offscreen_review"] = offscreen_review(offscreen, selected, books)
        summary["stage_detail"] = check_stages(books, payload["stages"], studies)
        register = json.loads((HERE / "question-review.json").read_text(encoding="utf-8"))
        summary["question_routes"] = check_routes(data["questions"], studies, register)
        summary["verified_finding_anchors"] = check_findings(register, pce)
        guidance = json.loads((HERE / "portrait-guidance.json").read_text(encoding="utf-8"))
        summary["conditional_cast"] = conditional_cast(guidance, books, payload["stages"])
        summary["portrait_guidance"] = check_guidance(guidance, rows, studies, books, pce)
        headings = psalm_headings(pce.read_bytes().decode("cp1252").splitlines())
        require(headings == json.loads((HERE / "psalm-headings.json").read_text(encoding="utf-8")),
                "Psalm heading index differs from pinned text")
        summary["psalm_heading_counts"] = {k: len(v) for k, v in headings.items()}
        treatments = json.loads((HERE / "scene-treatments.json").read_text(encoding="utf-8"))
        require(payload.get("treatments") == review.index_treatments(treatments, books),
                "reader treatment export mismatch")
        summary["scene_treatments"] = check_treatments(treatments, books)
        summary["unassigned_outside_treatment_review"] = (
            totals["unassigned"] - sum(summary["scene_treatments"].values()))
        overlaps = review_candidates(rows, selected, books)
        require(sum(overlaps.values()) == totals["unassigned"], "reference count mismatch")
        summary["unassigned_reference_overlap"] = overlaps
        changes = json.loads((HERE / "lookup-review.json").read_text(encoding="utf-8"))
        projected = reviewed_rows(rows, changes, books)
        matched_sections = set()
        summary["reviewed_reference_overlap"] = review_candidates(
            projected, selected, books, matched_sections)
        decisions = {line.split("|")[1].strip() for line in
                     (HERE / "cast-review.md").read_text(encoding="utf8").splitlines()
                     if line.startswith("| ") and not line.startswith("| KJV ")}
        summary["reference_review_changes"] = {
            "new_matches": len(matched_sections - decisions),
            "retired_matches": len(decisions - matched_sections),
        }
        summary["stale_lookup_rows"] = sum(
            set(a.get("anchors", [])) != set(b.get("anchors", []))
            for a, b in zip(rows, projected))
        for key, category in (("matched", "cast_match"), ("held", "flagged"), ("unassigned", "unassigned")):
            require(summary["sections"].get(key, 0) == totals[category], "coverage mismatch")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
