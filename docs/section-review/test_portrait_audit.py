"""Synthetic cases for the private roster audit."""
import unittest
from unittest.mock import Mock
from portrait_audit import reviewed_rows, psalm_headings, check_treatments, check_guidance, review_candidates, check_findings, check_routes, summarize


class PortraitAuditTests(unittest.TestCase):
    def test_judges_reference_rosters(self):
        # The synthetic pipeline checkout omits the real editorial rosters.
        import subprocess
        import sys
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        self.assertTrue((root / "art-direction/character-registry/intake/judges.json").is_file())
        subprocess.run([sys.executable, "-B", "-m", "unittest", "test_judges_remaining"],
                       cwd=root / "tools/image_gen", check=True)

    def test_projection_counts_one_link_with_two_missing_roles_once(self):
        from projection_audit import projected_counts
        from collections import Counter

        def project(rows):
            ids = {r["id"] for r in rows}
            return [dict(source=dict(id=a), type="listed_with", target=dict(id=b), certainty=certainty)
                    for a, b, certainty in [("a", "b", "recorded"), ("c", "d", "possible"),
                                             ("b", "c", "recorded")]
                    if {a, b} <= ids]

        result = projected_counts(project, {"a", "b"}, {"b", "c", "d"}, Counter("ccda"))
        self.assertEqual(result.pop("sibling_review")["pairs"], 0)
        self.assertEqual(result, dict(visible=1, held=2, possible_within_held=1,
                                     proposed_endpoints=2, proposed_cast_appearances=3,
                                     held_by_endpoint=[2, 1]))

    def test_sibling_review_respects_direction_and_excludes_possible_edges(self):
        from projection_audit import sibling_review

        def edge(a, kind, b, certainty="recorded"):
            return dict(source=dict(id=a), type=kind, target=dict(id=b), certainty=certainty)

        rows = [edge("a", "parent_of", "b"), edge("b", "parent_of", "c"),
                edge("a", "sibling_of", "c"), edge("c", "sibling_of", "a"),
                edge("x", "twin_of", "y"), edge("x", "parent_of", "y", "possible"),
                edge("b", "sibling_of", "x", "possible")]
        self.assertEqual(sibling_review(rows), dict(shared_parent_candidates=0, same_evidence=0,
                                                  pairs=2, repeated_pairs=1,
                                                  parent_chain_overlap=1))

    def test_shared_parent_candidates_are_unique_and_exclude_known_pairs(self):
        from projection_audit import sibling_review
        def link(a, b, ref, kind="parent_of", certainty="recorded"):
            return dict(source=dict(id=a), target=dict(id=b), evidence=ref,
                        type=kind, certainty=certainty)
        rows = [link("p", "a", "r"), link("p", "b", "r"), link("p", "c", "s"),
                link("q", "a", "t"), link("q", "b", "t"),
                link("p", "d", "r", certainty="possible"), link("c", "a", "s", "twin_of")]
        result = sibling_review(rows)
        self.assertEqual(result["shared_parent_candidates"], 2)
        self.assertEqual(result["same_evidence"], 1)

    def test_sibling_holds_require_matching_parent_and_evidence(self):
        import json
        from portrait_audit import HERE
        from projection_audit import hold_index, sibling_review
        groups = json.loads((HERE / "sibling-holds.json").read_text(encoding="utf8"))
        self.assertEqual(len(hold_index(groups)), 177)
        group = dict(parent="p", evidence="v", reason="review", pairs=[["b", "a"]])
        holds = hold_index([group])
        with self.assertRaises(ValueError):
            hold_index([group, dict(group, pairs=[["a", "b"]])])
        for parent, ref, expected in [("p", "v", 1), ("q", "v", 0), ("p", "w", 0)]:
            rows = [dict(source=dict(id=parent), target=dict(id=child), type="parent_of",
                         certainty="recorded", evidence=ref) for child in ("a", "b")]
            report = sibling_review(rows, holds)
            self.assertEqual(report["reviewed_holds"], expected)
            self.assertEqual(report["new_same_evidence"], 1 - expected)
            self.assertEqual(report["stale_holds"], 1 - expected)

    def test_different_citations_follow_child_ids_and_expire_independently(self):
        from projection_audit import hold_index, sibling_review
        group = dict(parent="p", evidence={"b": "second", "a": "first"},
                     reason="compare generations", pairs=[["b", "a"]])
        holds = hold_index([group])
        with self.assertRaises(ValueError):
            hold_index([dict(group, evidence={"a": "first"})])
        for left, right, ok in [("first", "second", 1), ("second", "first", 0),
                                ("changed", "second", 0), ("first", "changed", 0)]:
            rows = [dict(source=dict(id="p"), target=dict(id=k), type="parent_of",
                         certainty="recorded", evidence=ref)
                    for k, ref in [("b", right), ("a", left)]]
            report = sibling_review(rows, holds)
            self.assertEqual(report["reviewed_holds"], ok)
            self.assertEqual(report["unreviewed_pairs"], 1 - ok)
            self.assertEqual(report["stale_holds"], 1 - ok)
            self.assertEqual(report["same_evidence"], 0)

    def test_lookup_projection_is_idempotent(self):
        books = {"Psalms": [(83, 1, 18, "", [], "")]}
        rows = [dict(id="a", anchors=["Psalms 83:9", "Psalms 83:10"],
                     registry_anchors=["Psalms 83:9"]), dict(id="b", anchors=[])]
        changes = {"a": dict(remove=["Psalms 83:9"], add=[]),
                   "b": dict(remove=[], add=["Psalms 83:9"])}
        result = reviewed_rows(rows, changes, books)
        self.assertEqual(result, reviewed_rows(result, changes, books))
        self.assertEqual(result[0]["anchors"], ["Psalms 83:10"])
        self.assertEqual(result[0]["registry_anchors"], ["Psalms 83:9"])
        self.assertEqual(result[1]["anchors"], ["Psalms 83:9"])
        self.assertEqual(len(rows[0]["anchors"]), 2)
        self.assertEqual(rows[1]["anchors"], [])
        changes["b"]["add"] = ["Psalms 83:19"]
        with self.assertRaises(ValueError):
            reviewed_rows(rows, changes, books)

    def test_reviewed_compositions_remain_unassigned(self):
        import json
        from portrait_audit import HERE
        register = json.loads((HERE / "scene-treatments.json").read_text(encoding="utf8"))
        unassigned = {f"{book} {ref}" for book, groups in register.items()
                      for refs in groups.values() for ref in refs}
        rows = (HERE / "cast-review.md").read_text(encoding="utf8").splitlines()
        decisions = [line.split("|")[1:3] for line in rows if line.startswith("| ") and not line.startswith("| KJV ")]
        self.assertEqual(len(decisions), 138)
        self.assertEqual(len({ref.strip() for ref, _ in decisions}), len(decisions))
        for ref, reason in decisions:
            self.assertIn(ref.strip(), unassigned)
            self.assertTrue(reason.strip())

    def test_parallel_lettering_and_shorter_branch(self):
        pce = Mock()
        def check(name, primary, parallel, wording):
            pce.read_bytes.return_value = (
                f"Ge {primary} {name}.\n1Ch {parallel} {wording}.\n".encode())
            key = "genesis/" + name.lower()
            entry = dict(id=key, treatment="Lettering only", note="List",
                         reference=f"Genesis {primary} and 1 Chronicles {parallel}")
            check_guidance([entry], [dict(id=key)], [], {}, pce)

        check("Caphtorim", "10:14", "1:12", "Caphthorim")
        check("Leummim", "25:3", "1:32", "Sheba, and Dedan")
        with self.assertRaises(ValueError):
            check("Caphtorim", "10:14", "1:12", "Caphtorim")
        with self.assertRaises(ValueError):
            check("Leummim", "25:3", "1:32", "Leummim and Dedan")
        with self.assertRaises(ValueError):
            check("Kittim", "10:4", "1:7", "Dodanim")

    def test_identity_cues_require_the_whole_name(self):
        pce = Mock()
        pce.read_bytes.return_value = b"Ge 36:20 Seir.\nGe 36:21 Dishan.\n"
        key = "genesis/dishon-son-of-seir"
        ref = "Genesis 36:20-21"
        study = dict(id=key, stage="identity-review", evidence=[ref], decision="Hold.")
        item = dict(id=key, treatment="Identity review", reference=ref,
                    note="Hold.", cues=["Seir", "Dishon"])
        with self.assertRaisesRegex(ValueError, "identity cue"):
            check_guidance([item], [dict(id=key)], [study], {}, pce)
        with self.assertRaisesRegex(ValueError, "unknown identity passage"):
            check_guidance([dict(item, reference="Genesis 36:20-22")],
                           [dict(id=key)], [study], {}, pce)
        pce.read_bytes.return_value = (b"Ge 36:20 Seir.\nGe 36:21 Dishon, and Ezer, and Dishan.\n"
                                       b"1Ch 1:38 Dishon, and Ezer, and Dishan.\n")
        comparison = dict(reference="1 Chronicles 1:38", cue="Dishon")
        for checks in ([], [comparison, comparison], [dict(comparison, reference="Genesis 36:21")],
                       [dict(comparison, reference="1 Chronicles 1:39")],
                       [dict(comparison, cue="Dish")]):
            with self.assertRaisesRegex(ValueError, "comparison"):
                check_guidance([dict(item, comparisons=checks)], [dict(id=key)], [study], {}, pce)
        check_guidance([dict(item, comparisons=[comparison])], [dict(id=key)], [study], {}, pce)

    def test_guidance_does_not_supply_a_prompt(self):
        pce = Mock()
        pce.read_bytes.return_value = b"Ge 10:4 Kittim, and Dodanim.\n1Ch 1:7 Kittim, and Dodanim.\n"
        key = "genesis/kittim"
        entry = dict(id=key, treatment="Lettering only", note="Keep the label.",
                     reference="Genesis 10:4 and 1 Chronicles 1:7")
        rows = [dict(id=key), dict(id="genesis/other")]
        result = check_guidance([entry], rows, [], {}, pce)
        self.assertEqual(result["missing_without_guidance"], 1)
        self.assertEqual(result["missing_by_treatment"], {"Lettering only": 1})
        with self.assertRaises(ValueError):
            check_guidance([entry], rows, [], {"Genesis": [[10, 1, 5, "", [key], []]]}, pce)
        with self.assertRaises(ValueError):
            check_guidance([entry, entry], rows, [], {}, pce)
        with self.assertRaises(ValueError):
            check_guidance([dict(entry, id="genesis/other")], rows, [], {}, pce)
        rows[0]["frontal"] = {"prompt_sha256": "sample"}
        self.assertEqual(check_guidance([entry], rows, [], {}, pce)["guided_with_prompt"], 1)

    def test_scene_treatments(self):
        books = {"Genesis": [[1, 1, 2, "waters", [], []], [1, 3, 5, "cast", ["a"], []]]}
        self.assertEqual(check_treatments({"Genesis": {"landscape": ["1:1-2"]}}, books),
                         {"landscape": 1})
        for groups in ({}, {"map": ["1:1-2", "1:1-2"]}, {"map": ["1:3-5"]},
                       {"unknown": ["1:1-2"]}, {"map": ["1:1-2"], "sign": ["1:1-2"]}):
            with self.subTest(groups=groups), self.assertRaises(ValueError):
                check_treatments({"Genesis": groups}, books)

    def test_psalm_heading_boundaries(self):
        index = psalm_headings(["Ps 77:1 <<to Jeduthun, A Psalm of Asaph.>> David",
                                 "Ps 77:2 Moses", "Ps 132:1 <<A Song of degrees.>> David",
                                 "Ps 1:1 opening", "Pr 1:1 Solomon"])
        self.assertEqual(index["Asaph"], [77])
        self.assertEqual(index["Jeduthun"], [77])
        self.assertEqual(index["David"], [])
        self.assertEqual(index["Moses"], [])
        self.assertEqual(index["other heading"], [132])
        self.assertEqual(index["no heading"], [1])
        with self.assertRaises(ValueError):
            psalm_headings(["Ps 1:1 <<missing delimiter"])

    def test_reference_overlap(self):
        rows = [{"id": "a", "anchors": ["John 1:2", "John 1:3"],
                 "registry_anchors": ["John 1:2"]},
                {"id": "b", "registry_anchors": ["John 1:3", "John 1:4"]}]
        scenes = [[1, i, j, "", [], []] for i, j in [(1, 2), (3, 3), (4, 4), (5, 5)]]
        scenes.append([1, 2, 2, "", ["a"], ["a"]])
        self.assertEqual(review_candidates(rows, {"a"}, {"John": scenes}),
                         dict(all_selected=1, some_selected=1, none_selected=1, no_reference=1))
        self.assertTrue(all(not row[4] for row in scenes[:-1]))

    def test_findings(self):
        pce = Mock()
        pce.read_bytes.return_value = b"Ge 1:1 text\n"
        row = dict(id="question/a", anchor="Genesis 1:1", finding="Keep distinct.")
        self.assertEqual(check_findings([row, dict(row, id="question/b")], pce), 2)
        for changes in ({}, {"finding": "  "}, {"anchor": "Genesis 1:2"}, {"finding": None}):
            other = dict(row, id="question/b") if changes else row
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check_findings([row, dict(other, **changes)], pce)

    def test_book_totals_keep_study_holds(self):
        stats = self.run_counts([(["a"], []), (["a"], ["a"]), (["b"], []), ([], [])])
        self.assertEqual(stats["sections_by_book"], {
            "Book": {"matched": 1, "held": 2, "unassigned": 1}})
        for key, count in stats["sections_by_book"]["Book"].items():
            self.assertEqual(stats["sections"][key], count)

    def run_counts(self, scenes):
        rows = [{"id": k, "frontal": {"prompt_sha256": k}} for k in ("a", "b")]
        rows.append({"id": "c", "frontal": None})
        studies = [{"id": "p", "reconciles": ["q"]}, {"id": "c", "reconciles": ["q"]}]
        books = {"Book": [[1, i, i, "draft", cast, hold]
                          for i, (cast, hold) in enumerate(scenes, 1)]}
        return summarize(rows, [{"id": "q"}], studies, {"a"}, books)

    def test_stage_overrides_selected_and_unassigned_is_separate(self):
        stats = self.run_counts([(["a"], []), (["a"], ["a"]), ([], [])])
        for key in ("matched", "held", "unassigned"):
            self.assertEqual(stats["sections"][key], 1)
        self.assertEqual(stats["unique_single_prompt_candidates"], 0)

    def test_only_one_missing_primary_with_prompt_and_no_study(self):
        stats = self.run_counts([(["a", "b"], []), (["b", "b"], []),
                                 (["c"], []), (["b", "c"], []), (["p"], ["p"])])
        self.assertEqual(stats["top_five_section_counts"], [2])
        self.assertEqual(stats["sections"]["includes_missing_prompt"], 2)
        self.assertEqual(stats["questions_with_study_reference"], 1)
        self.assertEqual(stats["missing_with_study"], 1)
        self.assertEqual(stats["proposed_ids_in_cast_outside_roster"], 1)

    def test_unheld_proposal_fails(self):
        with self.assertRaises(ValueError):
            self.run_counts([(["p"], [])])

    def test_study_outside_cast_fails(self):
        with self.assertRaises(ValueError):
            self.run_counts([(["a"], ["p"])])

