"""Compile an offline, Bible-wide prompt pass. No rendering or decisions."""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from graphlib import TopologicalSorter
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import character_inventory as inv
import guide_intake as guide
import inventory_view
from guide_admission import check
from joshua_intake import PCE_SHA

DIR = Path("art-direction/character-registry/intake/canon")
BOOKS_SHA = "a10c0c91fb1289ebf67f5de869acba54ddf1f42d4c48b49657ace22b01ad69d8"
JESUS = "matthew/jesus-christ"
SCENE_STYLE = "art-direction/styles/visual-bible/v2.json"
STYLE_SHA = "31444040caa7fa6d830e2a0351d2819e74138d04296006ff57194b1280c5594a"
SOURCE_SHA = "b9fb8f3dda026fbf3424ccd6df27af63d319e39934cebd2b1657ea88712f5832"
SOURCES = (
    "kingdoms",
    "chronicles-i",
    "return",
    "poetry-prophets",
    "gospels",
    "acts-revelation",
)
AGES = {
    "infant": "an infant",
    "child": "a child",
    "youth": "a youth",
    "young-adult": "a young adult",
    "adult": "an adult",
    "older-adult": "an older adult",
}
ATTRIBUTION = (
    "Index adapted from Brady Stephenson, BibleData (Person, PersonLabel, PersonVerse, PersonRelationship and Book), CC BY 4.0. "
    "Reconciled to KJV PCE with independent profiles, additions, corrections, splits and omissions. No third-party translation text imported. "
    "https://github.com/BradyStephenson/bible-data/tree/86b26c978427ede8939bc8f18a84ce40622cb3ef · https://creativecommons.org/licenses/by/4.0/"
)


def scripture(text, meta):
    check(
        sha256(text).hexdigest() == PCE_SHA and sha256(meta).hexdigest() == BOOKS_SHA,
        "Changed Scripture or book order",
    )
    refs = {}
    counts = defaultdict(Counter)
    for line in text.decode("cp1252").splitlines():
        code, num, verse = line.split(" ", 2)
        chapter, v = map(int, num.split(":"))
        counts[code][chapter] += 1
        check(counts[code][chapter] == v, "Non-contiguous verses")
        refs[code + " " + num] = verse
    books = {}
    for code, info in zip(counts, json.loads(meta), strict=True):
        check(
            list(counts[code]) == list(range(1, info["chapters"] + 1)),
            "Incomplete book",
        )
        books[code] = {
            "name": info["name"],
            "slug": info["slug"],
            "chapters": info["chapters"],
            "verses": sum(counts[code].values()),
        }
    check(
        len(books) == 66 and len(refs) == 31102 and list(refs)[-1] == "Re 22:21",
        "Incomplete source",
    )
    return refs, books


def cite(ref, books):
    abbr, num = ref.split()
    return books[abbr]["name"] + " " + num


def check_anchor(row, refs):
    ref, phrase = row["ref"], row["wording"]
    check(
        phrase.strip()
        and re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", refs.get(ref, "")),
        "Check wording for " + row["name"] + " at " + ref,
    )
    if row.get("id") == JESUS or any(
        k in row for k in ("scope", "review_authority", "scene_studies")
    ):
        check(
            row.get("id") == JESUS
            and row.get("scope") == "earthly-ministry"
            and row.get("review_authority") == "owner-only"
            and row.get("stage") == "adult"
            and row.get("art_ref") == "Lu 3:23"
            and row["kind"] == "named"
            and not row.get("family")
            and not row.get("later"),
            "Keep the original ministry portrait and personal review separate from scene drafts",
        )
        seen = set()
        for study in row.get("scene_studies", []):
            scope = study["scope"]
            check(
                set(study)
                == {
                    "scope",
                    "title",
                    "ref",
                    "wording",
                    "other",
                    "facts",
                    "staging",
                    "detail",
                }
                and re.fullmatch(r"[a-z]+(?:-[a-z]+)*", scope)
                and scope != row["scope"]
                and scope not in seen
                and all(
                    study[k].strip()
                    for k in ("title", "wording", "facts", "staging", "detail")
                )
                and study["wording"] in refs.get(study["ref"], ""),
                "Check scene identity, passage and review boundary",
            )
            seen.add(scope)
    links = references(row)
    check(all(r in refs for r in links), "Unknown reference for " + row["name"])
    if row["kind"] == "question":
        check(
            row["note"].strip()
            and not any(k in row for k in ("stage", "detail", "later", "family")),
            "Question cannot become a study",
        )
    elif row["kind"] == "returning":
        check(
            not any(k in row for k in ("stage", "detail", "family")),
            "Do not replace earlier brief",
        )
    else:
        check(row["kind"] in ("named", "unnamed", "parable"), "Unknown role")
        check(
            row["stage"] in AGES and len(row["detail"].strip()) >= 15,
            "Missing portrait detail",
        )
        check(
            guide.front_subject(row["detail"]) == row["detail"], "Conflicting direction"
        )


