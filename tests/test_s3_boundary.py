"""In-memory Git snapshots. No network, image files or AWS credentials."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_s3_boundary as b


class BoundaryTests(unittest.TestCase):
    def put(self, path, value):
        data = value if isinstance(value, bytes) else json.dumps(value).encode()
        digest = b.sha(data)
        self.head[path] = ("100644", digest[:40])
        self.objects[digest[:40]] = data
        return dict(path=path, sha256=digest, bytes=len(data))

    def setUp(self):
        self.head, self.objects = {}, {}
        self.ids = [f"person-{i}" for i in range(8)]
        self.put("historical.png", b"baseline")
        self.old = self.head.copy()
        self.put(b.REGISTRY, {"people": {p: {"profile": {"version": 1, "appearance": {
            "apparent_stage_and_build": "Adult reference stage; fixture"}}} for p in self.ids}})
        self.rows = [dict(person_id=p, name=p, reference="Numbers", prompt=p,
                          profile_pointer=f"/people/{p}/profile", registry=b.REGISTRY,
                          registry_blob=self.head[b.REGISTRY][1]) for p in self.ids]
        self.put(b.AUTH+".json", dict(batch=[dict(ids=self.ids)]))
        self.put(b.AUTH+"-inputs.json", dict(groups=[self.rows]))
        self.put(b.PACKET+"/review.json", dict(scope=b.SCOPE, decision="approved",
                 authorization_blob=self.head[b.AUTH+".json"][1], inputs_blob=self.head[b.AUTH+"-inputs.json"][1]))
        self.trusted = self.head.copy()
        self.members = []
        self.index = b.KEYS+"/receipt.json"

    def packet(self, n=8, review=True):
        # Only short signature-shaped sentinels, never actual encoded pictures.
        def image(path):
            sig = b"\xff\xd8\xff" if path.endswith(".jpg") else b"\x89PNG\r\n\x1a\n"
            return self.put(path, sig + path.encode())

        for row in self.rows[:n]:
            p = row["person_id"]
            dispatch = f"{b.SCOPE}-{p}-v1"
            charge = self.put(f"{b.PACKET}/charges/{p}.json", dict(row, scope=b.SCOPE,
                              dispatch_id=dispatch, prompt_sha256=b.sha(p.encode())))
            original = image(f"{b.PACKET}/originals/{p}.png")
            receipt = self.put(f"{b.PACKET}/receipts/{p}.json", dict(person_id=p, profile_version=1,
                               dispatch_id=dispatch, charge_sha256=charge["sha256"], original=original))
            self.members.append(dict(person_id=p, name=p, reference="Numbers", original=original,
                                     charge=charge, receipt=receipt))
        self.source = self.head.copy()
        if review:
            for m in self.members:
                name = m["person_id"]+"-key.png"
                m.update(key=name, key_sha256=image(b.KEYS+"/"+name)["sha256"])
            self.packet_index = dict(scope=b.SCOPE, source_commit="a"*40, members=self.members)
            for field, name in (("preview", "preview.png"), ("comparison", "comparison.jpg")):
                self.packet_index[field] = dict(image(b.KEYS+"/"+name), path=name)
            self.put(self.index, self.packet_index)

    def check(self):
        trees = {b.COMPLETED:self.trusted, b.BASE:self.old, b.RECONCILED:self.trusted, "a"*40:self.source, "b"*40:self.head}
        def git(*args):
            if args[0] == "merge-base":
                return b""
            self.assertEqual(args[:2], ("cat-file", "blob"))
            return self.objects[args[2]]
        with patch.object(b,"tree",side_effect=trees.__getitem__), patch.object(b,"git",side_effect=git), \
             patch.object(b,"baseline",return_value=({"historical.png"}, set(), {b.sha(b"baseline")})):
            return b.inspect("b"*40)

    def test_pending_and_unresolved_never_emit_partial_inventory(self):
        self.packet(3, False)
        result = self.check()
        self.assertEqual((result["verified_originals"], len(result["missing_review"])), (3, 11))
        self.assertEqual(result["uncharged"], self.ids[3:])
        self.assertNotIn("images", result)
        del self.head[self.members[1]["receipt"]["path"]]
        self.assertEqual(self.check()["unresolved"], [self.ids[1]])

    def test_completed_pins(self):
        review = b.PACKET+"/review.json"
        roster = b.PACKET+"/roster.json"
        previous = {review: "early", roster: "early", b.CATALOG: "original"}
        final = {review: "late", roster: "late", b.CATALOG: "changed"}
        pins = b.packet_snapshot(previous, final, final)
        self.assertEqual(pins, {review: "late", roster: "late", b.CATALOG: "original"})
        for path in (review, roster):
            with self.assertRaisesRegex(ValueError, "Completed packet"):
                b.packet_snapshot(previous, final, dict(final, **{path:"other"}))

    def test_complete(self):
        self.packet()
        result = self.check()
        self.assertEqual(result["status"], "ready_for_migration_review")
        self.assertEqual(len({x["key"] for x in result["images"]}), 18)
        self.assertEqual(result["images"][0]["key"], "people/individuals/person-0/adult/v001/original.png")
        self.assertEqual(result["images"][-2]["key"],
                         f"people/comparison-keys/numbers/{b.SCOPE}/comparison/v001/original.jpg")

    def test_changed_extra_or_missing(self):
        self.packet()
        for path in ("historical.png", "other.PNG", "binary.txt", self.members[0]["original"]["path"],
                     self.members[0]["charge"]["path"], b.KEYS+"/preview.png", b.KEYS+"/comparison.jpg"):
            with self.subTest(path=path), patch.dict(self.head):
                self.put(path, b"changed\0data")
                with self.assertRaises(ValueError):
                    self.check()
        del self.head[b.KEYS+"/comparison.jpg"]
        self.assertEqual(self.check()["status"], "pending")

    def test_member_pins_source_and_duplicate(self):
        self.packet()
        path = self.members[1]["original"]["path"]
        with patch.dict(self.source):
            self.source[path] = ("100644", "0"*40)
            with self.assertRaises(ValueError): self.check()
        with patch.dict(self.head):
            self.head[path] = self.head[self.members[0]["original"]["path"]]
            with self.assertRaisesRegex(ValueError, "duplicate"): self.check()
        self.members[0]["key_sha256"] = "0"*64
        self.put(self.index, self.packet_index)
        with self.assertRaisesRegex(ValueError, "member"): self.check()

    def test_registry_stage_requires_evidence(self):
        self.packet()
        data = json.loads(self.objects[self.head[b.REGISTRY][1]])
        data["people"][self.ids[0]]["profile"]["appearance"]["apparent_stage_and_build"] = "Unknown"
        self.objects[self.head[b.REGISTRY][1]] = json.dumps(data).encode()
        with self.assertRaisesRegex(ValueError, "stage"): self.check()

    def test_missing_baseline_shards_stop(self):
        with self.assertRaisesRegex(ValueError, "shard"):
            b.baseline(self.head, self.trusted, None)


if __name__ == "__main__":
    unittest.main()
