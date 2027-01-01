"""Offline checks for the preliminary cross-book prompt register."""

import sys
import unittest
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bible_prompts as bible


class ResearchTests(unittest.TestCase):
    def test_disputed_fathers_do_not_shape_second_samuel_portraits(self):
        def person(slug):
            return {
                "id": "2-samuel/" + slug,
                "name": slug.title(),
                "stage": "adult",
                "kind": "named",
                "ref": "2Sa 3:2",
                "detail": "A narrow chin and straight eyebrows.",
                "note": "Preserve this editorial note.",
                "family": {"father": ["book/parent", "2Sa 3:2"]},
            }

        books = {"2Sa": {"name": "2 Samuel"}, "1Ch": {"name": "1 Chronicles"}}
        for slug in (
            "ittai",
            "adino",
            "paarai",
            "bani-2-samuel-23-36",
            "hanun-2-samuel-10-1",
            "shobi",
        ):
            with self.subTest(slug=slug):
                row = person(slug)
                original = deepcopy(row)
                self.assertIn("father", row["family"])
                draft = bible.brief(row, row, row, books)
                bible.suggest_stages({"frontal": draft}, {})
                self.assertEqual(row, original)
                self.assertFalse(draft["parents"])
                self.assertFalse(draft["artistic_weights"])
                self.assertNotIn("family_references", draft)
                self.assertNotIn("reference_stages", draft)
                self.assertIn("1 Chronicles", draft["family_question"])
                self.assertIn(row.get("note", ""), draft["editorial_note"])
                neutral = bible.brief(row, dict(row, family={}), row, books)
                self.assertEqual(draft["prompt"], neutral["prompt"])
                digest = sha256(draft["prompt"].encode()).hexdigest()
                self.assertEqual(digest, draft["prompt_sha256"])
        row = person("amnon-davids-firstborn")
        row["family"]["mother"] = ["book/mother", "2Sa 3:2"]
        draft = bible.brief(row, row, row, books)
        self.assertEqual(set(draft["parents"]), {"father", "mother"})

    def test_jeshua_keeps_jozadak_evidence_without_assuming_jehozadak(self):
        row = {
            "id": "ezra/jeshua-the-high-priest",
            "name": "Jeshua",
            "kind": "named",
            "stage": "adult",
            "ref": "Ezr 3:2",
            "detail": "A narrow chin and straight eyebrows.",
            "family": {"father": ["1-chronicles/jehozadak-father-of-jeshua", "Ezr 3:2"]},
        }
        original = deepcopy(row)
        draft = bible.brief(row, row, row, {"Ezr": {"name": "Ezra"}})
        self.assertEqual(row, original)
        self.assertFalse(draft["parents"])
        self.assertFalse(draft["artistic_weights"])
        self.assertIn("Jozadak", draft["family_question"])
        self.assertIn("Jehozadak", draft["family_question"])
        self.assertNotIn("family_references", draft)

    def test_parent_review_preserves_other_roles_and_checks_jeshua(self):
        row = {
            "id": "2-kings/the-widows-son-who-reported-that-the-vessels-had-run-out",
            "name": "The widow’s son",
            "kind": "unnamed",
            "stage": "child",
            "ref": "2Ki 4:6",
            "detail": "A narrow chin and straight eyebrows.",
            "family": {
                "father": ["book/husband", "2Ki 4:1"],
                "mother": ["book/widow", "2Ki 4:6"],
            },
        }
        draft = bible.brief(row, row, row, {"2Ki": {"name": "2 Kings"}})
        self.assertEqual(draft["parents"], {"mother": "book/widow"})
        self.assertEqual(draft["family_references"], {"mother": "2 Kings 4:6"})
        self.assertIn("inferred", draft["family_question"])
        bible.suggest_stages(
            {"frontal": draft}, {"book/widow": {"name": "Widow", "frontal": None}}
        )
        self.assertIn("inferred", draft["family_question"])
        self.assertIn("Widow", draft["family_question"])
        for key in ("1-chronicles/jaasiel", "1-chronicles/hebron", "1-chronicles/ezri"):
            self.assertIn(key, bible.PATERNITY_REVIEW)

        intake = {
            "id": "nehemiah/joiakim-nehemiah-12-10",
            "family": {"father": ["nehemiah/jeshua-nehemiah-8-7", "Ne 12:10"]},
        }
        original = deepcopy(intake)
        self.assertEqual(
            bible.corrected_family(intake)["father"],
            ["ezra/jeshua-the-high-priest", "Ne 12:26"],
        )
        self.assertEqual(intake, original)

    def test_distinct_birth_references_for_bathshebas_children(self):
        books = {"2Sa": {"name": "2 Samuel"}}
        for slug, verse in (
            ("the-first-child-of-david-and-bathsheba", "12:15"),
            ("solomon-son-of-david", "12:24"),
        ):
            row = {
                "id": "2-samuel/" + slug,
                "name": slug.title(),
                "stage": "infant",
                "kind": "named",
                "ref": "2Sa " + verse,
                "detail": "A narrow chin and straight eyebrows.",
                "family": {
                    "mother": ["2-samuel/bathsheba-daughter-of-eliam", "2Sa 12:24"],
                    "father": ["ruth/david", "2Sa " + verse],
                },
            }
            original = deepcopy(row)
            draft = bible.brief(row, row, row, books)
            self.assertEqual(row, original)
            for role in ("mother", "father"):
                self.assertEqual(draft["family_references"][role], "2 Samuel " + verse)
            later = bible.brief(row, row, row, books, after="infant")
            self.assertNotIn("family_references", later)

    def test_reviewed_anchors_do_not_rewrite_research(self):
        row = {
            "ref": "1Ch 6:7",
            "id": "1-chronicles/amariah-1-chronicles-6-7",
            "wording": "Amariah",
            "other": ["Ezr 7:3"],
        }
        original = deepcopy(row)
        self.assertEqual(bible.reviewed_references(row, {}), ["1Ch 6:7"])
        self.assertEqual(row, original)
        self.assertIn("Ezr 7:3", bible.references(row))
        later = dict(row, id="1-chronicles/amariah-1-chronicles-6-11", ref="1Ch 6:11", other=[])
        with self.assertRaises(ValueError):
            bible.reviewed_references(later, {})
        refs = {"Ezr 7:3": "The son of Amariah"}
        self.assertEqual(bible.reviewed_references(later, refs), ["1Ch 6:11", "Ezr 7:3"])

    def test_title_and_namesake_review_preserves_intake(self):
        rows = [
            {"kind": "returning", "id": "genesis/king-of-bela", "ref": "Ps 5:2"},
            {"kind": "returning", "id": "joshua/jabin-king-of-hazor-in-joshua",
             "ref": "Ps 83:9", "name": "Jabin"},
            {"kind": "returning", "id": "judges/sisera", "ref": "Ps 83:9"},
        ]
        original = deepcopy(rows)
        result = list(bible.reviewed_returns(rows))
        self.assertEqual(rows, original)
        self.assertEqual([r["id"] for r in result],
                         ["judges/jabin-king-of-hazor-in-judges", "judges/sisera"])

    def test_word_boundaries_and_unsupported_anchors(self):
        ref = {"Re 2:13": "even in those days wherein Antipas was my faithful martyr"}
        row = {
            "kind": "named",
            "name": "Antipas",
            "ref": "Re 2:13",
            "wording": "Antipas",
            "stage": "adult",
            "detail": "A narrow chin and straight eyebrows.",
        }
        bible.check_anchor(row, ref)
        for changes in [
            {"wording": "Anti"},
            {"other": ["Re 40:1"]},
            {"detail": "Lowered eyes and a solemn expression."},
            {"kind": "question", "note": "Hold"},
        ]:
            with self.assertRaises(ValueError):
                bible.check_anchor({**row, **changes}, ref)

    def test_family_cannot_cross_holds_teaching_roles_or_cycles(self):
        child = {
            "id": "book/child",
            "kind": "named",
            "family": {"father": ["book/parent", "Ac 1:1"]},
        }
        people = {
            key: {"id": key, "state": "draft", "role": "named"}
            for key in ("book/child", "book/parent")
        }
        bible.check_family([child], people)
        for changes in [
            {"state": "held"},
            {"state": "owner-review-only"},
            {"state": "escalated"},
            {"role": "parable"},
            {"frontal": {"parents": {"father": "book/child"}}},
        ]:
            invalid = deepcopy(people)
            invalid["book/parent"].update(changes)
            with self.assertRaises(ValueError):
                bible.check_family([child], invalid)

    def test_questions_cannot_become_age_studies(self):
        row = {
            "ref": "Re 1:9",
            "wording": "John",
            "kind": "question",
            "name": "John",
            "note": "Reconcile identity",
        }
        bible.check_anchor(row, {"Re 1:9": "I John"})
        with self.assertRaises(ValueError):
            bible.check_anchor({**row, "later": []}, {"Re 1:9": "I John"})

    def test_ministry_portrait_remains_distinct_from_event_studies(self):
        row = {
            "id": bible.JESUS,
            "name": "Jesus Christ",
            "kind": "named",
            "ref": "Mt 3:13",
            "wording": "Jesus",
            "detail": "Use natural light and a plain mantle.",
            "stage": "adult",
            "scope": "earthly-ministry",
            "review_authority": "owner-only",
            "art_ref": "Lu 3:23",
        }
        refs = {"Mt 3:13": "Then cometh Jesus", "Lu 3:23": "And Jesus himself"}
        bible.check_anchor(row, refs)
        for changes in [
            {"review_authority": "delegated"},
            {"stage": "infant"},
            {"later": [{}]},
            {"scope": "other"},
        ]:
            with self.assertRaises(ValueError):
                bible.check_anchor({**row, **changes}, refs)

    def test_personal_scenes_require_evidence_and_cannot_grant_release(self):
        row = {
            "id": bible.JESUS,
            "name": "Jesus Christ",
            "kind": "named",
            "ref": "Mt 3:13",
            "wording": "Jesus",
            "detail": "Plain wool at the shoulders.",
            "stage": "adult",
            "scope": "earthly-ministry",
            "review_authority": "owner-only",
            "art_ref": "Lu 3:23",
        }
        refs = {
            "Mt 3:13": "Then cometh Jesus",
            "Lu 3:23": "And Jesus himself",
            "Mt 17:2": "And was transfigured before them",
        }
        example = {
            "scope": "transfiguration",
            "ref": "Mt 17:2",
            "wording": "transfigured",
            "other": [],
            "title": "The Transfiguration",
            "facts": "He was transfigured.",
            "staging": "Mountain slope.",
            "detail": "Show one moment.",
        }
        bible.check_anchor({**row, "scene_studies": [example]}, refs)
        for studies in [
            [example, example],
            [{**example, "scope": "earthly-ministry"}],
            [{**example, "render_authorized": True}],
            [{**example, "wording": "unsupported"}],
            [{**example, "other": ["Mt 99:1"]}],
        ]:
            with self.assertRaises(ValueError):
                bible.check_anchor({**row, "scene_studies": studies}, refs)

    def test_source_rejects_changed_edition(self):
        with self.assertRaises(ValueError):
            bible.scripture(b"Re 22:21 Changed", b"[]")


