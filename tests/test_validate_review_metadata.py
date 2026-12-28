"""Exercise synthetic Git histories without S3 access, actions or image bytes."""
import copy
import os
from pathlib import Path
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from new_book_portraits import blob, encoded
from series_protocol import BUCKET, ACCOUNT, REGION
from validate_review_metadata import digest, git, producer
import validate_review_metadata as gate
from verify_series_asset import ROLE

SCOPE = "20261227-joshua-fixture"
BASE = "production/portraits/" + SCOPE
KEYS = "production/portraits/keys/" + SCOPE + "/"
PEOPLE = ["person-" + str(i) for i in range(8)]
REG = "art-direction/character-registry/joshua-v1.json"
STAMP = "2026-12-27T01:00:00+00:00"


def put(path, doc):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(doc))
    return digest(path.read_bytes())


def commit(subject):
    git("add", "-A")
    git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", subject)
    return git("rev-parse", "HEAD")


def release(grouped):
    put(gate.media_guard.MARKER, {})
    put("production/portraits/ledger.json", dict(assignments={}))
    people = {p: dict(profile=dict(version=1), name=p, anchors=["Joshua 1:1"]) for p in PEOPLE}
    put(REG, dict(people=people))
    rows = [dict(person_id=p, registry=REG, registry_blob=blob(Path(REG).read_bytes()), name=p,
                 profile_pointer="/people/"+p+"/profile", reference="Joshua 1:1", prompt=p) for p in PEOPLE]
    prefix = "docs/portrait-authorizations/" + SCOPE
    auth, inputs = prefix + ".json", prefix + "-inputs.json"
    put(auth, dict(id=SCOPE, max_calls=8, per_person=1, batch=[dict(book="joshua", registry=REG, ids=PEOPLE)]))
    put(inputs, dict(groups=[rows]))
    review = dict(scope=SCOPE, decision="approved", reviewer="fixture",
                  authorization_blob=blob(Path(auth).read_bytes()), inputs_blob=blob(Path(inputs).read_bytes()))
    put(BASE + "/review.json", review)
    put(BASE + "/storage-plan.json", dict(review, creatives={p:dict(stage_id="adult", creative_version=1)
                                                           for p in PEOPLE}))
    pins = {p:digest(Path(p).read_bytes()) for p in (auth, inputs, REG, BASE+"/review.json", BASE+"/storage-plan.json")}
    names = ["series_protocol", "series_producer", "series_policy", "verify_series_asset", "series_sheet"]
    if grouped:
        names += ["review_group", "verify_review_group", "portrait_four"]
    for name in names:
        path = "scripts/" + name + ".py"
        pins[path] = put(path, {})
    files = [p+"-key" for p in PEOPLE] + ["comparison", "preview"]
    sha = put(BASE+"/batch-release.json", dict(scope=SCOPE, decision="approved", new_portraits=PEOPLE,
                per_run_ceiling=24, max_new_calls=8, per_person=1, derived=files, pins=pins))
    put(producer.ACTIVE, dict(schema=1, decision="approved", purpose="read-verified-originals",
        packets=[dict(scope=SCOPE, release_sha256=sha, members=[[p, "adult", 1] for p in PEOPLE])]))
    commit("Freeze release")
    return producer.load(SCOPE)


def request(index, asset, source, sha, item, group):
    uid = str(uuid.uuid4())
    req = dict(schema=1, purpose="production-asset-upload", request_id=uid, asset=asset,
               source_commit=source, source_sha256=sha, nonce=f"{index+100:064x}",
               **{k:item[k] for k in ("sha256", "size", "content_type")})
    fields = dict(version_id=f"version{index}", issuer_run=group+1000,
                  issuer_commit=f"{group+1:040x}", ticket_sha256=f"{index+300:064x}")
    wrapper = dict(schema=1, purpose="verify-production-asset", request=req, s3_request_id=f"REQ{index}", **fields)
    pin = put(producer.REQUESTS + uid + ".json", wrapper)
    return dict(status="verified", account=ACCOUNT, region=REGION, role=ROLE, bucket=BUCKET,
                key=item["key"], bytes=item["size"], sha256=item["sha256"], content_type=item["content_type"],
                request_id=uid, encryption="AES256", unversioned_head_denied=True, source_commit=source,
                source_sha256=sha, verification_run=group+2000, verification_request_sha256=pin, **fields)