def references(r):
    return list(
        dict.fromkeys(
            [
                r["ref"],
                *r.get("other", []),
                r.get("art_ref", r["ref"]),
                *[s["ref"] for s in r.get("later", [])],
                *[
                    q
                    for s in r.get("scene_studies", [])
                    for q in (s["ref"], *s["other"])
                ],
                *[v[1] for v in r.get("family", {}).values()],
            ]
        )
    )


# Keep raw research citations available for validation. Use the reviewed
# generation in book lookups (Ezra 7:1-5 alongside 1 Chronicles 6:4-14).
EXCLUDED_ANCHORS = {
    "1-chronicles/hashabiah-1-chronicles-25-3": "Ne 11:15",
    "2-samuel/ahitub-2-samuel-8-17": "Ezr 7:2",
    "1-chronicles/amariah-1-chronicles-6-7": "Ezr 7:3",
    "1-chronicles/mattaniah-1-chronicles-9-15": "2Ch 20:14",
}
PRIESTLY_ANCHORS = {
    "1-chronicles/ahitub-1-chronicles-6-11": "Ezr 7:2",
    "1-chronicles/amariah-1-chronicles-6-11": "Ezr 7:3",
    "1-chronicles/azariah-son-of-johanan": "Ezr 7:3",
}


def reviewed_references(row, refs):
    key = row["id"]
    result = [v for v in references(row) if v != EXCLUDED_ANCHORS.get(key)]
    extra = PRIESTLY_ANCHORS.get(key)
    if extra:
        check(extra in refs and row["wording"] in refs[extra], "Check priestly parallel")
        if extra not in result:
            result.append(extra)
    return result


def check_family(rows, people):
    graph = {
        p["id"]: set((p.get("frontal") or {}).get("parents", {}).values())
        for p in people.values()
    }
    for r in rows:
        links = r.get("family", {})
        parents = [k for k, _ in links.values()]
        check(
            set(links) <= {"mother", "father"} and len(set(parents)) == len(parents),
            "Duplicate family input",
        )
        for key in parents:
            check(
                key in people
                and people[key]["state"] in {"approved", "draft", "provisional"},
                "Unavailable family reference " + key,
            )
            check(
                (people[key].get("role") == "parable") == (r["kind"] == "parable"),
                "Keep teaching roles separate",
            )
            graph[r["id"]].add(key)
    TopologicalSorter(graph).prepare()


def direction(key, links):
    # Choose complementary features independently of the child's sex.
    traits = (
        "spacing of the eyes and curve of the upper lids",
        "width of the brow and contour of the temples",
        "nose bridge and line of the cheekbones",
        "shape of the chin and curve of the lower lip",
    )
    first = sha256(key.encode()).digest()[0] % len(traits)
    cues = []
    for n, role in enumerate(("mother", "father")):
        if role in links:
            trait = traits[(first + 2 * n) % len(traits)]
            if len(links) == 1:
                trait = "the " + role + "’s " + trait
            cues.append({"role": role, "trait": trait})
    return guide.family_direction(key, 1, cues)