@unittest.skipUnless(
    all(
        (bible.ROOT / name).is_file()
        for name in (
            "production/portraits/ledger.json",
            "source/data/books.json",
            "source/data/TEXT-PCE.txt",
        )
    ),
    "Use a full Guide checkout for the historical comparison",
)
class CompleteEditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = bible.inv.compile_catalog(bible.ROOT)
        cls.base = deepcopy(base)
        cls.book = bible.extend(base, *bible.sources(bible.ROOT))
        cls.people = {p["id"]: p for p in cls.book["characters"]}

    def test_keep_history_and_prior_drafts(self):
        for prior in self.base["characters"]:
            current = self.people[prior["id"]]
            for field, value in prior.items():
                if field == "later_frontal":
                    self.assertEqual(value, current[field][: len(value)])
                else:
                    self.assertEqual(value, current[field])
        self.assertEqual(630, sum(len(p["portraits"]) for p in self.people.values()))
        self.assertFalse(
            self.book["render_authorized"] or self.book["publication_authorized"]
        )
        self.assertEqual(35, sum(p["state"] == "held" for p in self.people.values()))
        self.assertEqual("2 Samuel 1", self.book["next_chapter"])

    def test_roles_and_scope(self):
        self.assertEqual(
            (66, 1189, 31102),
            (
                len(self.book["books"]),
                self.book["chapters_scanned"],
                self.book["verses_scanned"],
            ),
        )
        self.assertEqual(267, self.book["chapters_reviewed"])
        self.assertEqual(3422, len(self.people))
        self.assertEqual(
            {"named": 2285, "unnamed": 275, "parable": 104},
            Counter(
                p["role"] for p in self.people.values() if p["state"] == "provisional"
            ),
        )
        self.assertEqual(180, len(self.book["questions"]))
        self.assertTrue(
            all(
                p["frontal"] is None
                and not p["portraits"]
                and p["id"] not in self.people
                for p in self.book["questions"]
            )
        )
        self.assertNotIn("Jesus Christ", [p["name"] for p in self.book["questions"]])
        self.assertIn(
            "Antipas",
            self.people["revelation/antipas-faithful-martyr-at-pergamos"]["passage"],
        )

    def test_returning_names_are_searchable_across_all_books(self):
        moses = self.people["exodus/moses"]
        self.assertIn("Deuteronomy 1:1", moses["registry_anchors"])
        self.assertIn("deuteronomy", moses["lookup_books"])
        self.assertEqual(
            29,
            sum(
                "deuteronomy" in p.get("lookup_books", []) for p in self.people.values()
            ),
        )
        self.assertNotIn("deuteronomy/moses", self.people)
        self.assertEqual(
            {b["slug"] for b in self.book["books"]},
            {
                slug
                for p in [*self.people.values(), *self.book["questions"]]
                for slug in p.get("lookup_books", [])
            },
        )

    def test_ministry_is_a_personal_draft_only(self):
        person = self.people[bible.JESUS]
        self.assertEqual("owner-review-only", person["state"])
        self.assertFalse(person.get("later_frontal") or person["portraits"])
        f = person["frontal"]
        self.assertEqual(
            ("earthly-ministry", "owner-only", "Luke 3:23"),
            (f["scope"], f["review_authority"], f["reference"]),
        )
        self.assertFalse(
            f["render_authorized"]
            or f["family_use_authorized"]
            or f["publication_authorized"]
            or f["parents"]
        )
        self.assertIn("about thirty", f["prompt"])
        self.assertFalse(
            any(
                bible.JESUS in (p["frontal"] or {}).get("parents", {}).values()
                for p in self.people.values()
            )
        )

    def test_two_events_same_person_and_no_authority_to_dispatch(self):
        p = self.people[bible.JESUS]
        self.assertTrue(p["frontal"]["depiction_permitted"])
        events = {s["scope"]: s for s in p["scene_studies"]}
        self.assertEqual(set(events), {"transfiguration", "post-resurrection"})
        self.assertIn("Matthew 17:2", events["transfiguration"]["anchors"])
        self.assertIn("shine like the sun", events["transfiguration"]["prompt"])
        self.assertIn("John 20:19", events["post-resurrection"]["anchors"])
        self.assertIn("doors", events["post-resurrection"]["prompt"])
        self.assertEqual(2, len({s["prompt_sha256"] for s in events.values()}))
        for scene in events.values():
            self.assertTrue(scene["depiction_permitted"])
            self.assertEqual("owner-only", scene["review_authority"])
            self.assertFalse(
                scene["render_authorized"]
                or scene["publication_authorized"]
                or scene["family_use_authorized"]
            )
            self.assertEqual(
                p["frontal"]["prompt_sha256"], scene["portrait_draft_sha256"]
            )
            self.assertEqual(
                sha256(scene["prompt"].encode()).hexdigest(), scene["prompt_sha256"]
            )
            self.assertNotIn("without a supernatural glow", scene["prompt"])
            self.assertNotIn(bible.guide.FRONT_VIEW, scene["prompt"])
            self.assertEqual(
                "art-direction/styles/visual-bible/v2.json", scene["style_profile"]
            )
        profile = bible.ROOT / bible.SCENE_STYLE
        self.assertIn("visible divine figure", profile.with_name("v1.json").read_text())
        self.assertNotIn("visible divine figure", profile.read_text())

    def test_unique_eye_level_prompts(self):
        hashes = set()
        for p in self.people.values():
            for prompt in [p["frontal"], *p.get("later_frontal", [])]:
                if not prompt:
                    self.assertEqual("held", p["state"])
                    continue
                self.assertEqual(
                    ("frontal", "direct", "eye level"),
                    (prompt["view"], prompt["gaze"], prompt["camera"]),
                )
                self.assertIn(bible.guide.FRONT_VIEW, prompt["prompt"])
                digest = sha256(prompt["prompt"].encode()).hexdigest()
                self.assertEqual(digest, prompt["prompt_sha256"])
                self.assertNotIn(digest, hashes)
                hashes.add(digest)
        self.assertEqual(3426, len(hashes))

    def test_reviewed_parent_exclusions_against_reader_snapshot(self):
        # Snapshot at Terraform PR 71. Reconcile these sets when a case changes.
        excluded = {
            # Possible father identities
            "2-samuel/hanun-2-samuel-10-1",
            "2-samuel/shobi",
            "2-kings/the-widows-son-who-reported-that-the-vessels-had-run-out",
            "1-chronicles/reaiah-1-chronicles-4-2",
            "1-chronicles/omri-1-chronicles-27-18",
            "1-chronicles/jaasiel",
            "ezra/jeshua-the-high-priest",
            # Father-of-record formulas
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
            # No defensible match to the proposed parent ID
            "2-samuel/ittai",
            "2-samuel/adino",
            "2-samuel/paarai",
            "2-samuel/bani-2-samuel-23-36",
            "1-chronicles/azmaveth-1-chronicles-27-25",
            "1-chronicles/jehonathan-1-chronicles-27-25",
            "1-chronicles/ezri",
            "ezra/zechariah-ezra-8-11",
            "nehemiah/hanan-nehemiah-13-13",
        }
        self.assertEqual(excluded, set(bible.PATERNITY_REVIEW))
        for key in excluded:
            with self.subTest(key=key):
                brief = self.people[key]["frontal"]
                self.assertIn(bible.PATERNITY_REVIEW[key], brief["family_question"])
                for field in ("parents", "family_references", "reference_stages"):
                    self.assertNotIn("father", brief.get(field, {}))
        for anchor in ("10", "26"):
            key = "nehemiah/joiakim-nehemiah-12-" + anchor
            brief = self.people[key]["frontal"]
            self.assertEqual(brief["parents"]["father"], "ezra/jeshua-the-high-priest")
            self.assertEqual(brief["family_references"]["father"], "Nehemiah 12:26")

    def test_priestly_lookup_generations(self):
        for key, ref in bible.PRIESTLY_ANCHORS.items():
            self.assertIn(ref.replace("Ezr ", "Ezra "), self.people[key]["anchors"])
            self.assertIn("ezra", self.people[key]["lookup_books"])
        for key, ref in bible.EXCLUDED_ANCHORS.items():
            name = ref.replace("Ezr ", "Ezra ").replace("2Ch ", "2 Chronicles ")
            name = name.replace("Ne ", "Nehemiah ")
            self.assertNotIn(name, self.people[key]["anchors"])

    def test_hashabiah_not_assigned_to_bunnis_household(self):
        musician = self.people["1-chronicles/hashabiah-1-chronicles-25-3"]
        self.assertIn("1 Chronicles 25:3", musician["anchors"])
        self.assertNotIn("Nehemiah 11:15", musician["anchors"])
        self.assertNotIn("nehemiah", musician["lookup_books"])

    def test_psalm_titles_and_jabin_lookups(self):
        bela = self.people["genesis/king-of-bela"]
        self.assertFalse(bela.get("anchors"))
        self.assertIn("genesis", bela["lookup_books"])
        early = self.people["joshua/jabin-king-of-hazor-in-joshua"]
        later = self.people["judges/jabin-king-of-hazor-in-judges"]
        self.assertNotIn("psalms", early["lookup_books"])
        self.assertIn("Psalms 83:9", later["anchors"])
        self.assertIn("psalms", later["lookup_books"])

    def test_dependencies_and_cross_book_age_continuity(self):
        solomon = self.people["2-samuel/solomon-son-of-david"]["frontal"]
        self.assertEqual(
            {"father": "ruth/david", "mother": "2-samuel/bathsheba-daughter-of-eliam"},
            solomon["parents"],
        )
        self.assertEqual(
            {"father": "adult", "mother": "adult"}, solomon["reference_stages"]
        )
        self.assertFalse(
            self.people["1-chronicles/zechariah-1-chronicles-9-21"]["frontal"][
                "parents"
            ]
        )
        self.assertIn(
            "abihail",
            self.people["esther/esther-also-called-hadassah"]["frontal"]["parents"][
                "father"
            ],
        )
        paul = self.people["acts/paul-of-tarsus"]
        self.assertEqual("Acts 23:6", paul["frontal"]["family_references"]["father"])
        self.assertEqual(
            ["adult", "older-adult"], [p["stage"] for p in paul["later_frontal"]]
        )
        self.assertEqual(
            ["young-adult", "adult", "older-adult"],
            [p["stage"] for p in self.people["ruth/david"]["later_frontal"]],
        )


if __name__ == "__main__":
    unittest.main()