def originals(packet, rows, width):
    charges, members = [], []
    subject = "S3 four - " if width == 4 else "S3 pair - "
    for i, person in enumerate(PEOPLE):
        if i % width == 0:
            for p in PEOPLE[i:i+width]:
                charge = producer.record(packet, rows, p, STAMP)
                charges.append(charge)
                put(f"{BASE}/charges/{p}.json", charge)
            source = commit(subject + "Charge")
        path = f"{BASE}/charges/{person}.json"
        pin = digest(Path(path).read_bytes())
        item = dict(key=charges[i]["storage"]["key"], sha256=digest(person.encode()), size=33, content_type="image/png")
        asset = dict(kind="portrait", person_id=person, stage_id="adult", creative_version=1, scope=SCOPE)
        result = request(i, asset, source, pin, item, i)
        result["verification_commit"] = commit(subject + "Verify")
        original = {k:result[k] for k in ("key", "sha256", "version_id", "bytes", "content_type", "bucket")}
        original.update(backend="s3")
        receipt = f"{BASE}/receipts/{person}.json"
        sha = put(receipt, dict(schema=1, person_id=person, profile_version=1, dispatch_id=charges[i]["dispatch_id"],
            charge_sha256=pin, original=original, verification=result, owner_review="pending", saved_at=STAMP,
            origin_url="https://github.com/bentlema/bible-visual-guide/commit/"+source))
        commit(subject + "Save")
        members.append(dict(person_id=person, name=person, reference="Joshua 1:1", original=original,
                            receipt=dict(path=receipt, sha256=sha), charge=dict(path=path, sha256=pin)))
    return charges, members


def push(kind, doc):
    put(KEYS + gate.FILES[kind], doc)
    before = git("rev-parse", "HEAD")
    head = commit("S3 review - " + kind + " " + SCOPE)
    return dict(gate.CONTEXT, PUSH_BEFORE=before, GITHUB_SHA=head)