# Keep parallel identifications in the research record, outside visual inheritance.
PATERNITY_REVIEW = {
    "2-kings/the-widows-son-who-reported-that-the-vessels-had-run-out": (
        "2 Kings 4:1 calls the boys her sons. The late husband's paternity is inferred."
    ),
    "1-chronicles/reaiah-1-chronicles-4-2": (
        "Compare 1 Chronicles 4:1-2 with 2:50-52 before equating the two Shobals."
    ),
    "1-chronicles/omri-1-chronicles-27-18": (
        "1 Chronicles 27:18 does not give Michael's father. Compare 7:3 before linking him to Izrahiah."
    ),
    "1-chronicles/azmaveth-1-chronicles-27-25": (
        "1 Chronicles 27:25 does not establish that Adiel is the man in 9:12."
    ),
    "1-chronicles/jehonathan-1-chronicles-27-25": (
        "1 Chronicles 27:25 does not identify Uzziah with the line in 6:24."
    ),
    "1-chronicles/ezri": (
        "1 Chronicles 27:26 does not call Chelub the brother of Shuah as in 4:11."
    ),
    "ezra/zechariah-ezra-8-11": (
        "Ezra 8:11 uses Bebai for both a group and a father. Compare the group in Ezra 2:11."
    ),
    "nehemiah/hanan-nehemiah-13-13": (
        "Nehemiah 13:13 names Mattaniah as Zaccur's father. Nehemiah 10:12 gives no father."
    ),
    "1-chronicles/jaasiel": (
        "1 Chronicles 27:21 names Abner without Ner. Compare 1 Samuel 14:50-51."
    ),
    **dict.fromkeys(
        (
            "1-chronicles/hebron",
            "1-chronicles/madmannah",
            "1-chronicles/machbenah",
            "1-chronicles/gedor-1-chronicles-4-4",
            "1-chronicles/hushah",
            "1-chronicles/gedor-1-chronicles-4-18",
            "1-chronicles/socho",
            "1-chronicles/zanoah",
            "1-chronicles/lecah",
            "1-chronicles/mareshah-1-chronicles-4-21",
        ),
        "The father formula in 1 Chronicles 2 or 4 may describe a settlement or "
        "clan. Verify personal descent before selecting a paternal likeness.",
    ),
    "ezra/jeshua-the-high-priest": (
        "Ezra 3:2 and 5:2 name Jozadak. Compare Josedech in Haggai 1:1 "
        "and verify the match to Jehozadak in 1 Chronicles 6:14-15."
    ),
    "2-samuel/hanun-2-samuel-10-1": (
        "Hanun is son of Nahash (2 Samuel 10:2, 1 Chronicles 19:1-2). "
        "Verify the match to the king in 1 Samuel 12:12 before using his image."
    ),
    "2-samuel/shobi": (
        "Shobi is son of Nahash of Rabbah (2 Samuel 17:27). Verify the match "
        "to 1 Samuel 12:12 independently of Hanun (1 Chronicles 19:1-2)."
    ),
    "2-samuel/ittai": (
        "Distinguish the Gittite (2 Samuel 15:19) from Ribai's Benjamite son "
        "(2 Samuel 23:29, 1 Chronicles 11:31)."
    ),
    "2-samuel/adino": (
        "Compare 2 Samuel 23:8 with 1 Chronicles 11:11. "
        "1 Chronicles 27:2 names Jashobeam as Zabdiel's son."
    ),
    "2-samuel/paarai": (
        "2 Samuel 23:35 names Paarai. 1 Chronicles 11:37 names Naarai son of Ezbai."
    ),
    "2-samuel/bani-2-samuel-23-36": (
        "2 Samuel 23:36 names Bani. 1 Chronicles 11:38 names Mibhar son of Haggeri."
    ),
}


def corrected_family(row):
    links = dict(row.get("family", {}))
    key = row["id"]
    # Nehemiah 12:26 supplies the priestly line for the list in 12:10.
    if key == "nehemiah/joiakim-nehemiah-12-10" and links.get("father") == [
        "nehemiah/jeshua-nehemiah-8-7",
        "Ne 12:10",
    ]:
        links["father"] = ["ezra/jeshua-the-high-priest", "Ne 12:26"]
    return links


