"""Read-only portrait intake and chapter coverage for the KJV Old Testament."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = Path("art-direction/character-registry")
PCE = "source/data/TEXT-PCE.txt"
PCE_SHA = "ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5"
CODES = ("Ge Ex Le Nu De Jos Jg Ru 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Ne Es Job Ps Pr Ec "
         "Song Isa Jer La Eze Da Ho Joe Am Ob Jon Mic Na Hab Zep Hag Zec Mal").split()


def require(value, message):
    if not value:
        raise ValueError(message)


def targets(root=ROOT):
    source = json.loads((root / "source/data/books.json").read_text())[:39]
    expected = [dict(name=b["name"], code=c, token=b["slug"].replace("-", ""),
                     chapters=b["chapters"]) for b, c in zip(source, CODES)]
    rows = json.loads((root / REGISTRY / "portrait-targets.json").read_text())
    require(rows == expected and len({b["token"] for b in rows}) == 39
            and rows[0]["name"] == "Genesis" and rows[-1]["name"] == "Malachi"
            and sum(b["chapters"] for b in rows) == 929, "Invalid Old Testament inventory")
    return rows


def chapter_counts(root=ROOT):
    raw = (root / PCE).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PCE_SHA, "Changed Scripture")
    counts = {}
    for line in raw.decode("cp1252").splitlines():
        fields = line.split(" ", 2)
        if len(fields) != 3 or ":" not in fields[1]:
            continue
        code, ref, _ = fields
        if code == "Mt":
            break
        ch, v = map(int, ref.split(":"))
        chapters = counts.setdefault(code, {})
        require(v == chapters.get(ch, 0) + 1, f"Verse gap at {code} {ref}")
        chapters[ch] = v
    require(list(counts) == CODES and sum(sum(c.values()) for c in counts.values()) == 23145,
            "Wrong PCE range")
    return counts


def reviewed(book, data, counts):
    name, total = book["name"], book["chapters"]
    require(list(counts) == list(range(1, total + 1)), f"Chapter count for {name}")
    if data is None:
        require(book["code"] not in CODES[:5], f"Missing existing inventory for {name}")
        return 0
    source = data["source"]
    require(data["book"] == name and data["version"] == 1 and source["path"] == PCE
            and source["sha256"] == PCE_SHA and source["verses"] == sum(counts.values()),
            f"Source mismatch for {name}")
    chapters = data["chapters"]
    if name == "Genesis":
        require([row["chapter"] for row in chapters] == list(counts), "Genesis chapter gap")
        chapters = {str(row["chapter"]): row for row in chapters}
    n = len(chapters)
    require(0 < n <= total and set(chapters) == {str(i) for i in range(1, n + 1)},
            f"Chapter gap in {name}")
    for ch, row in chapters.items():
        require(row["verses"] == counts[int(ch)] and row.get("review", row.get("audit", "")).strip(),
                f"Check {name} {ch}")
    if name in ("Genesis", "Exodus"):
        require(n == total, f"Incomplete {name}")
    else:
        coverage = data["coverage"]
        require(coverage["through_chapter"] == n and
                ((n == total and coverage["status"] == "complete" and not coverage.get("next_chapter"))
                 or (n < total and coverage["status"] == "partial" and coverage["next_chapter"] == n + 1)),
                f"Invalid coverage for {name}")
    return n


def candidates(data, excluded):
    def first(person):
        # Exodus includes verse ranges. Order by the first verse in each anchor.
        refs = [re.search(r"(\d+):(\d+)", a) for a in person["anchors"]]
        require(refs and all(refs), "Invalid portrait anchor")
        return min(tuple(map(int, m.groups())) for m in refs)

    people = data["people"]
    # Stable sort retains editorial order within a verse. Original profiles only.
    ids = [key for key, person in people.items()
           if key not in excluded and "identity_hold" not in person and "profile_ref" not in person
           and person.get("profile", {}).get("version") == 1]
    return sorted(ids, key=lambda key: first(people[key]))


def inventory(excluded, root=ROOT):
    counts = chapter_counts(root)
    result = []
    for book in targets(root):
        path = root / REGISTRY / (book["token"] + "-v1.json")
        data = json.loads(path.read_text()) if path.exists() else None
        n = reviewed(book, data, counts[book["code"]])
        result.append(dict(book, through=n, candidates=candidates(data, excluded) if data else []))
    return result


def main():
    import numbers_packet
    require(Path.cwd().resolve() == ROOT, "Run from the guide root")
    active = json.loads((ROOT / "production/portraits/active-s3.json").read_text())
    excluded = numbers_packet.excluded(None) | {"zur-king-of-midian"}
    excluded.update(row[0] for p in active["packets"] for row in p["members"])
    rows = inventory(excluded)
    print("Editorial candidates only. Reconcile holds, claims, history and release before use.")
    for row in rows:
        print(f"{row['token']:16} {row['through']:3}/{row['chapters']:<3}", *row["candidates"])
    print(f"Chapters inventoried {sum(r['through'] for r in rows)}/929")
    next_book = next((r for r in rows if r["through"] < r["chapters"]), None)
    if next_book:
        print(f"Next chapter {next_book['name']} {next_book['through'] + 1}")
    else:
        print("Through Malachi. Reconcile outstanding identities and partial groups. Stop intake.")


if __name__ == "__main__":
    main()