class RouteTests(unittest.TestCase):
    def setUp(self):
        self.questions = [{"id": "q", "anchors": ["John 1:40"]}]
        self.register = [{"id": "q", "anchor": "John 1:40", "route": "study"}]
        self.studies = [{"reconciles": ["q"]}]

    def test_shared_question_counts_once(self):
        self.assertEqual(check_routes(self.questions, self.studies * 2, self.register), {"study": 1})

    def test_register_drift(self):
        for invalid in ([], self.register * 2, [dict(self.register[0], anchor="John 1:41")],
                        [dict(self.register[0], route="identity")]):
            with self.assertRaises(ValueError):
                check_routes(self.questions, self.studies, invalid)

    def test_unknown_study_reference(self):
        with self.assertRaises(ValueError):
            check_routes(self.questions, [{"reconciles": ["other"]}], self.register)

class ParallelRegisters(unittest.TestCase):
    def setUp(self):
        import json
        from pathlib import Path
        from portrait_audit import review
        root = Path(__file__).parent
        names = {**review.CAST, **json.loads((root / "family-review.json").read_text(encoding="utf8"))["people"]}

        def read(slug):
            result = {}
            for line in (root / (slug + ".txt")).read_text(encoding="utf8").splitlines():
                if " | " in line:
                    ref, *cast = line.split(" | ")[0].split()
                    result[ref] = [names[key] for key in cast if key != "-"]
            return result
        self.gen = read("genesis")
        self.chr = read("1-chronicles")
        self.chr2 = read("2-chronicles")
        self.luke = read("luke")
        self.matthew = read("matthew")
        self.mark = read("mark")
        self.acts = read("acts")
        self.john = read("john")
        self.daniel = read("daniel")
        self.ru = read("ruth")
        self.ex = read("exodus")
        self.lev = read("leviticus")
        self.nu = read("numbers")
        self.deut = read("deuteronomy")
        self.neh = read("nehemiah")
        self.ezekiel = read("ezekiel")
        self.jer = read("jeremiah")
        self.jos = read("joshua")
        self.jdg = read("judges")
        self.esther = read("esther")
        self.psalms = read("psalms")

    def test_multiple_stages_and_parallel_accessions(self):
        import json
        from collections import Counter
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **family["people"]}
        studies = {(x["id"], x["stage"]) for x in family["proposals"]}
        holds = review.stage_holds(family, ids, studies)
        expected = {
            ("judges", "16:15-22", "judges/samson"): ["primary", "captivity"],
            ("2-kings", "21:1-9", "2-kings/manasseh-son-of-hezekiah"): ["primary", "adult"],
            ("2-chronicles", "24:1-3", "2-kings/joash-son-of-ahaziah"): ["primary", "adult"],
            ("2-chronicles", "33:1-9", "2-kings/manasseh-son-of-hezekiah"): ["primary", "adult"],
            ("2-chronicles", "34:1-7", "1-kings/josiah-king-of-judah"): ["primary", "youth"],
            ("psalms", "105:16-23", "genesis/joseph"): ["youth", "young-adult", "primary"],
            ("acts", "7:9-16", "genesis/joseph"): ["youth", "primary"],
            ("acts", "7:17-29", "exodus/moses"): ["infant", "age-40"],
            ("acts", "22:1-5", "acts/paul-of-tarsus"): ["student", "mature-ministry"],
            ("acts", "22:6-16", "acts/paul-of-tarsus"): ["mature-ministry", "primary"],
            ("acts", "22:17-21", "acts/paul-of-tarsus"): ["mature-ministry", "young-adult"],
            ("acts", "26:9-18", "acts/paul-of-tarsus"): ["mature-ministry", "primary"],
            ("2-corinthians", "11:30-33", "acts/paul-of-tarsus"): ["mature-ministry", "primary"],
        }
        parallels = {
            ("2-kings", "8:25-29"): ("AhaziahSouth", "age-22"),
            ("2-chronicles", "22:1-6"): ("AhaziahChron", "age-42"),
            ("2-kings", "24:8-17"): ("JehoiachinYoung", "youth"),
            ("2-chronicles", "36:9-10"): ("JehoiachinChron", "age-8"),
        }
        self.assertEqual(ids["AhaziahSouth"], ids["AhaziahChron"])
        self.assertEqual(ids["JehoiachinYoung"], ids["JehoiachinChron"])
        self.assertNotEqual(ids["JoashNorth"], ids["JoashChild"])
        actual = {}
        for title in review.CODES:
            slug = title.lower().replace(" ", "-")
            for line in (review.HERE / (slug + ".txt")).read_text(encoding="utf8").splitlines():
                if not line.strip() or line.startswith("#"):
                    continue
                ref, *names = line.split(" | ")[0].split()
                chapter = int(ref.split(":")[0])
                cast, pending = review.export_cast(slug, chapter, names, ids, holds)
                if (slug, ref) in parallels:
                    token, stage = parallels.pop((slug, ref))
                    self.assertIn(token, names)
                    self.assertEqual(pending[ids[token]], [stage])
                for key, count in Counter(ids[n] for n in names if n != "-").items():
                    if count < 2:
                        continue
                    labels = [holds.get((slug, chapter, n), "primary")
                              for n in names if ids[n] == key]
                    self.assertEqual(cast.count(key), 1)
                    self.assertEqual(pending[key], [v for v in labels if v != "primary"])
                    actual[slug, ref, key] = labels
        self.assertFalse(parallels)
        self.assertEqual(actual, expected)

    def test_joseph_brothers_depart_detention_and_reunion(self):
        import json
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **family["people"]}
        ten = {"genesis/" + n for n in
               "reuben simeon levi judah dan naphtali gad asher issachar zebulun".split()}
        nine = ten - {"genesis/simeon"}
        eleven = ten | {"genesis/benjamin"}
        twelve = eleven | {"genesis/joseph"}
        scenes = {}
        for line in (review.HERE / "genesis.txt").read_text(encoding="utf8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            ref, *tokens = line.split(" | ")[0].split()
            scenes[ref] = [ids[t] for t in tokens if t != "-"]
        for refs, expected in [
                ("42:1-5 45:25-28", eleven),
                ("42:6-17 42:18-24", ten | {"genesis/joseph"}),
                ("42:25-28", nine | {"genesis/joseph"}),
                ("42:29-38", nine | {"genesis/benjamin"}),
                ("43:15-25 43:26-30 43:31-34 44:1-5 44:14-17 "
                 "45:1-4 45:5-8 45:9-15 45:21-24", twelve),
                ("44:6-13", eleven),
                ("44:30-34", {"genesis/judah", "genesis/joseph", "genesis/benjamin"})]:
            for ref in refs.split():
                self.assertCountEqual([k for k in scenes[ref] if k in twelve], expected, ref)
        self.assertIn("genesis/josephs-interpreter", scenes["42:18-24"])
        self.assertIn("genesis/josephs-steward", scenes["43:15-25"])
        self.assertIn("genesis/jacob", scenes["45:25-28"])

    def test_joseph_from_sale_to_court_and_old_age(self):
        import json
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **family["people"]}
        studies = {(x["id"], x["stage"]) for x in family["proposals"]}
        holds = review.stage_holds(family, ids, studies)
        for slug, ref, stages in [
                ("genesis", "37:1-4", ["youth"]),
                ("genesis", "39:21-23", ["young-adult"]),
                ("genesis", "40:5-8", ["young-adult"]),
                ("genesis", "41:9-16", []),
                ("genesis", "50:24-26", ["older-adult"]),
                ("psalms", "105:16-23", ["youth", "young-adult"]),
                ("acts", "7:9-16", ["youth"]),
                ("hebrews", "11:22-22", ["older-adult"])]:
            lines = (review.HERE / (slug + ".txt")).read_text(encoding="utf8").splitlines()
            line = next(row for row in lines if row.startswith(ref + " "))
            names = line.split(" | ")[0].split()[1:]
            cast, pending = review.export_cast(slug, int(ref.split(":")[0]), names, ids, holds)
            self.assertEqual(cast.count("genesis/joseph"), 1)
            self.assertEqual(pending.get("genesis/joseph", []), stages, (slug, ref))
            if slug in ("psalms", "acts"):
                self.assertEqual(pending["genesis/jacob"], ["older-adult"])

    def test_promise_and_later_household_stages(self):
        import json
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **family["people"]}
        studies = {(x["id"], x["stage"]) for x in family["proposals"]}
        holds = review.stage_holds(family, ids, studies)
        for slug, ref, expected in [
                ("genesis", "17:1-8", {"abraham": ["about-100"]}),
                ("genesis", "18:9-15", {"abraham": ["about-100"], "sarah": ["age-90"]}),
                ("genesis", "21:1-8", {"abraham": ["about-100"], "sarah": ["age-90"]}),
                ("genesis", "22:3-8", {"abraham": ["after-100"]}),
                ("genesis", "24:1-9", {"abraham": ["after-100"]}),
                ("romans", "9:6-13", {"sarah": ["age-90"]})]:
            lines = (review.HERE / (slug + ".txt")).read_text(encoding="utf8").splitlines()
            line = next(row for row in lines if row.startswith(ref + " "))
            tokens = line.split(" | ")[0].split()[1:]
            _, pending = review.export_cast(slug, int(ref.split(":")[0]), tokens, ids, holds)
            for person, stages in expected.items():
                self.assertEqual(pending["genesis/" + person], stages, (slug, ref))

    def test_david_at_hebron_and_in_undated_registers(self):
        import json
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **family["people"]}
        studies = {(x["id"], x["stage"]) for x in family["proposals"]}
        holds = review.stage_holds(family, ids, studies)
        for book, ref, stage in [
                ("2-samuel", "2:1-4", "age-30"),
                ("2-samuel", "5:1-5", "early-jerusalem"),
                ("1-chronicles", "2:9-17", "adult-undated"),
                ("1-chronicles", "3:1-9", "adult-undated"),
                ("1-chronicles", "11:1-3", "early-jerusalem"),
                ("1-chronicles", "12:38-40", "early-jerusalem")]:
            chapter = int(ref.split(":")[0])
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            line = next(row for row in lines if row.startswith(ref + " "))
            cast = line.split(" | ")[0].split()[1:]
            assigned, pending = review.export_cast(book, chapter, cast, ids, holds)
            self.assertEqual(assigned.count("ruth/david"), 1)
            self.assertEqual(pending["ruth/david"], [stage], (book, ref))

    def test_samson_stage_holds_survive_export(self):
        import json
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **family["people"]}
        rules = family["scene_reviews"]["judges"]
        self.assertEqual(rules["SamsonBaby"], {"13": "newborn"})
        self.assertEqual(rules["SamsonCaptive"], {"16": "captivity"})
        holds = {("judges", int(ch), name): stage
                 for name in ("SamsonBaby", "SamsonCaptive")
                 for ch, stage in rules[name].items()}
        expected = {"13:24-25": True, "16:4-14": False, "16:15-22": True, "16:23-31": True}
        lines = (review.HERE / "judges.txt").read_text(encoding="utf8").splitlines()
        for ref, held in expected.items():
            line = next(line for line in lines if line.startswith(ref + " "))
            tokens = line.split(" | ")[0].split()[1:]
            chapter = int(ref.split(":")[0])
            cast, pending = review.export_cast("judges", chapter, tokens, ids, holds)
            self.assertEqual(cast.count("judges/samson"), 1)
            stage = "newborn" if chapter == 13 else "captivity"
            self.assertEqual(pending, {"judges/samson": [stage]} if held else {})
            if ref == "16:15-22":
                self.assertLess(tokens.index("Samson"), tokens.index("SamsonCaptive"))

    def test_two_pending_stages_one_character(self):
        from portrait_audit import review
        names = ["infant", "adult"]
        ids = dict.fromkeys(names, "exodus/moses")
        holds = {("acts", 7, "infant"): "infant", ("acts", 7, "adult"): "age-40"}
        cast, pending = review.export_cast("acts", 7, names, ids, holds)
        self.assertEqual(cast, ["exodus/moses"])
        self.assertEqual(pending, {"exodus/moses": ["infant", "age-40"]})
        self.assertEqual(review.export_cast("acts", 7, ["-"], ids, holds), ([], {}))

    def test_stage_labels_must_belong_to_held_subject(self):
        from portrait_audit import check_stages
        books = {"Acts": [[7, 17, 29, "Moses", ["m"], ["m"]]]}
        studies = [{"id": "m", "stage": "infant"}, {"id": "p", "stage": "student"}]
        index = {"Acts": {"7:17-29": {"m": ["infant"]}}}
        self.assertEqual(check_stages(books, index, studies)["labels"], 1)
        index["Acts"]["7:17-29"]["m"] = ["student"]
        with self.assertRaises(ValueError):
            check_stages(books, index, studies)

    def test_leviticus_speakers_and_sanctuary(self):
        brothers = ["exodus/moses", "exodus/aaron"]
        for ref in ("11:1-23", "13:1-17", "14:33-47", "15:1-15", "16:1-10"):
            self.assertEqual(self.lev[ref], brothers)
        self.assertEqual(self.lev["16:11-19"], ["exodus/aaron"])
        self.assertEqual(self.lev["16:29-34"], [])
        for ref in ("21:16-24", "24:1-9"):
            self.assertEqual(self.lev[ref], brothers + ["exodus/eleazar", "exodus/ithamar"])
        self.assertEqual(self.lev["23:33-44"], ["exodus/moses"])
        self.assertIn("leviticus/dibri", self.lev["24:10-12"])
        self.assertNotIn("leviticus/dibri", self.lev["24:23"])

    def test_ordination_and_eighth_day(self):
        family = ["exodus/" + n for n in ("aaron", "nadab", "abihu", "eleazar", "ithamar")]
        leader = ["exodus/moses"]
        for ref in ("29:1-9", "29:10-14", "29:15-18", "29:19-28"):
            self.assertEqual(self.ex[ref], leader + family)
        self.assertEqual(self.ex["29:31-37"], family)
        for ref in ("8:1-9", "8:10-13", "8:14-21", "8:22-30", "8:31-36", "9:1-7"):
            self.assertEqual(self.lev[ref], leader + family)
        self.assertEqual(self.lev["9:8-21"], family)
        self.assertEqual(self.lev["9:22-24"], leader + family[:1])
        self.assertEqual(self.lev["10:12-15"], leader + [family[0], *family[3:]])

    def test_tabernacle_workers_and_washing(self):
        maker, partner = "exodus/bezaleel", "exodus/aholiab"
        self.assertEqual(self.chr["2:18-24"], ["exodus/uri-father-of-bezaleel", maker])
        self.assertEqual(self.ex["38:1-7"], [maker])
        self.assertCountEqual(self.ex["36:1-7"], [maker, partner, "exodus/moses"])
        self.assertCountEqual(self.ex["40:29-33"],
                              ["exodus/" + n for n in ("moses", "aaron", "nadab", "abihu", "eleazar", "ithamar")])

    def test_sinai_and_priestly_registers(self):
        self.assertEqual(self.ex["24:15-18"], ["exodus/moses"])
        self.assertEqual(self.ex["24:9-11"], ["exodus/" + n for n in ("moses", "aaron", "nadab", "abihu")])
        house = ["exodus/" + n for n in ("aaron", "nadab", "abihu", "eleazar", "ithamar")]
        self.assertEqual(self.nu["3:1-13"], house)
        self.assertTrue(set(house) <= set(self.nu["26:52-65"]))
        self.assertEqual(self.chr["24:1-6"][:5], house)
        for ref in ("24:1-6", "24:20-31"):
            self.assertIn("2-samuel/ahimelech", self.chr[ref])
            self.assertNotIn("1-samuel/ahimelech-priest-of-nob", self.chr[ref])

    def test_crossing_and_poetic_recollections(self):
        king = "exodus/pharaoh-exodus"
        self.assertEqual(self.ex["14:5-9"], [king])
        self.assertCountEqual(self.ex["14:10-14"], [king, "exodus/moses"])
        self.assertEqual(self.psalms["136:10-16"], [king])
        self.assertCountEqual(self.psalms["77:16-20"], ["exodus/moses", "exodus/aaron"])
        self.assertEqual(self.ex["15:19-21"], ["exodus/miriam"])

    def test_plague_audiences_and_summonses(self):
        king, moses, aaron = "exodus/pharaoh-exodus", "exodus/moses", "exodus/aaron"
        for ref in ("5:1-5", "7:8-13", "7:19-25", "8:1-7", "8:8-15", "8:16-19",
                    "8:25-32", "9:8-12", "9:27-35", "10:1-6", "10:7-11",
                    "10:12-20", "12:29-36"):
            with self.subTest(ref=ref):
                self.assertCountEqual(self.ex[ref], [king, moses, aaron])
        for ref in ("7:14-18", "8:20-24", "9:1-7", "9:13-21", "10:24-29"):
            self.assertCountEqual(self.ex[ref], [king, moses], ref)
        for ref in ("5:20-21", "6:9-13", "6:26-30", "7:1-7"):
            self.assertCountEqual(self.ex[ref], [moses, aaron], ref)
        self.assertEqual(self.ex["5:6-14"], [])
        self.assertEqual(self.ex["5:15-19"], [king])
        self.assertEqual(self.ex["9:22-26"], [moses])
        self.assertEqual(self.ex["12:21-28"], [moses])

    def test_midian_family_and_counsel(self):
        family = {"exodus/moses", "exodus/zipporah", "exodus/jethro",
                  "exodus/gershom", "exodus/eliezer-son-of-moses"}
        for ref in ("4:18-23", "18:1-6"):
            self.assertCountEqual(self.ex[ref], family)
        self.assertEqual(self.ex["4:24-26"], ["exodus/zipporah"])
        self.assertCountEqual(self.ex["18:19-23"], ["exodus/moses", "exodus/jethro"])
        self.assertEqual(self.deut["1:9-18"], ["exodus/moses"])

    def test_exodus_river_roles_and_gershom(self):
        for ref in ("1:15-19", "1:20-22"):
            self.assertCountEqual(self.ex[ref], ["exodus/shiphrah", "exodus/puah",
                                                 "exodus/pharaoh-oppression"])
        self.assertCountEqual(self.ex["2:5-10"], ["exodus/pharaoh-daughter-rescuer",
                                                  "exodus/pharaoh-daughter-maid", "exodus/moses",
                                                  "exodus/sister-watching-the-ark", "exodus/jochebed"])
        sister = "exodus/sister-watching-the-ark"
        self.assertIn(sister, self.ex["2:1-4"])
        self.assertIn(sister, self.ex["2:5-10"])
        self.assertIn("exodus/pharaoh-daughter-maid", self.ex["2:5-10"])
        self.assertNotIn("exodus/miriam", self.ex["2:5-10"])
        for ref in ("2:16-22", "18:1-6"):
            self.assertIn("exodus/gershom", self.ex[ref])

    def test_stephens_account_reuses_exodus_cast(self):
        import json
        from portrait_audit import review
        family = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        lines = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        def tokens(ref):
            line = next(line for line in lines if line.startswith(ref + " "))
            return line.split(" | ")[0].split()[1:]
        self.assertEqual(tokens("7:17-29"),
                         ["MosesInfantAc", "PharaohDaughterRescuerEx", "MosesFortyAc"])
        self.assertEqual(tokens("7:44-50"), ["Joshua", "DavidLater", "Solomon"])
        self.assertEqual(family["scene_reviews"]["acts"]["Joshua"]["7"], "mature-adult")

    def test_timnath_visits(self):
        samson = "judges/samson"
        father = "judges/manoah"
        bride = "judges/timnite-wife-of-samson"
        self.assertEqual(self.jdg["14:5-9"], [samson, father, "judges/wife-of-manoah", bride])
        self.assertEqual(self.jdg["14:10-14"], [samson, father, bride])
        self.assertEqual(self.jdg["15:1-8"], [samson, "judges/timnite-father-in-law-of-samson"])

    def test_judges_recollections_and_distinct_levites(self):
        self.assertEqual(self.jdg["1:16-21"][2:], self.jdg["1:8-15"][:3])
        self.assertEqual(self.jdg["2:20-23"], ["exodus/joshua"])
        self.assertEqual(self.jdg["3:1-6"], ["exodus/moses"])
        self.assertEqual(self.jdg["5:19-23"], ["judges/sisera"])
        self.assertEqual(self.jdg["5:24-27"][:2], self.jdg["4:17-24"][:2])
        priest = "judges/young-levite-of-bethlehemjudah"
        self.assertIn(priest, self.jdg["17:7-13"])
        self.assertEqual(self.jdg["18:27-31"], [priest, "genesis/dan", "genesis/jacob"])
        self.assertNotIn(priest, self.jdg["19:1-9"])
        self.assertEqual(self.jdg["20:12-28"], [
            "exodus/phinehas-son-of-eleazar", "exodus/eleazar", "exodus/aaron"])
        for ref in ("1:27-36", "2:1-5", "2:11-19", "10:6-16", "10:17-18",
                    "19:22-30", "20:29-41", "20:42-48", "21:1-14", "21:15-25"):
            self.assertEqual(self.jdg[ref], [])

    def test_joshua_maps_and_memorials(self):
        self.assertEqual(self.jos["11:16-23"], ["exodus/joshua", "exodus/moses"])
        self.assertEqual(self.jos["13:8-14"], self.jos["12:1-6"])
        self.assertEqual(self.jos["13:24-33"][-2:], ["genesis/manasseh", "genesis/machir"])
        self.assertEqual(self.jos["16:1-4"], ["genesis/joseph", "genesis/manasseh", "genesis/ephraim"])
        self.assertEqual(self.jos["19:40-48"], ["genesis/dan"])
        for ref in ("3:14-17", "5:10-12", "9:16-21", "15:20-32", "15:33-47", "15:48-63",
                    "21:41-45", "15:1-12", "16:5-10", "17:7-13", "18:11-20", "18:21-28",
                    "19:1-9", "19:10-23", "19:24-39", "20:7-9", "22:21-29"):
            self.assertEqual(self.jos[ref], [])
        memorials = self.jos["24:29-33"]
        self.assertEqual(memorials[:2], ["exodus/joshua", "exodus/nun-father-of-joshua"])
        self.assertEqual(memorials[2:6], ["genesis/joseph", "genesis/jacob",
                                          "genesis/hamor", "genesis/shechem"])
        self.assertEqual(memorials[6:], ["exodus/eleazar", "exodus/aaron",
                                         "exodus/phinehas-son-of-eleazar"])

    def test_commands_outside_exact_inventory_matches(self):
        for book, refs in (
                (self.ex, "30:11-16 30:34-38"),
                (self.lev, "7:22-27 21:1-9 22:26-33 23:1-8 23:9-22 23:23-32 27:1-13"),
                (self.nu, "5:5-10 5:11-31 15:1-16 15:17-31 15:37-41 35:9-21")):
            for ref in refs.split():
                self.assertEqual(book[ref], ["exodus/moses"])
        for ref in ("6:19-23", "6:24-30", "22:17-25"):
            self.assertEqual(self.lev[ref], ["exodus/moses", "exodus/aaron"])

    def test_instruction_and_covenant_insets(self):
        moses = "exodus/moses"
        fathers = ["genesis/abraham", "genesis/isaac", "genesis/jacob"]
        self.assertEqual(self.ex["2:23-25"], fathers)
        self.assertEqual(self.lev["26:40-46"], fathers[::-1] + [moses])
        for ref in ("2:1-3", "3:1-5"):
            self.assertEqual(self.lev[ref], [])
        for ref in ("4:1-12", "5:14-19", "6:1-7", "14:1-9", "18:1-18",
                    "19:1-10", "20:1-9", "25:1-7", "27:26-34"):
            self.assertEqual(self.lev[ref], [moses])
        for ref in ("6:8-13", "7:28-38", "17:1-9", "22:1-16"):
            self.assertEqual(self.lev[ref], [moses, "exodus/aaron"])
        for ref in ("5:1-4", "6:1-12", "10:1-10", "28:1-15"):
            self.assertEqual(self.nu[ref], [moses])
        self.assertEqual(self.deut["24:6-13"], [moses, "exodus/miriam"])
        self.assertEqual(self.jos["20:1-6"], ["exodus/joshua", moses])

    def test_feedings_and_supper_witness(self):
        jesus = "matthew/jesus-christ"
        for group in (self.matthew["14:13-21"], self.matthew["15:29-39"],
                      self.mark["6:35-44"], self.mark["8:1-9"], self.luke["9:10-17"]):
            self.assertEqual(group, [jesus])
        self.assertEqual(self.john["6:1-15"], [
            jesus, "matthew/philip-of-bethsaida-apostle",
            "matthew/andrew-brother-of-simon-peter", "john/lad-with-barley-loaves-and-fishes"])
        self.assertEqual(self.john["6:22-34"], [jesus, "exodus/moses"])
        for ref in ("13:21-30", "19:25-27", "20:1-10", "21:20-25"):
            self.assertIn("john/disciple-whom-jesus-loved", self.john[ref])
            self.assertNotIn("matthew/john-son-of-zebedee", self.john[ref])

    def test_fishing_partners_and_requests(self):
        coast = self.matthew["4:18-22"]
        self.assertEqual(coast, self.mark["1:14-20"])
        self.assertIn("matthew/andrew-brother-of-simon-peter", coast)
        self.assertIn("matthew/zebedee-the-fisherman", coast)
        james = "matthew/james-son-of-zebedee"
        john = "matthew/john-son-of-zebedee"
        partners = ["matthew/jesus-christ", "matthew/simon-peter", james, john]
        self.assertEqual(self.luke["5:1-11"], partners)
        self.assertCountEqual(self.john["21:1-8"], partners + [
            "matthew/thomas-called-didymus", "john/nathanael-of-cana"])
        mother = "matthew/mother-of-james-and-john-sons-of-zebedee"
        self.assertEqual(self.mark["10:32-45"], [partners[0], james, john])
        self.assertCountEqual(self.matthew["20:20-28"], self.mark["10:32-45"] + [mother])

    def test_jordan_accounts_and_wilderness_insets(self):
        jesus = "matthew/jesus-christ"
        baptist = "matthew/john-the-baptist"
        self.assertEqual(self.matthew["3:13-17"], [baptist, jesus])
        self.assertEqual(self.mark["1:9-13"], [jesus, baptist])
        self.assertEqual(self.luke["3:21-22"], [jesus])
        self.assertEqual(self.john["1:29-34"], [baptist, jesus])
        self.assertEqual(self.john["3:22-30"], [baptist, jesus])
        self.assertIn("john/second-hearer-with-andrew", self.john["1:35-42"])
        self.assertIn("matthew/andrew-brother-of-simon-peter", self.john["1:35-42"])
        self.assertIn("luke/zacharias-father-of-john-the-baptist", self.luke["3:1-6"])
        self.assertEqual(self.nu["21:10-20"], ["exodus/moses"])
        self.assertIn(self.nu["21:4-9"][0], self.john["3:9-15"])

    def test_temple_visits_and_child_studies(self):
        import json
        from portrait_audit import review
        stages = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))["scene_reviews"]
        self.assertEqual(self.lev["12:1-5"], ["exodus/moses"])
        self.assertEqual(self.lev["12:6-8"], [])
        self.assertIn("genesis/asher", self.luke["2:36-40"])
        self.assertNotIn("luke/annas-late-husband", self.luke["2:36-40"])
        self.assertEqual(stages["matthew"]["JesusChristMt"]["1"], "newborn")
        self.assertEqual(stages["matthew"]["JesusChristMt"]["2"], "young-child")
        chapter = (review.HERE / "luke.txt").read_text(encoding="utf8").splitlines()
        for ref, token, stage in (("2:21-24", "JesusInfantLu", "newborn"),
                                  ("2:25-35", "JesusInfantLu", "newborn"),
                                  ("2:36-40", "JesusInfantLu", "newborn"),
                                  ("2:41-50", "JesusTwelveLu", "age-12"),
                                  ("2:51-52", "JesusTwelveLu", "age-12")):
            line = next(row for row in chapter if row.startswith(ref + " "))
            self.assertIn(token, line.split(" | ")[0].split())
            self.assertEqual(stages["luke"][token]["2"], stage)

    def test_priestly_service_and_announcements(self):
        self.assertEqual(self.chr["24:7-19"], ["exodus/aaron"])
        self.assertIn("exodus/aaron", self.luke["1:5-17"])
        self.assertNotIn("1-chronicles/abijah-1-chronicles-24-10", self.luke["1:5-17"])
        for ref in ("8:15-19", "9:20-23"):
            self.assertIn("daniel/gabriel", self.daniel[ref])
        for ref in ("1:5-17", "1:18-25", "1:26-38"):
            self.assertIn("daniel/gabriel", self.luke[ref])
        self.assertEqual(self.luke["1:57-66"], [
            "luke/zacharias-father-of-john-the-baptist",
            "luke/elisabeth-mother-of-john-the-baptist",
            "matthew/john-the-baptist",
        ])

    def test_music_gates_and_treasures(self):
        leaders = self.chr["25:6-8"]
        self.assertEqual(self.chr2["35:10-15"], self.chr2["5:11-14"])
        self.assertCountEqual(leaders, self.chr2["35:10-15"])
        self.assertEqual(self.chr2["35:16-19"], self.chr2["35:1-6"])
        self.assertCountEqual(leaders, self.chr["25:1-5"][1:])
        self.assertTrue(set(leaders) <= set(self.chr["16:37-43"]))
        self.assertEqual(self.chr["25:9-31"], ["1-chronicles/asaph-1-chronicles-6-39"])
        self.assertEqual(self.chr["26:1-11"], ["1-chronicles/hosah", "genesis/merari"])
        self.assertEqual(self.chr["26:12-19"], ["1-chronicles/hosah"])
        self.assertEqual(self.chr["26:20-28"],
                         ["exodus/moses", "exodus/gershom", "exodus/eliezer-son-of-moses"])

    def test_levite_allotment_keys(self):
        self.assertEqual(self.nu["35:1-8"], ["exodus/moses"])
        self.assertNotIn("exodus/moses", self.jos["21:1-8"])
        self.assertEqual(self.jos["21:9-26"], self.chr["6:54-60"])
        self.assertEqual(self.jos["21:27-40"], self.chr["6:71-81"])
        self.assertEqual(self.jos["21:1-8"][-3:], self.chr["6:61-70"])
        self.assertEqual(self.chr["6:71-81"], ["genesis/gershon", "genesis/merari"])
        self.assertEqual(self.chr["23:12-20"][-2:],
                         ["exodus/gershom", "exodus/eliezer-son-of-moses"])
        self.assertNotIn("genesis/gershon", self.chr["23:12-20"])

    def test_chronicles_household_registers(self):
        self.assertEqual(self.chr["4:21-23"], ["genesis/judah", "genesis/shelah"])
        self.assertIn("genesis/hezron-son-of-pharez", self.chr["4:1-8"])
        self.assertNotIn("genesis/zerah-son-of-judah", self.chr["4:24-33"])
        self.assertIn("genesis/becher", self.chr["7:6-13"])
        self.assertNotIn("numbers/becher-son-of-ephraim", self.chr["7:6-13"])
        self.assertEqual(self.chr["23:6-11"][1:], self.chr["6:1-15"][:4])
        self.assertEqual(self.chr["23:21-23"],
                         ["genesis/merari", "exodus/mahali", "exodus/mushi"])

    def test_balaam_recollections(self):
        balaam = "numbers/balaam-son-of-beor"
        balak = "numbers/balak-son-of-zippor"
        self.assertEqual(self.neh["13:1-3"], [balaam])
        self.assertEqual(self.deut["23:1-8"], [balaam, "numbers/beor-father-of-balaam"])
        self.assertIn(balak, self.jdg["11:12-28"])
        self.assertNotIn(balak, self.nu["22:22-35"])
        self.assertNotIn(balaam, self.nu["31:13-24"])
        self.assertIn(balak, self.jos["24:1-13"])
        self.assertIn(balaam, self.jos["24:1-13"])

    def test_mountain_and_successions(self):
        moses, aaron = "exodus/moses", "exodus/aaron"
        joshua, priest = "exodus/joshua", "exodus/eleazar"
        self.assertEqual(self.nu["20:22-29"], [moses, aaron, priest])
        self.assertEqual(self.nu["27:18-23"], [joshua, moses, priest])
        self.assertEqual(self.nu["33:38-49"], self.nu["21:1-3"])
        self.assertEqual(self.deut["10:6-11"], [priest, moses])
        self.assertEqual(self.deut["34:9-12"], [joshua, moses])

    def test_rebellion_and_surviving_households(self):
        on = "numbers/on-son-of-peleth"
        survivors = {"exodus/assir", "exodus/elkanah-son-of-korah", "exodus/abiasaph"}
        self.assertIn(on, self.nu["16:1-11"])
        for ref in ("16:12-19", "16:20-35", "16:36-40", "16:41-50"):
            self.assertNotIn(on, self.nu[ref])
            self.assertTrue(survivors.isdisjoint(self.nu[ref]))
        self.assertTrue(survivors <= set(self.nu["26:1-11"]))
        self.assertIn("genesis/phallu", self.nu["26:1-11"])
        self.assertIn("numbers/eliab-father-of-dathan", self.deut["11:1-7"])
        self.assertNotIn("numbers/nemuel-son-of-eliab", self.deut["11:1-7"])

    def test_levite_charges_and_redemption(self):
        self.assertIn("numbers/eliasaph-son-of-lael", self.nu["3:14-26"])
        self.assertNotIn("numbers/eliasaph-son-of-deuel", self.nu["3:14-26"])
        family = ["exodus/" + name for name in ("moses", "aaron", "eleazar", "ithamar")]
        for ref in ("3:40-51", "4:1-20", "4:21-33"):
            self.assertCountEqual(self.nu[ref], family)
        self.assertEqual(self.nu["8:23-26"], family[:1])
        self.assertEqual(self.nu["18:21-32"], family[:2])

    def test_levite_households_and_the_two_carriers(self):
        register = self.ex["6:14-25"]
        for group in ("libni shimi", "korah-son-of-izhar nepheg zichri",
                      "mishael elzaphan zithri", "amminadab naashon elisheba"):
            family = ["exodus/" + name for name in group.split()]
            start = register.index(family[0])
            self.assertEqual(register[start:start + len(family)], family)
        self.assertCountEqual(self.lev["10:4-7"], ["exodus/" + name for name in
                              "moses mishael elzaphan aaron eleazar ithamar".split()])
        self.assertIn("exodus/naashon", self.nu["1:1-19"])
        self.assertIn("exodus/amminadab", self.nu["1:1-19"])

    def test_migration_and_blessing_groups(self):
        sons = ["genesis/" + n for n in
                "reuben simeon levi judah zebulun issachar dan gad asher naphtali joseph benjamin".split()]
        father = ["genesis/jacob"]
        travellers = [k for k in sons if k != "genesis/joseph"]
        self.assertCountEqual(self.gen["46:5-7"], father + travellers)
        self.assertEqual(self.gen["46:26-27"], [])
        self.assertCountEqual(self.gen["46:31-34"], sons)
        self.assertFalse(set(travellers).intersection(self.gen["47:1-6"]))
        self.assertCountEqual(self.ex["1:1-7"][:-1], travellers)
        self.assertEqual(self.ex["1:1-7"][-1], "genesis/joseph")
        family = father + ["genesis/joseph", "genesis/manasseh", "genesis/ephraim"]
        for ref in ("48:1-7", "48:8-14", "48:15-16", "48:17-20"):
            self.assertCountEqual(self.gen[ref], family, ref)
        self.assertEqual(self.gen["49:1-2"], father + sons)
        self.assertEqual(self.gen["49:13-21"], father + sons[4:10])
        self.assertCountEqual(self.gen["49:27-28"], sons)
        self.assertCountEqual(self.gen["49:29-33"], father + sons)
        for ref in ("50:4-14", "50:15-21"):
            self.assertCountEqual(self.gen[ref], sons, ref)

    def test_levite_registers_and_petitions(self):
        register = self.ex["6:14-25"]
        self.assertEqual(register[:12], self.gen["46:8-25"][:12])
        self.assertEqual(register[12], "genesis/shaul-mother")
        self.assertEqual(self.chr["5:1-3"][-5:], register[:5])
        census = self.nu["26:1-11"]
        start = census.index("genesis/hanoch-son-of-reuben")
        self.assertEqual(census[start:start + 4], register[1:5])
        self.assertCountEqual(self.chr["7:30-40"][1:], self.nu["26:42-51"][:4])
        levy = register[13:25]
        self.assertEqual(levy, self.nu["3:14-26"][:12])
        self.assertEqual(levy, self.chr["6:16-30"])
        self.assertIn("exodus/elzaphan", self.nu["3:27-39"])
        self.assertIn("genesis/serah", self.nu["26:42-51"])
        self.assertNotIn("genesis/sarah", self.nu["26:42-51"])
        self.assertIn("genesis/hezron-son-of-pharez", self.nu["26:12-27"])
        self.assertNotIn("genesis/hezron-son-of-reuben", self.nu["26:12-27"])
        panel = self.nu["26:28-41"]
        self.assertEqual(panel[:2], ["genesis/manasseh", "genesis/ephraim"])
        self.assertEqual(panel[-7:-3], ["numbers/shuthelah", "numbers/becher-son-of-ephraim",
                                      "numbers/tahan", "numbers/eran"])
        self.assertNotIn("genesis/becher", panel)
        self.assertNotIn("genesis/ard", panel)
        self.assertNotIn("genesis/naaman", panel)
        sisters = panel[6:11]
        self.assertEqual(sisters, self.nu["36:1-9"][-5:])
        self.assertEqual(sisters, self.nu["27:1-11"][:5])
        self.assertEqual(sisters, self.jos["17:1-6"][:5])
        self.assertEqual([sisters[i] for i in (0, 4, 2, 3, 1)], self.nu["36:10-13"])
        self.assertEqual(self.nu["27:1-11"][5:7], ["exodus/moses", "exodus/eleazar"])
        self.assertEqual(self.jos["17:1-6"][5:7], ["exodus/joshua", "exodus/eleazar"])

    def test_parallel_names_do_not_import_unresolved_portraits(self):
        early = self.gen["46:8-25"]
        for names, census_ref, later_ref, shared in [
            ("tola phuvah job-son-of-issachar shimron", "26:12-27", "7:1-5", "tola shimron"),
            ("jahzeel guni jezer shillem", "26:42-51", "7:6-13", "guni jezer"),
        ]:
            family = ["genesis/" + n for n in names.split()]
            common = ["genesis/" + n for n in shared.split()]
            self.assertEqual([key for key in early if key in family], family)
            self.assertEqual([key for key in self.nu[census_ref] if key in family],
                             family if later_ref == "7:6-13" else common)
            self.assertEqual([key for key in self.chr[later_ref] if key in family], common)
        self.assertIn("judges/tola-son-of-puah", self.jdg["10:1-5"])
        for unrelated in ("judges/tola-son-of-puah", "judges/puah-son-of-dodo",
                          "exodus/puah", "ezra/jashub"):
            self.assertNotIn(unrelated, self.chr["7:1-5"] + self.nu["26:12-27"])

    def test_benjamin_household_portraits_follow_each_register(self):
        bela = "genesis/belah"
        ashbel = "genesis/ashbel"
        becher = "genesis/becher"
        self.assertEqual(self.nu["26:28-41"][-3:], ["genesis/benjamin", bela, ashbel])
        self.assertEqual(self.chr["7:6-13"][:3], ["genesis/benjamin", bela, becher])
        self.assertEqual(self.chr["8:1-7"], ["genesis/benjamin", bela, ashbel])
        for key in ("genesis/ard", "genesis/naaman"):
            self.assertIn(key, self.gen["46:8-25"])
            self.assertNotIn(key, self.nu["26:28-41"] + self.chr["8:1-7"])
        self.assertNotIn(becher, self.nu["26:28-41"])
        self.assertNotIn(ashbel, self.chr["7:6-13"])

    def test_haman_report_follows_the_three_verses(self):
        names = ("parshandatha dalphon aspatha poratha adalia aridatha "
                 "parmashta arisai aridai vajezatha").split()
        self.assertEqual(self.esther["9:6-10"], ["esther/" + name for name in names])
        self.assertEqual(self.chr["8:14-28"], [])

    def test_edom_family_branches_keep_the_two_korah_positions_separate(self):
        sons = ["genesis/" + name for name in
                "eliphaz reuel-son-of-esau jeush jaalam korah-son-of-esau".split()]
        self.assertEqual(self.gen["36:1-8"][1:], sons)
        self.assertEqual(self.chr["1:34-42"][3:8], sons)
        for register in (self.gen["36:9-14"], self.gen["36:15-19"], self.chr["1:34-42"]):
            self.assertNotIn("genesis/korah-eliphaz-list", register)
            self.assertNotIn("genesis/timna", register)
            self.assertIn("genesis/amalek", register)

    def test_numbered_acts_roles_and_offscreen_sons(self):
        for ref, prefix, count in [("19:13-20", "acts/son-of-sceva-study-", 7),
                                   ("21:7-16", "acts/daughter-of-philip-the-evangelist-study-", 4)]:
            roles = [key for key in self.acts[ref] if key.startswith(prefix)]
            self.assertCountEqual(roles, [prefix + str(i + 1) for i in range(count)])
        self.assertNotIn("acts/sceva-father-of-seven-sons", self.acts["19:13-20"])
        for name in ("alexander", "rufus"):
            self.assertNotIn("mark/" + name + "-son-of-simon-of-cyrene", self.mark["15:16-21"])

    def test_second_census_register_totals(self):
        import re
        from portrait_audit import HERE
        lines = (HERE / "numbers.txt").read_text(encoding="utf8").splitlines()
        counts = [int(value.replace(",", "")) for line in lines if line.startswith("26:")
                  for value in re.findall(r"\b[0-9]{1,3},[0-9]{3}\b", line.split("|")[1])]
        self.assertEqual(counts[:12], [43730, 22200, 40500, 76500, 64300, 60500,
                                       52700, 32500, 45600, 64400, 53400, 45400])
        self.assertEqual(counts[12:], [601730, 23000])
        self.assertEqual(sum(counts[:12]), counts[12])

    def test_census_fathers(self):
        roster = self.nu["1:1-19"]
        self.assertEqual(len(set(roster)), 26)
        self.assertEqual(roster[14:], [
            "numbers/shedeur-father-of-elizur", "numbers/zurishaddai-father-of-shelumiel",
            "exodus/amminadab", "numbers/zuar-father-of-nethaneel", "numbers/helon-father-of-eliab",
            "numbers/ammihud-father-of-elishama", "numbers/pedahzur-father-of-gamaliel",
            "numbers/gideoni-father-of-abidan", "numbers/ammishaddai-father-of-ahiezer",
            "numbers/ocran-father-of-pagiel", "numbers/deuel-father-of-eliasaph",
            "numbers/enan-father-of-ahira"])

    def test_reader_index_requires_empty_books_and_exact_single_verse_keys(self):
        from portrait_audit import review
        books = {"Genesis": [[1, 3, 3, "Light", [], []]], "Ruth": []}
        register = {"Genesis": {"sign": ["1:3-3"]}}
        with self.assertRaises(ValueError):
            review.index_treatments(register, books)
        register["Ruth"] = {}
        self.assertEqual(review.index_treatments(register, books),
                         {"Genesis": {"1:3-3": "sign"}, "Ruth": {}})
        books["Genesis"][0][4] = ["tracked"]
        with self.assertRaises(ValueError):
            review.index_treatments(register, books)

    def test_letter_and_quotation_have_disjoint_ranges(self):
        books = {"Romans": [[9, 25, 29, "", [], ""], [12, 1, 2, "", [], ""]]}
        groups = {"quotation": ["9:25-29"], "letter": ["12:1-2"]}
        self.assertEqual(check_treatments({"Romans": groups}, books),
                         {"quotation": 1, "letter": 1})

    def test_book_table_reconciles_with_drafts(self):
        from portrait_audit import review
        root = review.HERE
        report = (root / "portrait-audit.md").read_text(encoding="utf8")
        table = report.split("## Cast coverage by book", 1)[1]
        rows = [line.strip("|").split("|") for line in table.splitlines()
                if line.startswith("| ") and not line.startswith("| Book |")]
        self.assertEqual(len(rows), len(review.CODES) + 1)
        self.assertEqual(rows[-1][0].strip(), "Total")
        self.assertCountEqual([row[0].strip() for row in rows[:-1]], review.CODES.keys())
        totals = [0] * 4
        for title, *cells in rows[:-1]:
            slug = title.strip().lower().replace(" ", "-")
            with self.subTest(book=slug):
                lines = (root / (slug + ".txt")).read_text(encoding="utf8").splitlines()
                counts = [int(cell) for cell in cells]
                drafts, matched, held, empty = counts
                self.assertEqual(drafts, matched + held + empty)
                self.assertTrue(all(n >= 0 for n in counts))
                self.assertEqual(drafts, sum(" | " in line for line in lines))
                self.assertEqual(empty, sum(" - | " in line for line in lines))
                totals = [a + b for a, b in zip(totals, counts)]
        self.assertEqual(totals, [int(cell) for cell in rows[-1][1:]])

    def test_conditional_cast_checks_every_identity_on_each_appearance(self):
        from portrait_audit import conditional_cast
        guidance = [dict(id=key, treatment="Identity review") for key in "abc"]
        books = {"Genesis": [[26, 7, 11, "", ["a"], ["a"]],
                             [26, 26, 33, "", ["a", "b"], ["a", "b"]]]}
        stages = {"Genesis": {"26:7-11": {"a": ["identity-review"]},
                              "26:26-33": {"a": ["identity-review"], "b": ["identity-review"]}}}
        self.assertEqual(conditional_cast(guidance, books, stages),
                         dict(in_cast=2, outside_cast=1, sections=2, appearances=3))
        for labels in ([], ["older-adult"]):
            stages["Genesis"]["26:26-33"]["a"] = labels
            with self.assertRaises(ValueError):
                conditional_cast(guidance, books, stages)

    def test_offscreen_anchors_match_current_drafts(self):
        import json
        from portrait_audit import HERE, offscreen_review, review
        register = json.loads((HERE / "offscreen-review.json").read_text(encoding="utf8"))
        books = {}
        for book in {a.rsplit(" ", 1)[0] for row in register for a in row["anchors"]}:
            self.assertIn(book, review.CODES)
            path = HERE / (book.lower().replace(" ", "-") + ".txt")
            books[book] = []
            for line in path.read_text(encoding="utf8").splitlines():
                if not line.strip() or line.startswith("#"):
                    continue
                chapter, span = line.split()[0].split(":")
                bounds = span.split("-")
                books[book].append([int(chapter), int(bounds[0]), int(bounds[-1]), "", []])
        result = offscreen_review(register, {row["id"] for row in register}, books)
        self.assertEqual(result["documented"], 14)

    def test_offscreen_review_reports_changed_cast_and_selection(self):
        from portrait_audit import offscreen_review
        books = {"1 Chronicles": [[1, 34, 42, "Register", ["a"], {}]]}
        entry = dict(id="a", treatment="lettering", anchors=["1 Chronicles 1:41"])
        records = [entry, dict(entry, id="b"), dict(entry, id="c")]
        self.assertEqual(offscreen_review(records, {"a", "b", "d"}, books),
                         dict(outside_cast=2, documented=1, unreviewed=1,
                              now_cast=1, no_longer_selected=1))
        for invalid in ([entry, entry], [dict(entry, anchors=[])],
                        [dict(entry, anchors=["1 Chronicles 1:43"])]):
            with self.assertRaises(ValueError):
                offscreen_review(invalid, set(), books)

    def test_open_casting_matches_unresolved_treatments(self):
        import json
        from pathlib import Path
        root = Path(__file__).parent
        register = json.loads((root / "scene-treatments.json").read_text(encoding="utf8"))
        expected = [(book, ref) for book, groups in register.items()
                    for ref in groups.get("unresolved", [])]
        rows = []
        for line in (root / "open-casting.md").read_text(encoding="utf8").splitlines():
            if not line.startswith("|") or line.startswith(("| Book |", "|---")):
                continue
            book, ref, staging, question = (part.strip() for part in line.strip("|").split("|"))
            self.assertTrue(staging and question, (book, ref))
            rows.append((book, ref))
        self.assertCountEqual(rows, expected)
        summary = (root / "portrait-audit.md").read_text(encoding="utf8")
        self.assertIn(f"covers all {len(expected)} unresolved sections.", summary)
        treatments = (root / "scene-treatments.md").read_text(encoding="utf8")
        self.assertIn(f"| unresolved | {len(expected)} |", treatments)

    def test_registered_treatments_and_scouts(self):
        import json
        from pathlib import Path
        root = Path(__file__).parent
        register = json.loads((root / "scene-treatments.json").read_text(encoding="utf8"))
        from portrait_audit import review
        self.assertEqual(set(register), set(review.CODES))
        self.assertIn("7:4-8", register["Revelation"]["register"])
        self.assertIn("15:13-21", register["Acts"]["unresolved"])
        for book in register:
            lines = (root / (book.lower().replace(" ", "-") + ".txt")).read_text(encoding="utf8").splitlines()
            empty = [line.split()[0] for line in lines if " - | " in line]
            self.assertCountEqual(empty, [ref for refs in register[book].values() for ref in refs])
        self.assertEqual(self.deut["1:19-25"][1:], self.nu["13:1-16"][1:13])

    def test_scouts_and_land_register(self):
        names = self.nu["13:1-16"]
        scouts, fathers = names[1:13], names[13:]
        self.assertEqual(len(set(scouts)), 12)
        self.assertEqual(len(set(fathers)), 12)
        self.assertTrue(set(scouts).isdisjoint(fathers))
        self.assertEqual(self.nu["13:17-25"][4:], ["exodus/moses"] + scouts)
        self.assertEqual(scouts, self.nu["13:26-33"][2:])
        self.assertEqual(scouts, self.nu["14:26-38"][2:])
        self.assertEqual(self.deut["1:41-46"], ["exodus/moses"])
        self.assertEqual(scouts[4], "exodus/joshua")
        self.assertEqual(fathers[4], "exodus/nun-father-of-joshua")
        land = self.nu["34:16-29"]
        self.assertEqual(len(set(land)), 22)
        self.assertEqual(land[2], scouts[2])
        self.assertEqual(land[12], fathers[2])
        self.assertEqual(land[13], "numbers/ammihud-father-of-shemuel")
        self.assertEqual(land[-1], "numbers/ammihud-father-of-pedahel")

    def test_royal_registers(self):
        east = self.jos["12:1-6"]
        west = self.jos["12:7-24"]
        self.assertEqual(east, ["exodus/moses", "numbers/sihon-king-of-the-amorites",
                                "numbers/og-king-of-bashan"])
        self.assertEqual(len(west), 28)
        self.assertEqual(len(set(west)), 28)
        self.assertEqual(west[5], "joshua/debir-king-of-eglon")
        self.assertEqual(west[7], "joshua/king-of-debir")
        self.assertEqual(west[-1], "joshua/king-of-tirzah")
        self.assertFalse(set(west) & {"numbers/king-arad-the-canaanite",
                                      "joshua/king-of-shimron", "joshua/hoham-king-of-hebron"})
        self.assertIn("joshua/king-of-shimron", self.jos["11:1-9"])
        self.assertIn("numbers/king-arad-the-canaanite", self.nu["21:1-3"])
        self.assertEqual(self.nu["31:1-12"][2:], self.jos["13:15-23"][:-1])
        self.assertNotIn("numbers/zur-father-of-cozbi", self.nu["31:1-12"])
        self.assertIn("numbers/zur-father-of-cozbi", self.nu["25:10-18"])

    def test_ruth_register(self):
        self.assertEqual(self.ru["4:18-22"], [
            "genesis/pharez", "genesis/hezron-son-of-pharez", "ruth/ram-son-of-hezron",
            "exodus/amminadab", "exodus/naashon", "ruth/salmon-father-of-boaz",
            "ruth/boaz", "ruth/obed-son-of-boaz", "ruth/jesse-father-of-david", "ruth/david"])

    def test_oracle_identities(self):
        self.assertEqual(self.ezekiel["28:1-10"], ["ezekiel/prince-of-tyrus-oracle"])
        self.assertFalse(self.ezekiel["28:11-19"])
        self.assertEqual(self.ezekiel["29:1-7"], ["ezekiel/pharaoh-river-oracle"])
        for ref in ("38:1-9", "38:10-16", "39:1-8"):
            self.assertEqual(self.ezekiel[ref], ["ezekiel/gog-of-magog-oracle"])
        for ref in ("52:12-16", "52:24-27", "52:28-30"):
            self.assertIn("2-kings/nebuzaradan", self.jer[ref])

    def test_hebron_order(self):
        a, s, t, father = self.nu["13:17-25"][:4]
        self.assertEqual(father, "numbers/anak")
        self.assertEqual([s, a, t], self.jos["15:13-19"][1:4])
        self.assertEqual([s, a, t], self.jdg["1:8-15"][:3])
        self.assertEqual(self.gen["46:8-25"][-1], "genesis/shaul-mother")

    def test_household_panels(self):
        princes = self.gen["25:12-18"][1:]
        self.assertEqual(len(set(princes)), 12)
        self.assertEqual(princes, self.chr["1:28-33"][2:14])
        self.assertEqual(princes[7], "genesis/hadar-son-of-ishmael")
        self.assertEqual(self.gen["25:1-6"][1:-1], self.chr["1:28-33"][14:])
        roll = self.gen["46:8-25"]
        self.assertEqual(len(roll), len(set(roll)))
        self.assertTrue(set(self.chr["2:1-5"][:12]) <= set(roll))
        self.assertIn("genesis/hezron-son-of-reuben", roll)
        self.assertIn("genesis/hezron-son-of-pharez", roll)
        self.assertNotIn("genesis/hezron-son-of-reuben", self.chr["2:1-5"])
        register = self.gen["35:21-26"]
        self.assertEqual(register[:5], ["genesis/" + n for n in
                                       "jacob leah rachel bilhah zilpah".split()])
        sons = "reuben simeon levi judah issachar zebulun joseph benjamin dan naphtali gad asher"
        self.assertEqual(register[5:], ["genesis/" + n for n in sons.split()])
        self.assertCountEqual(register[5:], self.ex["1:1-7"])
        self.assertIn("genesis/dinah", self.gen["46:8-25"])
        self.assertEqual(self.ex["1:1-7"][-1], "genesis/joseph")

    def test_two_hadads_and_same_order(self):
        kings = self.gen["36:31-39"][:8]
        self.assertEqual(kings, self.chr["1:43-54"][:8])
        self.assertEqual(self.gen["36:40-43"][1:], self.chr["1:43-54"][8:15])
        self.assertEqual(self.gen["36:31-39"][8:], self.chr["1:43-54"][15:])
        self.assertNotIn("genesis/mezahab", self.gen["36:31-39"])
        self.assertEqual(len(set(kings)), 8)
        self.assertEqual(kings[3], "genesis/hadad-son-of-bedad")
        self.assertEqual(kings[7], "genesis/hadar-king-of-edom")

    def test_genesis_groups(self):
        self.assertEqual(len(set(self.gen["7:11-16"])), 8)
        kings = self.gen["14:1-7"]
        self.assertEqual(len(set(kings)), 9)
        self.assertEqual(self.gen["14:8-12"][:9], kings[4:] + kings[2:4] + kings[:2])
        self.assertEqual(self.gen["22:20-24"][0], "genesis/abraham")
        self.assertIn("genesis/aram-son-of-kemuel", self.gen["22:20-24"])
        self.assertNotIn("genesis/aram-son-of-shem", self.gen["22:20-24"])
        self.assertNotIn("genesis/eliezer", self.gen["24:50-61"])
        self.assertIn("genesis/potipherah", self.gen["41:37-45"])
        self.assertNotIn("genesis/potiphar", self.gen["41:37-45"])

    def test_seir_and_esau(self):
        horites = self.gen["36:20-30"]
        combined = self.chr["1:34-42"]
        self.assertEqual(combined[-len(horites):], horites)
        self.assertEqual(set(self.gen["36:9-14"][1:]), set(combined[3:-len(horites)]))
        self.assertEqual(self.gen["36:15-19"].count("genesis/korah-son-of-esau"), 1)
        self.assertFalse(set(combined) & {
            "genesis/anah-son-of-seir", "genesis/anah-child-of-zibeon",
            "genesis/dishon-son-of-seir", "genesis/dishon-child-of-anah",
            "genesis/timna", "genesis/korah-eliphaz-list"})
        self.assertIn("genesis/uz-son-of-dishan", horites)
        self.assertNotIn("genesis/uz-son-of-aram", horites)

    def test_branches(self):
        self.assertEqual(self.gen["10:1-5"], self.chr["1:5-7"])
        self.assertEqual(self.gen["10:6-14"] + self.gen["10:15-20"][1:], self.chr["1:8-16"])
        self.assertFalse({"genesis/kittim", "genesis/dodanim"} & set(self.chr["1:5-7"]))
        shem = self.chr["1:17-27"]
        self.assertFalse({"genesis/mash", "genesis/meshech", "genesis/obal",
                          "genesis/nahor-brother-of-abraham"} & set(shem))
        self.assertTrue(set(self.gen["11:10-26"]) <= set(shem))
        self.assertEqual(shem.count("genesis/abraham"), 1)


