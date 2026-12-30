"""Review the Guide's image pipeline without accessing the private Terraform repository."""

import ast
import re
import subprocess
import sys
from pathlib import Path

DOC = "docs/architecture/image-gen.md"
PIPELINE = "tools/image_gen/pipeline.py"
ADAPTERS = {
    "scripts/series_policy.py",
    "scripts/series_protocol.py",
    "scripts/new_book_portraits.py",
    "scripts/portrait_targets.py",
}
REVIEW = "Diagram review — "


def check_diagrams(text, stages):
    table = text.partition("| Queue, with sandbox prefix")[2].split("\n\n", 1)[0]
    tables = re.findall(r"^\| `([^`]+)` \|", table, re.M)
    if tables != list(stages):
        raise ValueError(f"Match the queue table in {DOC} to STAGES in {PIPELINE}.")
    blocks = re.findall(r"^```mermaid\n(.*?)^```$", text, re.M | re.S)
    if len(blocks) != text.count("```mermaid"):
        raise ValueError(f"Close the Mermaid blocks in {DOC}.")
    labels = [stage.replace("-", " ") for stage in stages]
    flows = [block for block in blocks if block.startswith("flowchart ")]

    def queues(flow):
        names = re.findall(r'\["([^"]+)"\]', flow)
        return [name.lower() for name in names if name.lower() in labels]

    if not any(queues(flow) == labels for flow in flows):
        raise ValueError("Keep the Mermaid flowchart queue labels in worker order.")
    if not any(block.startswith("stateDiagram-v2") and "AwaitRelease --> Incoming" in block
               for block in blocks):
        raise ValueError("Keep the writer handover and release gate in Mermaid.")
    files = re.findall(
        r"\]\(https://github\.com/bentlema/terraform/blob/[^)\s]+/aws/render/([^/#)\s]+)(?:#[^)]+)?\)", text
    )
    missing = {"overview.svg", "infrastructure.svg", "production.svg", "PRODUCTION.md"} - set(files)
    if missing:
        raise ValueError(f"Restore the private Terraform links in {DOC}: {sorted(missing)}")


def affects_pipeline(path):
    return path in ADAPTERS or (
        path.startswith("tools/image_gen/") and path.endswith(".py")
        and not Path(path).name.startswith("test_") and Path(path).name != "check_architecture.py"
    )


def check_change(changed, patch):
    if not any(affects_pipeline(path) for path in changed):
        return
    prefix = "+" + REVIEW
    if not any(line.startswith(prefix) and line[len(prefix):].strip() for line in patch.splitlines()):
        raise ValueError(f"Add a '{REVIEW}…' line to {DOC} explaining what changed or why the diagrams still apply.")


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def revisions(base, event):
    if event == "pull_request":
        yield base, "HEAD"
        return
    have_base = base.strip("0") and subprocess.run(
        ["git", "cat-file", "-e", base], stderr=subprocess.DEVNULL
    ).returncode == 0
    span = f"{base}..HEAD" if have_base else "HEAD"
    for line in git("rev-list", "--first-parent", "--parents", span, "--").splitlines():
        revision, *parents = line.split()
        if not parents:
            break
        yield parents[0], revision
        if not git("ls-tree", "--name-only", parents[0], "--", "tools/image_gen/check_architecture.py"):
            break


def main(base, event):
    # Read the declared stage order without loading the AWS SDK or running worker code.
    statements = ast.parse(Path(PIPELINE).read_text(encoding="utf-8")).body
    stages, = [
        ast.literal_eval(s.value) for s in statements
        if isinstance(s, ast.Assign) and ast.unparse(s.targets[0]) == "STAGES"
    ]
    check_diagrams(Path(DOC).read_text(encoding="utf-8"), stages)
    for parent, revision in revisions(base, event):
        diff = ["diff", "--no-renames", parent, revision]
        changed = git(*diff, "--name-only", "-z", "--").split("\0")
        patch = git(*diff, "-U0", "--", DOC) if DOC in changed else ""
        try:
            check_change(changed, patch)
        except ValueError as error:
            raise SystemExit(f"{revision} — {error}") from None
    print("Guide queue order, handover, documentation review and Terraform link names verified.")


if __name__ == "__main__":
    main(*sys.argv[1:])