def brief(p, row, study, books, after=None):
    age = study["stage"]
    check(
        age in AGES and len(study["detail"].strip()) >= 15,
        "Check age and art direction",
    )
    check(
        guide.front_subject(study["detail"]) == study["detail"],
        "Conflicting study pose",
    )
    key = p["id"]
    # A second age uses the same person, never a second roll of likeness weights.
    links = {} if after else corrected_family(row)
    # The next birth in 12:24 is Solomon's. Preserve the pinned intake verbatim.
    if key == "2-samuel/the-first-child-of-david-and-bathsheba" and links.get(
        "mother"
    ) == ["2-samuel/bathsheba-daughter-of-eliam", "2Sa 12:24"]:
        links["mother"] = [links["mother"][0], "2Sa 12:15"]
    review = PATERNITY_REVIEW.get(key) if "father" in links else None
    if review:
        del links["father"]
    traits, weights = direction(key, links)
    label = p["name"].split(" · ")[0]
    subject = f"Paint one portrait of {label} as {AGES[age]}."
    if row["kind"] == "parable":
        subject += " Treat this as a character study for a teaching illustration."
    if after:
        subject += " Preserve the distinctive facial structure of the supplied same-person reference while adapting it naturally to this age."
    parts = [
        subject,
        study["detail"],
        traits,
        "A quiet wash of warm stone and pale earth behind the figure.",
        guide.STYLE,
        guide.FRONT_VIEW,
    ]
    target = inv.character(key, p["name"], "draft")
    note = "Proposed study only. Reconcile identity and actual references before use."
    if after:
        note = (
            "Requires a verified, approved "
            + after.replace("-", " ")
            + " likeness of this same person. Keep every earlier version."
        )
    elif links:
        note = "Proposed family study. Verify the parent links, ages, holds and exact approved images first."
    inv.proposal(
        target,
        age,
        cite(study.get("art_ref", study["ref"]), books),
        " ".join(filter(None, parts)),
        note,
        parents={r: v[0] for r, v in links.items()},
        weights=weights,
    )
    result = target["frontal"]
    if review:
        result["family_question"] = review
        result["note"] = "Hold paternal reference for identity review. No release is authorized."
    if links:
        result["family_references"] = {
            role: cite(v[1], books) for role, v in links.items()
        }
    result["editorial_note"] = " ".join(
        filter(
            None,
            (row.get("note"), "Appearance and any unstated age are artistic choices."),
        )
    )
    if after:
        result["after_stage"] = after
    return result


def personal_review(scope):
    # Editorial permission to depict a subject is independent of dispatch and approval.
    return {
        "scope": scope,
        "depiction_permitted": True,
        "review_authority": "owner-only",
        "render_authorized": False,
        "publication_authorized": False,
        "family_use_authorized": False,
        "note": "Depiction permitted. Mark personally reviews each proposal. Drafting does not release a job or authorize publication.",
    }


def scene_study(study, books, style, primary):
    # A scene uses its own light and composition. Never inherit the portrait pose.
    prompt = " ".join(
        (
            study["detail"],
            "Keep Jesus recognizable across the studies, with deep brown eyes, gently arched brows, a straight nose, dark wavy hair and a full, simply kept beard.",
            "Use " + style["medium"] + " on " + style["surface"] + ".",
            "Compose " + style["composition"] + ".",
            "Avoid " + ", ".join(style["exclusions"]) + ".",
        )
    )
    return {
        **personal_review(study["scope"]),
        "title": study["title"],
        "facts": study["facts"],
        "staging": study["staging"],
        "anchors": [cite(q, books) for q in [study["ref"], *study["other"]]],
        "style_profile": SCENE_STYLE,
        "style_sha256": STYLE_SHA,
        "portrait_draft_sha256": primary["prompt_sha256"],
        "prompt": prompt,
        "prompt_sha256": sha256(prompt.encode()).hexdigest(),
    }


def add_studies(p, r, books, style):
    if r["kind"] != "returning":
        p["frontal"] = brief(p, r, r, books)
    if r["id"] == JESUS:
        p["frontal"].update(personal_review(r["scope"]))
        p["scene_studies"] = [
            scene_study(s, books, style, p["frontal"])
            for s in r.get("scene_studies", [])
        ]
    for study in r.get("later", []):
        check(
            p["frontal"] and p["state"] in {"draft", "approved", "provisional"},
            "Missing continuity source",
        )
        prior = [p["frontal"], *p.get("later_frontal", [])]
        check(
            study["stage"] not in {s["stage"] for s in prior},
            "Duplicate stage for " + p["id"],
        )
        entry = brief(p, r, study, books, prior[-1]["stage"])
        p.setdefault("later_frontal", []).append(entry)


