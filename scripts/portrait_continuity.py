"""Review family and regional direction before freezing fresh S3 series inputs."""
import argparse
import copy
import html
import json
from pathlib import Path
import sys

from portrait_targets import targets
from series_protocol import book as protocol_book, parse, require, match, SLUG
from series_policy import digest

CATALOG = Path("art-direction/continuity")
AUTH = Path("docs/portrait-authorizations")
MARK = " Portrait continuity (artistic interpretation). "


def book(scope):
    token = protocol_book(scope)
    require(token in {row["token"] for row in targets()}, "Outside Old Testament portrait targets")
    return token


def read(path):
    return parse(path.read_bytes())


def profile(key):
    b, person = key.split("/")
    require(match(SLUG, b) and match(SLUG, person), "Expected book/person")
    return read(Path("art-direction/character-registry") / (b + "-v1.json"))["people"][person]


def validate_graph(links):
    parents = {}
    for edge in links:
        child, parent = edge["child"], edge["parent"]
        require(edge["relation"] in ("father", "mother") and edge["reference"].strip()
                and edge["trait"].strip(), "Missing parent evidence or cue")
        child_record, parent_record = profile(child), profile(parent)
        if child_record.get("anchors") and parent_record.get("anchors"):
            require(edge["reference"] in child_record["anchors"] + parent_record["anchors"],
                    "Unanchored relationship")
        if edge["relation"] == "father" and "-son-of-" in child and "-father-of-" in parent:
            child_name, father = child.split("/")[1].split("-son-of-", 1)
            require(parent.split("/")[1] == father + "-father-of-" + child_name,
                    "Conflicting disambiguated identities")
        family = parents.setdefault(child, {})
        require(edge["relation"] not in family and parent not in family.values(), "Ambiguous parent")
        family[edge["relation"]] = parent

    def visit(key, trail):
        require(key not in trail, "Cyclic genealogy")
        for ancestor in parents.get(key, {}).values():
            visit(ancestor, trail | {key})
    for key in parents:
        visit(key, set())


def reference(key, source):
    """Only an explicit approval with the exact original in the pinned receipt qualifies."""
    folder = source["packet"]
    require(book(folder) == key.split("/")[0], "Wrong relative registry")
    person = key.split("/")[1]
    path = Path("production/portraits/keys") / folder / "owner-decisions.json"
    decision, = [r for r in read(path)["decisions"] if r["person_id"] == person]
    receipt = Path("production/portraits") / folder / "receipts" / (person + ".json")
    record = read(receipt)
    original = record["original"]
    require(decision["decision"] == "owner_approved_likeness"
            and decision["receipt"]["path"] == str(receipt)
            and decision["receipt"]["sha256"] == digest(receipt.read_bytes())
            and record["person_id"] == person and decision["original"] == original
            and original["version_id"] == source["version_id"]
            and original["sha256"] == source["sha256"], "Unverified relative")
    return original


def references(doc, scratch):
    """Find approved relatives and check any available private original before review."""
    from series_producer import outside_repo
    root = outside_repo(scratch)
    b = book(doc["scope"])
    ids = {b + "/" + row["person_id"] for row in doc["groups"][0]}
    edges = read(CATALOG / (b + ".json"))["links"]
    lookup = set()
    for edge in edges:
        pair = {edge["parent"], edge["child"]}
        if pair & ids:
            lookup.update(pair - ids)
    for key in sorted(lookup):
        matches = []
        for path in Path("production/portraits/keys").glob("*/owner-decisions.json"):
            folder = path.parent.name
            if folder.split("-")[1:2] != [key.split("/")[0]]:
                continue
            for row in read(path).get("decisions", []):
                if row.get("person_id") != key.split("/")[1] or row.get("decision") != "owner_approved_likeness":
                    continue
                pin = row.get("original", {})
                if pin.get("backend") != "s3":
                    continue
                src = dict(person=key, packet=folder, version_id=pin["version_id"], sha256=pin["sha256"])
                reference(key, src)
                image = root / (pin["sha256"] + ".png")
                if image.exists():
                    require(not image.is_symlink() and digest(image.read_bytes()) == pin["sha256"],
                            "Reference image mismatch")
                matches.append(dict(visual=src, local_verified=image.exists()))
        yield dict(relative=key, candidates=matches)


def direction(key, catalog):
    person = profile(key)
    spec = catalog["people"][key]
    anchors = person.get("anchors") or ["Genesis " + person["anchor"]]
    require(spec["anchor"] in anchors and spec["individual"].strip(), "Missing identity review")
    context = catalog["regions"][spec["region"]]
    require(context["source"].strip() and context["period"].strip()
            and context["direction"].strip(), "Incomplete regional review")
    edges = [e for e in catalog["links"] if key in (e["child"], e["parent"])]
    require(bool(edges) or spec.get("family_note", "").strip(), "Review family evidence")
    parts = [context["direction"]]
    for edge in edges:
        other = edge["parent"] if key == edge["child"] else edge["child"]
        if "visual" in edge:
            require(edge["visual"]["person"] in (other, key), "Unrelated visual source")
            reference(edge["visual"]["person"], edge["visual"])
        parts.append("Subtle family cue: " + edge["trait"] + ".")
    parts.append("Individual distinction: " + spec["individual"] + ". Keep a distinct face.")
    return MARK + " ".join(parts)


