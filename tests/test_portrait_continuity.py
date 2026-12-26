import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import portrait_continuity as pc


class Continuity(unittest.TestCase):
    def setUp(self):
        self.cat = pc.read(pc.CATALOG / "numbers.json")
        self.ids = [e[k].split("/")[1] for e in self.cat["links"][1:5] for k in ("child", "parent")]
        self.scope = "20261226-numbers-fixture"
        self.doc = dict(scope=self.scope, groups=[[dict(person_id=k, prompt="Portrait " + k,
            reference=pc.profile("numbers/" + k)["anchors"][0]) for k in self.ids]])

    def test_all_catalog_examples(self):
        for file in pc.CATALOG.glob("*.json"):
            catalog = pc.read(file)
            pc.validate_graph(catalog["links"])
            for key in catalog["people"]:
                self.assertIn(pc.MARK, pc.direction(key, catalog))

    def test_first_four_pairs(self):
        reviewed = pc.prepare(self.doc)
        self.assertNotIn("continuity", self.doc)
        for i, edge in enumerate(self.cat["links"][1:5]):
            prompts = [r["prompt"] for r in reviewed["groups"][0][2*i:2*i+2]]
            self.assertTrue(all(edge["trait"] in p for p in prompts))
            self.assertNotEqual(*prompts)
        with self.assertRaises(ValueError):
            pc.prepare(reviewed)

    def test_two_parents_and_distinct_siblings(self):
        cat = pc.read(pc.CATALOG / "genesis.json")
        a,b = [pc.direction("genesis/"+p,cat) for p in ("ephraim","manasseh")]
        self.assertEqual(a.count("Subtle family cue:"),2)
        self.assertNotEqual(a,b)

    def test_wrong_ammihud_and_cycle(self):
        link = copy.deepcopy(self.cat["links"][0])
        link["parent"] = "numbers/ammihud-father-of-pedahel"
        with self.assertRaises(ValueError):
            pc.validate_graph([link])
        pair = self.cat["links"][0]
        with self.assertRaises(ValueError):
            pc.validate_graph([pair, dict(pair, child=pair["parent"], parent=pair["child"])])

    def test_tampering(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(pc,"AUTH",Path(temp)):
            f = Path(temp)/(self.scope+"-inputs.json")
            doc = pc.prepare(self.doc)
            f.write_text(json.dumps(doc))
            self.assertEqual(pc.check(self.scope),doc)
            doc["groups"][0][1]["prompt"] += " changed"
            f.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):
                pc.check(self.scope)

    def test_exact_approved_version(self):
        folder = "20261222-numbers-asriel-tahan"
        row = pc.read(Path("production/portraits/keys")/folder/"owner-decisions.json")["decisions"][0]
        pin = dict(row["original"],packet=folder)
        self.assertEqual(pc.reference("numbers/asriel",pin),row["original"])
        with self.assertRaises(ValueError):
            pc.reference("numbers/asriel",dict(pin,version_id="wrong"))

    def test_private_comparison(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(pc,"AUTH",Path(temp)), \
                patch("series_producer.verify_saved",return_value={"sha256":pc.digest(b"fixture")}):
            root = Path(temp)
            (root/(self.scope+"-inputs.json")).write_text(json.dumps(pc.prepare(self.doc)))
            for key in self.ids:
                (root/(key+".png")).write_bytes(b"fixture")
            pc.gallery(self.scope, root)
            page = root/"family-review.html"
            self.assertEqual(page.read_text().count("<figure>"),8)
            self.assertEqual(page.read_text().count("<h2>"),4)
            (root/(self.ids[0]+".png")).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                pc.gallery(self.scope,root)

    def test_lookup_only_approved_relative(self):
        edge = {"parent":"numbers/asriel","child":"numbers/"+self.ids[0]}
        original = pc.read
        def reader(path):
            if path == pc.CATALOG / "numbers.json":
                return {"links":[edge]}
            return original(path)
        with tempfile.TemporaryDirectory() as tmp, patch.object(pc,"read",reader):
            row, = pc.references(self.doc, Path(tmp))
            source, = row["candidates"]
            self.assertFalse(source["local_verified"])
            (Path(tmp)/(source["visual"]["sha256"]+".png")).write_bytes(b"bad")
            with self.assertRaises(ValueError):
                list(pc.references(self.doc, Path(tmp)))

    def test_missing_review(self):
        doc = copy.deepcopy(self.doc)
        doc["groups"][0][0]["person_id"] = "nobah"
        with self.assertRaises(KeyError):
            pc.prepare(doc)

    def test_no_external_parent_when_all_four_in_roster(self):
        roster, candidates = pc.parent_roster(self.doc)
        self.assertEqual(candidates, [])
        self.assertEqual(roster["children"], self.ids)

    def test_external_parent_and_changed_order(self):
        doc = copy.deepcopy(self.doc)
        extra = self.cat["links"][5]["child"].split("/")[1]
        doc["groups"][0][1] = dict(person_id=extra,prompt="Other child",
                                    reference=pc.profile("numbers/"+extra)["anchors"][0])
        roster, candidates = pc.parent_roster(doc)
        self.assertEqual(candidates, sorted([self.cat["links"][i]["parent"] for i in (1,5)]))
        with tempfile.TemporaryDirectory() as tmp, patch.object(pc, "AUTH", Path(tmp)):
            f = Path(tmp)/(self.scope+"-parents.json")
            f.write_text(json.dumps(roster))
            (Path(tmp)/(self.scope+"-inputs.json")).write_text(json.dumps(pc.prepare(doc)))
            pc.check(self.scope)
            roster["children"].reverse()
            f.write_text(json.dumps(roster))
            with self.assertRaisesRegex(ValueError, "roster changed"):
                pc.check(self.scope)
