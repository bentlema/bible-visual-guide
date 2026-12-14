"""Local qualification publisher. Only the coordinator owns the journal namespace and key."""
import hashlib
import hmac
import json
import re
import subprocess

from portrait_sibling_guard import canonical, ledger, require


def git(root, *args, data=None):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args], input=data)


def journal_ref(head):
    require(re.fullmatch("[0-9a-f]{40}", head), "Invalid commit")
    return "refs/portrait-qualification/journal/" + head


def publish(root, parent, head, identity, expected_row, key):
    """Atomically advance a disposable ref and attest an independently validated transition."""
    ref = journal_ref(head)
    require(len(key) >= 32, "Short journal key")
    require(git(root, "show", "-s", "--format=%P", head).decode().strip() == parent,
            "Unexpected parent")
    actual = ledger(root, head)["assignments"][identity]
    require(canonical(actual) == canonical(expected_row), "Unexpected committed row")
    payload = canonical([parent, head, identity, expected_row]).encode()
    tag = hmac.new(key, payload, hashlib.sha256).hexdigest().encode()
    blob = git(root, "hash-object", "-w", "--stdin", data=tag + b"\n" + payload).decode().strip()
    transaction = (f"update refs/portrait-qualification/head {head} {parent}\n"
                   f"create {ref} {blob}\n")
    git(root, "update-ref", "--stdin", data=transaction.encode())


def read_journal(root, heads, key):
    require(len(key) >= 32, "Short journal key")
    records = {}
    for head in heads:
        raw = git(root, "cat-file", "blob", journal_ref(head))
        tag, payload = raw.split(b"\n", 1)
        expected = hmac.new(key, payload, hashlib.sha256).hexdigest().encode()
        require(hmac.compare_digest(tag, expected), "Journal authentication failed")
        parent, signed_head, identity, row = json.loads(payload)
        require(signed_head == head and git(root, "show", "-s", "--format=%P", head)
                .decode().strip() == parent, "Journal commit mismatch")
        records[head] = (identity, row)
    return records