class ReviewMetadata(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(directory.name)
        git("init", "-q")

    def sequence(self, grouped, inherited=False):
        packet, rows = release(grouped)
        charges, members = originals(packet, rows, 4 if grouped else 2)
        if inherited:
            # A rollout branch starts at four saves. Main advances, then the
            # rollout inherits the other four saves before its PR merges.
            branch = git("branch", "--show-current")
            fork = git("log", "-1", "--format=%H", "HEAD", "--", BASE + "/receipts/person-3.json")
            git("checkout", "-qb", "rollout", fork)
            put("unrelated.json", {})
            commit("Unrelated tooling")
            merge = ("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                     "merge", "-q", "--no-ff", "--no-edit")
            git(*merge, branch)
            inherited_head = git("rev-parse", "HEAD")
            git("checkout", "-q", branch)
            git(*merge, "rollout")
            for path in (BASE + "/charges", BASE + "/receipts", producer.REQUESTS):
                self.assertIn(inherited_head, git("rev-list", "--full-history", "HEAD", "--", path).splitlines())
                self.assertEqual(git("ls-tree", inherited_head, "--", path),
                                 git("ls-tree", inherited_head + "^2", "--", path))
        files = []
        for name in packet.FILES:
            ext, mime = ("jpg","jpeg") if name == "comparison" else ("png","png")
            files.append(dict(key=f"people/comparison-keys/joshua/{SCOPE}/{name}/v001/original.{ext}",
                              size=99, sha256=digest(name.encode()), content_type="image/" + mime))
        plan = dict(schema=1, packet_id=SCOPE, source_commit=git("rev-parse","HEAD"), members=members, assets=files)
        env = push("plan", plan)
        self.assertEqual(gate.validate(env), ("plan", SCOPE))
        if inherited:
            return
        for bad in (dict(GITHUB_EVENT_NAME="pull_request"), dict(GITHUB_ACTOR_ID="1"),
                    dict(PUSH_BEFORE="0"*40), dict(GITHUB_RUN_ATTEMPT="2")):
            with self.assertRaises(ValueError):
                gate.validate({**env, **bad})
        source, sha = env["GITHUB_SHA"], digest(encoded(plan))
        saved = []
        for start in range(0,10,4 if grouped else 1):
            batch = []
            for i in range(start, min(10,start + (4 if grouped else 1))):
                asset = dict(kind="comparison", packet_id=SCOPE, book="joshua",
                             asset_id=packet.FILES[i], creative_version=1)
                batch.append(request(8+i, asset, source, sha, files[i], 8+start))
            head = commit(f"Verify review group {SCOPE} {start}" if grouped else "Verify review asset")
            for row in batch:
                row["verification_commit"] = head
                saved.append(dict(files[len(saved)], verification=row, bucket=BUCKET, version_id=row["version_id"]))
        receipt = dict(schema=1, scope=SCOPE, source_commit=plan["source_commit"], asset_plan_sha256=sha,
                       members=members, assets=saved, owner_review="pending")
        env = push("receipt", receipt)
        self.assertEqual(gate.validate(env), ("receipt", SCOPE))
        against = env["GITHUB_SHA"]
        decisions = []
        for charge, member in zip(charges, members):
            fields = ("person_id","name","registry","registry_blob","profile_pointer","reference",
                      "prompt_sha256","dispatch_id")
            pin = dict(member["receipt"], bytes=Path(member["receipt"]["path"]).stat().st_size)
            decisions.append(dict({k:charge[k] for k in fields}, decision="owner_approved_likeness",
                profile_version=1, creative_version=1, stage_id="adult", original=member["original"], receipt=pin))
        evidence = dict(owner="Mark Bentley", date="2026-12-27", quote="I approve all eight portraits.",
            channel="synthetic fixture", people=PEOPLE, review_commit=against,
            sheet_sha256=files[8]["sha256"], preview_sha256=files[9]["sha256"])
        raw = encoded(receipt)
        doc = dict(scope=SCOPE, verified_against=against, evidence=evidence, decisions=decisions,
                   packet_receipt=dict(path=KEYS+"receipt.json", sha256=digest(raw)))
        self.assertEqual(gate.validate(push("approve", doc)), ("approve", SCOPE))
        for bad in (dict(verified_against=source), dict(decisions=decisions[:-1]),
                    dict(evidence=dict(evidence, quote="Do not approve")),
                    dict(evidence=dict(evidence, preview_sha256="1"*64)),
                    dict(decisions=[dict(decisions[0], creative_version=True)] + decisions[1:])):
            with self.assertRaises(ValueError):
                gate.approval(packet, against, plan, charges, raw, {**doc, **bad})
        duplicate = copy.deepcopy(receipt)
        duplicate["assets"][3]["verification"]["sha256"] = "0"*64
        with self.assertRaises(ValueError):
            gate.check_receipt(packet, encoded(plan), source, plan, duplicate,
                               gate.transaction_recovery.guide_requests(packet), grouped)
        put("production/portraits/keys/prior/owner-hold.json", dict(decisions=[decisions[0]]))
        with self.assertRaises(ValueError):
            gate.prior_decisions(packet, plan)

    def test_pair_and_single_requests(self):
        self.sequence(False)

    def test_four_portraits_and_grouped_requests(self):
        self.sequence(True)

    def test_paired_plan_after_inherited_main_saves(self):
        self.sequence(False, inherited=True)

    def test_four_portrait_plan_after_inherited_main_saves(self):
        self.sequence(True, inherited=True)

    def test_unsafe_metadata(self):
        put(gate.media_guard.MARKER, {})
        commit("base")
        with self.assertRaises(ValueError):
            gate.event(push("approve", {"source": "X-Amz-Signature=example"}))

    def test_mixed_or_replacement(self):
        put(gate.media_guard.MARKER, {})
        commit("base")
        put("unrelated.json", {})
        with self.assertRaises(ValueError):
            gate.event(push("plan", {}))
        with self.assertRaises(ValueError):
            gate.event(push("plan", {"edited":True}))