def prepare(doc):
    scope = doc["scope"]
    b = book(scope)
    catalog = read(CATALOG / (b + ".json"))
    validate_graph(catalog["links"])
    result = copy.deepcopy(doc)
    require("continuity" not in result, "Already compiled")
    rows, = result["groups"]
    ids = [b + "/" + row["person_id"] for row in rows]
    require(len(set(ids)) == len(ids) == 8, "Require eight unique identities")
    notes = {}
    for key, row in zip(ids, rows):
        require(MARK not in row["prompt"] and row["prompt"].strip(), "Invalid base prompt")
        suffix = direction(key, catalog)
        row["prompt"] += suffix
        spec = catalog["people"][key]
        require(row["reference"] in profile(key)["anchors"], "Stale Scripture anchor")
        notes[key] = dict(review=spec, regional_evidence=catalog["regions"][spec["region"]],
                          links=[e for e in catalog["links"] if key in (e["child"], e["parent"])],
                          prompt_sha256=digest(row["prompt"].encode()))
    result["continuity"] = notes
    for edge in catalog["links"]:
        if edge["child"] in ids and edge["parent"] in ids:
            first, second = (notes[edge[r]]["review"]["individual"] for r in ("child","parent"))
            require(first.strip().casefold() != second.strip().casefold(), "Indistinguishable relatives")
    require(len({row["prompt"] for row in rows}) == 8, "Repeated prompt")
    return result


def parent_roster(doc):
    """Only prospective direct parent links outside the eight need private lookup."""
    scope = doc["scope"]
    b = book(scope)
    rows, = doc["groups"]
    children = [row["person_id"] for row in rows]
    require(len(set(children)) == len(children) == 8 and all(match(SLUG, c) for c in children),
            "Require eight unique roster IDs")
    catalog = read(CATALOG / (b + ".json"))
    validate_graph(catalog["links"])
    roster = {b + "/" + c for c in children}
    for key in roster:
        direction(key, catalog)
    outside = sorted({e["parent"] for e in catalog["links"]
                      if e["child"] in roster and e["parent"] not in roster})
    return dict(scope=scope, decision="reviewed-for-parent-reference", children=children), outside


def check(scope):
    book(scope)
    doc = read(AUTH / (scope + "-inputs.json"))
    require(doc["scope"] == scope, "Wrong scope")
    pin = AUTH / (scope + "-parents.json")
    if pin.exists():
        expected, _ = parent_roster(doc)
        require(read(pin) == expected, "Parent reference roster changed")
    draft = copy.deepcopy(doc)
    draft.pop("continuity", None)
    for row in draft["groups"][0]:
        row["prompt"] = row["prompt"].split(MARK)[0]
    require(prepare(draft) == doc, "Recompile and review changed direction")
    return doc


def gallery(scope, scratch):
    """Private local side-by-side review of exact originals, with no extra S3 reads."""
    from series_producer import outside_repo, verify_saved
    root = outside_repo(scratch)
    b = book(scope)
    doc = read(AUTH / (scope + "-inputs.json"))
    require(doc["scope"] == scope, "Changed comparison scope")
    notes = doc["continuity"]
    ids = {b + "/" + r["person_id"] for r in doc["groups"][0]}
    require(set(notes) == ids and len(ids) == 8, "Invalid comparison roster")
    cards = ["<!doctype html><meta charset=utf-8><title>Family review</title>",
             "<style>body{font:18px sans-serif}figure{display:inline-grid;width:32%;margin:1%}img{width:100%}</style>"]
    seen = set()
    for note in notes.values():
        for edge in note["links"]:
            pair = edge["parent"], edge["child"]
            if pair in seen:
                continue
            seen.add(pair)
            cards.append("<h2>" + html.escape(edge["reference"] + " · " + edge["trait"]) + "</h2>")
            for key in pair:
                person = key.split("/")[1]
                if key in ids:
                    original = verify_saved(Path("production/portraits") / scope, person)
                    path = root / (person + ".png")
                elif edge.get("visual", {}).get("person") == key:
                    original = reference(key, edge["visual"])
                    path = root / (original["sha256"] + ".png")
                else:
                    cards.append("<p>" + html.escape(key) + " — text reference only</p>")
                    continue
                require(not path.is_symlink() and digest(path.read_bytes()) == original["sha256"],
                        "Relative image mismatch")
                cards.append('<figure><img src="' + html.escape(path.name) + '"><figcaption>'
                             + html.escape(profile(key)["name"]) + '</figcaption></figure>')
    if seen:
        page = root / "family-review.html"
        with page.open("x", encoding="utf-8") as stream:
            page.chmod(0o600)
            stream.write("\n".join(cards))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["parents", "references", "prepare", "check", "freeze", "gallery"])
    parser.add_argument("args", nargs="+")
    opts = parser.parse_args()
    if opts.action == "parents":
        path, = opts.args
        roster, outside = parent_roster(read(Path(path)))
        require(not (Path("production/portraits") / roster["scope"]).exists(), "Already frozen")
        print(json.dumps(dict(roster=roster, candidates=outside), indent=2))
    elif opts.action == "references":
        path, scratch = opts.args
        print(json.dumps(list(references(read(Path(path)), Path(scratch))), indent=2))
    elif opts.action == "prepare":
        path, = opts.args
        print(json.dumps(prepare(read(Path(path))), indent=2, ensure_ascii=False))
    elif opts.action == "gallery":
        scope, scratch = opts.args
        gallery(scope, Path(scratch))
    elif opts.action == "check":
        for scope in opts.args:
            check(scope)
    else:
        import series_release
        reviewer, *scopes = opts.args
        for scope in scopes:
            check(scope)
        # Extend only the next reviewed freeze. The current release and its
        # frozen v1 source files must stay byte-identical during production.
        extra = ["review_group", "verify_review_group", "portrait_four", "series_entry"]
        previous = series_release.TOOLS
        try:
            series_release.TOOLS = previous + extra
            sys.stdout.buffer.write(series_release.freeze(scopes, reviewer))
        finally:
            series_release.TOOLS = previous


if __name__ == "__main__":
    main()