class NumbersContinuityTests(unittest.TestCase):
    def test_leaders_by_day_and_company(self):
        import json
        from pathlib import Path
        root = Path(__file__).parent
        tokens = json.loads((root / "family-review.json").read_text(encoding="utf8"))["people"]
        sections = {}
        for line in (root / "numbers.txt").read_text(encoding="utf8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            ref, *cast = line.split("|")[0].split()
            sections[ref] = cast
        days = [tokens[k] for ref in ("7:10-17", "7:18-29", "7:30-47", "7:48-65", "7:66-83")
                for k in sections[ref]]
        self.assertEqual(len(set(days)), 12)
        self.assertEqual(days, ["exodus/naashon"] + ["numbers/" + pair for pair in (
            "nethaneel-son-of-zuar", "eliab-son-of-helon", "elizur-son-of-shedeur",
            "shelumiel-son-of-zurishaddai", "eliasaph-son-of-deuel", "elishama-son-of-ammihud",
            "gamaliel-son-of-pedahzur", "abidan-son-of-gideoni", "ahiezer-son-of-ammishaddai",
            "pagiel-son-of-ocran", "ahira-son-of-enan")])
        self.assertEqual([tokens[k] for k in sections["10:11-28"]], days)
        camps = sections["2:1-9"][2:] + sections["2:10-17"] + sections["2:18-34"]
        self.assertEqual([tokens[k] for k in camps], days)
        self.assertEqual(sections["7:1-9"][:2], ["Moses", "Ithamar"])
        self.assertEqual(sections["7:1-9"][2:], camps)
        self.assertEqual([tokens[k] for k in sections["1:20-46"][2:]],
                         days[3:6] + days[:3] + days[6:])
        self.assertEqual([tokens[k] for k in sections["1:1-19"][2:14]],
                         [days[i] for i in (3, 4, 0, 1, 2, 6, 7, 8, 9, 10, 5, 11)])


if __name__ == "__main__":
    unittest.main()