def suggest_stages(p, people):
    f = p["frontal"]
    for role, key in f["parents"].items():
        parent = people[key]
        stages = {
            s["stage"]
            for s in [parent["frontal"], *parent.get("later_frontal", [])]
            if s
        }
        stage = next(
            (x for x in ("adult", "older-adult", "young-adult") if x in stages), None
        )
        if stage:
            f.setdefault("reference_stages", {})[role] = stage
        else:
            question = "Check the life stage of " + parent["name"]
            f["family_question"] = " ".join(filter(None, (f.get("family_question"), question)))
            f["note"] = (
                "Wait for a suitable adult family reference. No release is authorized."
            )


def registry_anchors(root, refs, books):
    """Resolve older registry aliases without using a name as a key."""
    registry = root / DIR.parent.parent
    index = defaultdict(list)
    codes = {b["slug"]: code for code, b in books.items()}

    def add(key, slug, nums):
        code = codes[slug]
        for num in nums:
            start, _, end = num.partition("-")
            chapter, first = start.split(":")
            check(int(first) <= int(end or first), "Reversed verse span")
            for v in range(int(first), int(end or first) + 1):
                ref = f"{code} {chapter}:{v}"
                check(ref in refs, "Unknown earlier registry reference " + ref)
                index[key].append(ref)

    for b in list(books.values())[:6]:
        slug = b["slug"]
        data = json.loads((registry / (slug + "-v1.json")).read_bytes())
        for pid, row in data["people"].items():
            source = row.get("profile_ref", slug + "-v1").split("-v1")[0]
            anchors = row.get("anchors") or [item["ref"] for item in row["evidence"]]
            add(
                source + "/" + pid,
                slug,
                [ref.removeprefix(b["name"] + " ") for ref in anchors],
            )

    for slug, file in (
        ("joshua", "joshua-16-24"),
        ("judges", "judges-01-10"),
        ("judges", "judges-11-21"),
        ("ruth", "ruth"),
        ("1-samuel", "1-samuel"),
    ):
        data = json.loads((registry / "intake" / (file + ".json")).read_bytes())
        for section in ("reused", "candidates"):
            for pid, rows in (data[section] or {}).items():
                key = pid if section == "reused" else slug + "/" + pid
                for row in rows if isinstance(rows, list) else [rows]:
                    add(key, slug, row["anchors"])
    return index


def reviewed_returns(rows):
    """Apply reviewed identity decisions without changing the pinned input."""
    for row in rows:
        if row["kind"] == "returning":
            if row["id"] == "genesis/king-of-bela" and row["ref"] == "Ps 5:2":
                # These seven uses of King are titles without a connection to Bela.
                continue
            if row["id"] == "joshua/jabin-king-of-hazor-in-joshua" and row["ref"] == "Ps 83:9":
                # Sisera and the brook distinguish the account in Judges 4:2,7.
                row = dict(row, id="judges/jabin-king-of-hazor-in-judges",
                           name="Jabin, king of Canaan at Hazor")
        yield row


