"""Compare inventory visibility with editorial proposals using a trusted dashboard checkout."""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory


def sibling_review(edges):
    """Flag pairs for review without inferring kinship or changing ancestry."""
    parents = {}
    pairs = Counter()
    children = {}
    for edge in edges:
        if edge.get("certainty") != "recorded":
            continue
        a, b = edge["source"]["id"], edge["target"]["id"]
        if edge["type"] == "parent_of":
            parents.setdefault(b, set()).add(a)
            children.setdefault(a, {})[b] = edge.get("evidence")
        elif edge["type"] in ("sibling_of", "twin_of"):
            pairs[tuple(sorted((a, b)))] += 1

    def reaches(child, ancestor):
        todo = [child]
        visited = set()
        while todo:
            current = todo.pop()
            if current == ancestor:
                return True
            if current not in visited:
                visited.add(current)
                todo.extend(parents.get(current, ()))
        return False

    # Either parent may supply a shared citation. Count an unordered pair once.
    candidates, same = set(), set()
    for family in children.values():
        for a, b in combinations(sorted(family), 2):
            if (a, b) in pairs:
                continue
            candidates.add((a, b))
            if family[a] and family[a] == family[b]:
                same.add((a, b))

    return dict(shared_parent_candidates=len(candidates), same_evidence=len(same),
                pairs=len(pairs), repeated_pairs=sum(n > 1 for n in pairs.values()),
                parent_chain_overlap=sum(reaches(a, b) or reaches(b, a) for a, b in pairs))


def projected_counts(project, roster, proposed, appearances):
    def project_ids(ids):
        return project([dict(id=key, history=[]) for key in sorted(ids)])

    visible = project_ids(roster)
    expanded = project_ids(roster | proposed)
    pending = Counter()
    held = possible = 0
    for edge in expanded:
        absent = {edge[side]["id"] for side in ("source", "target")} - roster
        if absent:
            held += 1
            possible += edge.get("certainty") == "possible"
            pending.update(absent)
    if len(expanded) != len(visible) + held:
        raise ValueError("dashboard projection count mismatch")
    return dict(sibling_review=sibling_review(expanded), visible=len(visible), held=held, possible_within_held=possible,
                proposed_endpoints=len(pending),
                proposed_cast_appearances=sum(appearances[k] for k in pending),
                held_by_endpoint=sorted(pending.values(), reverse=True))


def run(pce, inventory, snapshot):
    from relationships import relationships
    from portrait_audit import HERE, audit

    with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
        export = Path(temp) / "sections.json"
        audit(pce, inventory, snapshot, export)
        books = json.loads(export.read_text(encoding="utf8"))["books"]
    appearances = Counter(key for scenes in books.values()
                          for scene in scenes for key in scene[4])
    roster = {r["id"] for r in json.loads(inventory.read_text(encoding="utf8"))["characters"]}
    register = json.loads((HERE / "family-review.json").read_text(encoding="utf8"))
    proposed = {r["id"] for r in register["proposals"]}
    print(json.dumps(projected_counts(relationships, roster, proposed, appearances), indent=2))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