def extend(catalog, rows, refs, books, earlier, style):
    check(
        catalog["through_book"] == "1 Samuel"
        and not catalog["render_authorized"]
        and not catalog["publication_authorized"],
        "Expected read-only Samuel checkpoint",
    )
    people = {p["id"]: p for p in catalog["characters"]}
    check(len({r["id"] for r in rows}) == len(rows), "Duplicate source key")
    questions = []
    indexed = set()
    for r in rows:
        check_anchor(r, refs)
    rows = list(reviewed_returns(rows))
    check(len({r["id"] for r in rows}) == len(rows), "Duplicate reviewed identity")
    for r in rows:
        key = r["id"]
        kind = r["kind"]
        if kind == "returning":
            check(
                key in people
                and people[key]["name"] == r["name"]
                and people[key]["state"] != "held",
                "Unresolved return " + key,
            )
            p = people[key]
        else:
            check(key not in people, "Existing identity " + key)
            if kind != "question":
                inv.asset_id(key, r["stage"], "primary", 1)
                check(
                    key.split("/")[0] == books[r["ref"].split()[0]]["slug"],
                    "Wrong origin",
                )
            p = inv.character(
                key,
                r["name"],
                "question" if kind == "question" else "provisional",
                r.get("aliases", []),
            )
            if key == JESUS:
                p["state"] = "owner-review-only"
            if kind == "question":
                p["reason"] = r["note"]
                questions.append(p)
            else:
                people[key] = p
        p["role"] = kind
        passages = reviewed_references(r, refs)
        p["anchors"] = [cite(q, books) for q in passages]
        p["wording"] = r["wording"]
        p["passage"] = refs[r["ref"]]
        p["lookup_books"] = list(
            dict.fromkeys(books[q.split()[0]]["slug"] for q in passages)
        )
        if r.get("src"):
            p["index_key"] = r["src"]
        if r.get("note") and kind == "returning":
            p["context_note"] = r["note"]
        indexed.update(p["lookup_books"])
    check(
        {b["slug"] for b in list(books.values())[9:]} <= indexed,
        "Missing continuation book",
    )
    for key, passages in earlier.items():
        check(
            key in people and people[key]["state"] != "provisional",
            "Unknown earlier key " + key,
        )
        p = people[key]
        p["registry_anchors"] = list(dict.fromkeys(cite(q, books) for q in passages))
        slugs = [books[q.split()[0]]["slug"] for q in passages]
        p["lookup_books"] = list(dict.fromkeys([*slugs, *p.get("lookup_books", [])]))
    indexed.update(slug for p in people.values() for slug in p.get("lookup_books", []))
    check(indexed == {b["slug"] for b in books.values()}, "Unindexed book")
    check_family(rows, people)
    check_family([dict(r, family=corrected_family(r)) for r in rows], people)
    for r in rows:
        if r["kind"] != "question":
            add_studies(people[r["id"]], r, books, style)
    for p in people.values():
        if p["state"] == "provisional":
            suggest_stages(p, people)
    for q in catalog["open_occurrences"]:
        stub = inv.character(
            "question/earlier-" + q["key"], q["wording"], "question", reason=q["reason"]
        )
        stub.update(
            role="question",
            anchors=[q["book"] + " " + x for x in q["anchors"]],
            lookup_books=[b["slug"] for b in books.values() if b["name"] == q["book"]],
        )
        questions.append(stub)
    check(len({q["id"] for q in questions}) == len(questions), "Duplicate question key")
    catalog.update(
        characters=list(people.values()),
        questions=questions,
        books=list(books.values()),
        attribution=ATTRIBUTION,
        draft_through="Revelation",
        chapters_scanned=sum(b["chapters"] for b in books.values()),
        verses_scanned=len(refs),
    )
    return catalog


def sources(root):
    path = root / "source/data"
    refs, books = scripture(
        (path / "TEXT-PCE.txt").read_bytes(), (path / "books.json").read_bytes()
    )
    digest = sha256()
    rows = []
    for shard in SOURCES:
        raw = (root / DIR / (shard + ".json")).read_bytes()
        check(len(raw) <= 512 * 1024, "Split large registry")
        digest.update(raw)
        rows.extend(json.loads(raw))
    check(digest.hexdigest() == SOURCE_SHA, "Changed research input")
    raw_style = (root / SCENE_STYLE).read_bytes()
    check(sha256(raw_style).hexdigest() == STYLE_SHA, "Changed scene style")
    return rows, refs, books, registry_anchors(root, refs, books), json.loads(raw_style)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--observations",
        type=Path,
        help="Earlier private inventory JSON with its verified observations",
    )
    args = parser.parse_args()
    os.umask(0o077)
    try:
        check(
            not args.output.resolve().is_relative_to(ROOT),
            "Choose a private output directory outside Git",
        )
        notes = (
            json.loads(args.observations.read_bytes())["observations"]
            if args.observations
            else None
        )
        catalog = extend(inv.compile_catalog(ROOT, notes), *sources(ROOT))
        raw = guide.encode(catalog)
        page = inventory_view.html(catalog).encode()
        args.output.mkdir(mode=0o700)
        for name, data in (("json", raw), ("html", page)):
            with (args.output / ("Bible-Portrait-Prompts." + name)).open("xb") as f:
                f.write(data)
        rows = catalog["characters"]
        print(
            "Records",
            len(rows),
            "primary",
            sum(bool(p["frontal"]) for p in rows),
            "additional",
            sum(len(p.get("later_frontal", [])) for p in rows),
            "scene drafts",
            sum(len(p.get("scene_studies", [])) for p in rows),
            "open questions",
            len(catalog["questions"]),
        )
        print(
            "Draft export only. No production changes. SHA-256", sha256(raw).hexdigest()
        )
    except (KeyError, OSError, ValueError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
