"""Synthetic revision checks. No credentials or private records required."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import unittest
from unittest.mock import Mock

spec = spec_from_file_location('section_review', Path(__file__).with_name('coverage.py'))
review = module_from_spec(spec)
spec.loader.exec_module(review)


class CanonTests(unittest.TestCase):
    def test_isaiah_children_and_king_title(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        parents = {(a, b) for a, rel, b, _ in data["links"] if rel == "parent_of"}
        for pair in (("Isaiah", "ShearIsa"), ("Isaiah", "MaherIsa"), ("ProphetessIsa", "MaherIsa")):
            self.assertIn(pair, parents)
        self.assertNotIn(("ProphetessIsa", "ShearIsa"), parents)
        self.assertTrue(any(x["person"] == "KingOfBelaGeRoll" and x["action"] == "hold"
                            and "Isaiah 6:5" in x["review"] for x in data["anchor_reviews"]))
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Matthew 1:18-25", "recalls", "Isaiah 7:10-16"], links)

    def test_isaiah_opening_reigns_and_brothers(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        kings = {b for a, rel, b, ref in data["links"] if a == "Isaiah"
                 and rel == "saw_vision_during_reign_of" and ref == "Isaiah 1:1"}
        self.assertEqual(kings, {"UzziahAdult", "JothamKing", "Ahaz", "Hezekiah"})
        self.assertIn(["PetitionerIsa", "sibling_of", "RefuserIsa", "Isaiah 3:6"], data["links"])
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Micah 4:1-5", "parallel", "Isaiah 2:1-5"], links)
        self.assertIn(["Isaiah 2:1-5", "parallel", "Joel 3:9-16"], links)

    def test_song_complete_links_and_keeper(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        linked = {ref for a, _, b in links for ref in (a, b)}
        for row in (review.HERE / "song-of-solomon.txt").read_text(encoding="utf8").splitlines():
            self.assertIn("Song of Solomon " + row.split()[0], linked)
        self.assertIn(["Song of Solomon 5:1-1", "continues", "Song of Solomon 4:12-16"], links)
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertNotEqual(data["people"]["TenantSong"], data["people"]["KeeperSong"])
        self.assertIn(["TenantSong", "leased_vineyard_from", "Solomon", "Song of Solomon 8:11"], data["links"])

    def test_song_roles_and_maternal_evidence(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertNotEqual(data["people"]["KeeperSong"], data["people"]["Shulamite"])
        self.assertIn(["VineMother", "parent_of", "KeeperSong", "Song of Solomon 1:6"], data["links"])
        self.assertIn(["Bathsheba", "crowned", "Solomon", "Song of Solomon 3:11"], data["links"])
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for ref in ("2 Samuel 12:24-25", "1 Kings 2:19-25"):
            self.assertIn(["Song of Solomon 3:6-11", "parallel", ref], links)

    def test_ecclesiastes_complete_reading_and_siege(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        linked = {ref for a, _, b in links for ref in (a, b)}
        for row in (review.HERE / "ecclesiastes.txt").read_text(encoding="utf8").splitlines():
            self.assertIn("Ecclesiastes " + row.split()[0], linked)
        self.assertIn(["Ecclesiastes 12:1-7", "continues", "Ecclesiastes 11:7-10"], links)
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["WiseEc", "delivered_city_besieged_by", "SiegeEc", "Ecclesiastes 9:14-15"], data["links"])

    def test_ecclesiastes_vows_enjoyment_and_judgment(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source, target in (("5:1-7", "Deuteronomy 23:15-25"),
                               ("6:1-6", "Ecclesiastes 5:18-20"),
                               ("7:15-22", "1 Kings 8:41-53"),
                               ("8:10-14", "Ecclesiastes 7:15-22")):
            self.assertIn(["Ecclesiastes " + source, "parallel", target], links)

    def test_ecclesiastes_royal_comparison_and_mortality(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for target in ("1 Kings 3:5-15", "1 Kings 11:40-43"):
            self.assertIn(["Ecclesiastes 1:12-18", "parallel", target], links)
        self.assertIn(["Ecclesiastes 3:16-22", "parallel", "Ecclesiastes 12:1-7"], links)
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertNotEqual(data["people"]["PreacherEc"], data["people"]["Solomon"])

    def test_proverbs_reading_links_and_closing_households(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        linked = {ref for a, _, b in links for ref in (a, b)}
        for row in (review.HERE / "proverbs.txt").read_text(encoding="utf8").splitlines():
            self.assertIn("Proverbs " + row.split()[0], linked)
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["JakehPr", "parent_of", "AgurPr", "Proverbs 30:1"], data["links"])
        for listener in ("IthielPr", "UcalPr"):
            self.assertIn(["AgurPr", "addressed", listener, "Proverbs 30:1"], data["links"])
        self.assertIn(["MotherPr", "instructed", "LemuelPr", "Proverbs 31:1-9"], data["links"])
        self.assertNotEqual(data["people"]["MotherPr"], data["people"]["VirtuousPr"])
        self.assertIn(["HusbandPr", "trusted", "VirtuousPr", "Proverbs 31:11"], data["links"])

    def test_proverbs_copyists_and_context(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["CopyistPr", "served", "Hezekiah", "Proverbs 25:1"], data["links"])
        self.assertIn(["CopyistPr", "copied_proverbs_of", "Solomon", "Proverbs 25:1"], data["links"])
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for ref in ("1 Kings 4:29-34", "2 Kings 18:1-8", "Luke 14:7-14"):
            self.assertIn(["Proverbs 25:1-7", "parallel", ref], links)

    def test_proverbs_landmarks_and_words_of_the_wise(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source in ("22:22-29", "23:9-18"):
            self.assertIn(["Proverbs " + source, "parallel", "Deuteronomy 19:14-21"], links)
        self.assertIn(["Proverbs 24:23-29", "parallel", "Proverbs 22:17-21"], links)
        self.assertIn(["Proverbs 6:6-11", "parallel", "Proverbs 24:30-34"], links)

    def test_proverbs_19_to_21_repeated_images(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source, target in (("19:24-29", "Proverbs 26:13-16"),
                               ("20:16-23", "Proverbs 27:7-16"),
                               ("21:9-16", "Proverbs 25:23-28"),
                               ("21:24-31", "Psalms 33:13-19")):
            self.assertIn(["Proverbs " + source, "parallel", target], links)

    def test_proverbs_plans_furnace_and_speech(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source, target in (("16:1-9", "21:1-8"), ("17:1-8", "27:17-22"),
                               ("18:1-8", "26:17-28"), ("18:16-24", "17:9-17")):
            self.assertIn(["Proverbs " + source, "parallel", "Proverbs " + target], links)

    def test_proverbs_fountain_road_and_meal_parallels(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source, target in (("14:19-27", "13:13-18"), ("14:9-18", "16:25-33"),
                               ("15:8-17", "17:1-8"), ("15:25-33", "18:9-15")):
            self.assertIn(["Proverbs " + source, "parallel", "Proverbs " + target], links)

    def test_proverbs_balances_and_tillage(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for ref in ("Leviticus 19:29-37", "Proverbs 16:10-15", "Proverbs 20:16-23"):
            self.assertIn(["Proverbs 11:1-8", "parallel", ref], links)
        self.assertIn(["Proverbs 12:8-14", "parallel", "Proverbs 28:19-28"], links)

    def test_proverbs_9_invitations_and_intervening_counsel(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Proverbs 9:13-18", "parallel", "Proverbs 9:1-6"], links)
        self.assertIn(["Proverbs 9:7-12", "continues", "Proverbs 9:1-6"], links)
        self.assertIn(["Proverbs 9:13-18", "continues", "Proverbs 9:7-12"], links)
        self.assertIn(["Proverbs 8:22-31", "parallel", "Job 38:1-11"], links)

    def test_proverbs_7_report_and_response(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["WomanPr", "addressed", "SimplePr", "Proverbs 7:13-15"], data["links"])
        self.assertIn(["WomanPr", "reported_whereabouts_of", "AbsentPr", "Proverbs 7:19-20"], data["links"])
        self.assertIn(["SimplePr", "followed", "WomanPr", "Proverbs 7:22"], data["links"])
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Proverbs 6:6-11", "parallel", "Proverbs 24:30-34"], links)

    def test_proverbs_opening_attribution_and_counsel(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Proverbs 1:1-7", "parallel", "1 Kings 4:29-34"], links)
        self.assertIn(["Proverbs 1:20-33", "parallel", "Proverbs 8:1-11"], links)
        self.assertIn(["Hebrews 12:4-11", "recalls", "Proverbs 3:1-12"], links)
        self.assertIn(["James 4:4-10", "recalls", "Proverbs 3:27-35"], links)

    def test_all_psalter_sections_have_scene_links(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        linked = {ref for a, _, b in links for ref in (a, b)}
        rows = (review.HERE / "psalms.txt").read_text(encoding="utf8").splitlines()
        for row in rows:
            self.assertIn("Psalms " + row.split()[0], linked)

    def test_psalter_closing_songs(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for prior in ("145:14-21", "149:1-5", "98:4-9"):
            self.assertIn(["Psalms 150:3-6", "parallel", "Psalms " + prior], links)
        self.assertIn(["Psalms 149:6-9", "continues", "Psalms 149:1-5"], links)

    def test_psalms_135_136_kings_and_refrain(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for song in ("Psalms 135:8-14", "Psalms 136:17-22"):
            for target in ("Numbers 21:21-32", "Numbers 21:33-35", "Joshua 12:1-6"):
                self.assertIn([song, "recalls", target], links)
        self.assertIn(["Psalms 136:23-26", "continues", "Psalms 136:17-22"], links)

    def test_songs_of_degrees_vows_and_anointing(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Psalms 132:1-5", "parallel", "2 Samuel 7:1-3"], links)
        self.assertIn(["Psalms 132:11-18", "recalls", "2 Samuel 7:4-17"], links)
        self.assertIn(["Acts 2:22-36", "recalls", "Psalms 132:11-18"], links)
        self.assertIn(["Psalms 133:1-3", "parallel", "Leviticus 8:10-13"], links)

    def test_psalm_119_stanzas_in_order(self):
        lines = (review.HERE / "psalms.txt").read_text(encoding="utf8").splitlines()
        rows = [line.split(" | ") for line in lines if line.startswith("119:")]
        refs = [f"119:{v}-{v + 7}" for v in range(1, 177, 8)]
        self.assertEqual([r[0].split()[0] for r in rows], refs)
        labels = ("ALEPH BETH GIMEL DALETH HE VAU ZAIN CHETH TETH JOD CAPH "
                  "LAMED MEM NUN SAMECH AIN PE TZADDI KOPH RESH SCHIN TAU")
        self.assertEqual([r[1].split(".")[0] for r in rows], labels.split())
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for prior, current in zip(refs, refs[1:]):
            self.assertIn(["Psalms " + current, "continues", "Psalms " + prior], links)

    def test_psalms_114_to_118_distinct_crossings_and_citations(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for target in ("Exodus 14:21-25", "Joshua 3:14-17"):
            self.assertIn(["Psalms 114:1-4", "recalls", target], links)
        self.assertIn(["Matthew 21:33-46", "recalls", "Psalms 118:19-24"], links)
        self.assertIn(["Matthew 21:1-11", "recalls", "Psalms 118:25-29"], links)
        self.assertIn(["Psalms 118:10-18", "parallel", "Exodus 15:1-12"], links)

    def test_psalm_107_and_113_comparisons(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for scene in ("Matthew 8:23-27", "Mark 4:35-41", "Luke 8:22-25"):
            self.assertIn(["Psalms 107:23-32", "parallel", scene], links)
        self.assertIn(["Psalms 113:6-9", "parallel", "1 Samuel 2:1-10"], links)
        self.assertIn(["Psalms 110:1-4", "parallel", "Genesis 14:17-20"], links)

    def test_psalms_book_four_history(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for episode in ("37:18-28", "39:13-20", "41:9-16", "41:37-45", "46:5-7"):
            self.assertIn(["Psalms 105:16-23", "recalls", "Genesis " + episode], links)
        for sign in ("10:21-23", "7:19-25", "8:20-24", "8:16-19", "12:29-36"):
            self.assertIn(["Psalms 105:24-36", "recalls", "Exodus " + sign], links)
        self.assertIn(["1 Chronicles 16:34-36", "parallel", "Psalms 106:47-48"], links)

    def test_psalm_99_separate_intercessors(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for scene in ("Exodus 33:7-11", "Numbers 12:1-8", "1 Samuel 7:5-12"):
            self.assertIn(["Psalms 99:6-9", "parallel", scene], links)
        for scene in ("Psalms 102:23-28", "Psalms 104:1-9"):
            self.assertIn(["Hebrews 1:5-14", "recalls", scene], links)

    def test_psalm_95_quotation_crosses_scene_boundary(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for quote in ("Hebrews 3:7-11", "Hebrews 3:12-15", "Hebrews 4:6-10"):
            for section in ("Psalms 95:1-7", "Psalms 95:8-11"):
                self.assertIn([quote, "recalls", section], links)
        for quote in ("Matthew 4:5-11", "Luke 4:1-13"):
            self.assertIn([quote, "recalls", "Psalms 91:9-16"], links)

    def test_ezrahite_heading_reviews(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        for person, heading in (("HemanWiseC", "Psalms 88:1"), ("EthanWiseC", "Psalms 89:1")):
            self.assertTrue(any(item["person"] == person and item["action"] == "hold"
                                and heading in item["review"] for item in data["anchor_reviews"]))
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["John 10:31-42", "recalls", "Psalms 82:5-8"], links)

    def test_psalm_78_shepherd_and_meribah(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Psalms 78:65-72", "recalls", "1 Samuel 16:6-13"], links)
        self.assertIn(["Psalms 78:65-72", "parallel", "2 Samuel 7:4-17"], links)
        for passage in ("Exodus 17:5-7", "Numbers 20:7-13"):
            self.assertIn(["Psalms 81:6-10", "parallel", passage], links)

    def test_psalm_77_heading_and_leaders(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["AsaphSinger", "directed_psalm_to", "JeduthunC", "Psalms 77:1"], data["links"])
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Psalms 77:16-20", "recalls", "Exodus 14:21-25"], links)
        self.assertIn(["Psalms 77:16-20", "parallel", "Micah 6:4-4"], links)
        rows = (review.HERE / "psalms.txt").read_text(encoding="utf8").splitlines()
        self.assertTrue(any(row.startswith("77:16-20 Moses Aaron | ") for row in rows))

    def test_psalms_book_two_close(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source in ("John 2:12-17", "Romans 15:1-6"):
            self.assertIn([source, "recalls", "Psalms 69:5-12"], links)
        for source in ("Matthew 27:33-44", "John 19:28-30"):
            self.assertIn([source, "recalls", "Psalms 69:13-21"], links)
        self.assertIn(["Psalms 72:15-20", "parallel", "Ruth 4:18-22"], links)

    def test_psalms_crossing_and_procession(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Psalms 66:1-7", "recalls", "Exodus 14:21-25"], links)
        self.assertIn(["Psalms 66:1-7", "parallel", "Joshua 3:14-17"], links)
        self.assertIn(["Psalms 68:7-14", "parallel", "Judges 5:1-11"], links)
        self.assertIn(["Ephesians 4:7-10", "recalls", "Psalms 68:15-23"], links)

    def test_psalm_cave_and_valley_comparisons(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for cave in ("1 Samuel 22:1-5", "1 Samuel 24:1-7"):
            self.assertIn(["Psalms 57:1-6", "parallel", cave], links)
        for valley in ("2 Samuel 8:13-18", "1 Chronicles 18:9-13"):
            self.assertIn(["Psalms 60:1-5", "parallel", valley], links)
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertNotEqual(data["people"]["GuidePsalm55"], data["people"]["FriendPsalm41"])

    def test_psalm_reports_and_family(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["DavidMother", "parent_of", "DavidPsalm", "1 Samuel 22:3"], data["links"])
        self.assertIn(["Doeg", "reported_to", "SaulKing", "Psalms 52:1"], data["links"])
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Psalms 54:1-3", "recalls", "1 Samuel 23:19-29"], links)
        self.assertIn(["Psalms 54:1-3", "parallel", "1 Samuel 26:1-12"], links)

    def test_psalms_korah_and_royal_roles(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for section in ("1-5", "6-11"):
            self.assertIn(["Psalms 43:1-5", "parallel", "Psalms 42:" + section], links)
        self.assertIn(["Hebrews 1:5-14", "recalls", "Psalms 45:1-9"], links)
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["QueenPsalm45", "stood_at_right_hand_of", "KingPsalm45", "Psalms 45:9"], data["links"])

    def test_psalm_39_and_41_roles(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["DavidPsalm", "directed_psalm_to", "JeduthunC", "Psalms 39:1"], data["links"])
        self.assertIn(["DavidPsalm", "trusted", "FriendPsalm41", "Psalms 41:9"], data["links"])
        self.assertEqual(data["people"]["FriendPsalm41"], "psalms/familiar-friend-41")
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["John 13:12-20", "recalls", "Psalms 41:5-9"], links)
        self.assertIn(["Psalms 70:1-5", "parallel", "Psalms 40:11-17"], links)

    def test_psalm_34_identity_hold(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertNotEqual(data["people"]["AbimelechPsalm"], data["people"]["Achish"])
        self.assertTrue(any(item["person"] == "AbimelechPsalm" and item.get("candidate") == "Achish"
                            and item["action"] == "hold" for item in data["anchor_reviews"]))
        rows = (review.HERE / "psalms.txt").read_text(encoding="utf8").splitlines()
        cast = next(row for row in rows if row.startswith("34:1-7 ")).split(" | ")[0].split()[1:]
        self.assertEqual(cast, ["DavidFugitive"])

    def test_psalms_geography_and_quotations(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Psalms 29:5-9", "parallel", "Deuteronomy 3:1-11"], links)
        self.assertIn(["Luke 23:44-49", "recalls", "Psalms 31:1-8"], links)
        self.assertIn(["Romans 4:1-8", "recalls", "Psalms 32:1-5"], links)

    def test_david_song_overlapping_sections(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for psalm, sections in (("16-24", ["8-20", "21-31"]), ("25-36", ["21-31", "32-46"])):
            for section in sections:
                self.assertIn(["Psalms 18:" + psalm, "parallel", "2 Samuel 22:" + section], links)
        for section in ("6-11", "12-18"):
            self.assertIn(["Matthew 27:33-44", "recalls", "Psalms 22:" + section], links)

    def test_psalm_parallels_and_quotations(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for section in ("14:1-3", "14:4-7"):
            self.assertIn(["Psalms 53:1-6", "parallel", "Psalms " + section], links)
        for section in ("16:5-8", "16:9-11"):
            self.assertIn(["Acts 2:22-36", "recalls", "Psalms " + section], links)
        self.assertIn(["Acts 13:26-37", "recalls", "Psalms 16:9-11"], links)

    def test_psalm_headings(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["DavidLater", "fled_from", "Absalom", "Psalms 3:1"], data["links"])
        self.assertIn(["DavidPsalm", "sang_concerning_words_of", "CushBen", "Psalms 7:1"], data["links"])
        self.assertEqual(data["people"]["CushBen"], "psalms/cush-psalms-7-1")

    def test_job_restoration(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        for daughter in ("JemimaUz", "KeziaUz", "KerenUz"):
            self.assertIn(("JobRestored", "parent_of", daughter), edges)
            self.assertIn(("JobRestored", "gave_inheritance_to", daughter), edges)
        self.assertEqual({b for a, r, b in edges if a == "JobAsh" and r == "prayed_for"},
                         {"EliphazUz", "BildadUz", "ZopharUz"})

    def test_job_elihu(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("BarachelUz", "parent_of", "ElihuUz"), edges)
        self.assertIn(("ElihuUz", "of_kindred_of", "RamUz"), edges)
        self.assertNotIn(("RamUz", "parent_of", "BarachelUz"), edges)
        self.assertNotIn(("RamUz", "parent_of", "ElihuUz"), edges)
        for person in ("EliphazUz", "BildadUz", "ZopharUz", "JobAsh"):
            self.assertIn(("ElihuUz", "addressed", person), edges)

    def test_job_third_round(self):
        scenes = {line.split()[0]: line.split(" | ")[0].split()[1:]
                  for line in (review.HERE / "job.txt").read_text(encoding="utf8").splitlines()}
        for ref, cast in scenes.items():
            chapter = int(ref.split(":")[0])
            if 26 <= chapter <= 31:
                self.assertNotIn("ZopharUz", cast)
                self.assertEqual(["-" if chapter == 28 else "JobUz" if chapter == 29
                                  else "JobAsh"], cast)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Job 31:16-23", "recalls", "Job 22:1-11"], links)
        self.assertIn(["Job 28:20-28", "recalls", "Job 1:1-5"], links)

    def test_job_second_round(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["FatherUz", "parent_of", "JobUz", "Job 15:10"], data["links"])
        self.assertFalse(any(r == "parent_of" and v.startswith("Job 17:")
                             for _, r, _, v in data["links"]))
        self.assertEqual({"EliphazUz", "BildadUz", "ZopharUz"},
                         {b for a, r, b, v in data["links"]
                          if a == "JobAsh" and r == "requested_pity_from" and v == "Job 19:21"})
        paths = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for source in ("19:1-12", "21:17-26"):
            self.assertIn(["Job " + source, "parallel", "Job 18:5-14"], paths)

    def test_job_first_round(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        friends = {"EliphazUz", "BildadUz", "ZopharUz"}
        for relation in ("answered", "addressed"):
            self.assertEqual(friends, {b for a, r, b, v in data["links"]
                                       if a == "JobAsh" and r == relation and b in friends
                                       and int(v.split()[1].split(":")[0]) <= 14})
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Job 38:31-38", "parallel", "Job 9:1-13"], links)
        for speech in ("4:7-11", "8:1-7", "11:1-6"):
            self.assertIn(["Job 42:7-9", "recalls", "Job " + speech], links)

    def test_job_reports_and_companions(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        reports = [a for a, r, b, v in data["links"]
                   if r == "reported_to" and b == "JobUz" and v.startswith("Job 1:")]
        self.assertEqual(["OxNews", "FireNews", "CamelNews", "HouseNews"], reports)
        self.assertEqual({"EliphazUz", "BildadUz", "ZopharUz"},
                         {a for a, r, b, v in data["links"]
                          if r == "friend_of" and b == "JobAsh" and v == "Job 2:11"})
        scenes = (review.HERE / "job.txt").read_text(encoding="utf8").splitlines()
        first = next(s for s in scenes if s.startswith("1:1-5 "))
        self.assertFalse(any(t in first for t in ("JemimaUz", "KeziaUz", "KerenUz")))
        self.assertNotIn("EldestUz", next(s for s in scenes if s.startswith("42:13-15 ")))

    def test_esther_sons_and_authority(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        sons = {b for a, r, b in edges if a == "HamanE" and r == "parent_of"}
        scene = next(line for line in (review.HERE / "esther.txt").read_text(
            encoding="utf8").splitlines() if line.startswith("9:6-10 "))
        self.assertEqual(10, len(sons))
        self.assertEqual(sons, set(scene.split(" | ")[0].split()[1:]))
        self.assertFalse(any(("ZereshE", "parent_of", son) in edges for son in sons))
        self.assertEqual({"HamanE", "MordE"}, {b for a, r, b in edges
                                              if a == "AhasE" and r == "entrusted_ring_to"})
        self.assertIn(("EstherE", "appointed", "MordE"), edges)
        self.assertIn(("EstherE", "wrote_with", "MordE"), edges)

    def test_esther_kinship_and_court(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertEqual({"AbihailEsther", "EstherMother"},
                         {a for a, r, b in edges if r == "parent_of" and b == "EstherE"})
        self.assertIn(("MordE", "cousin_of", "EstherE"), edges)
        self.assertIn(("MordE", "raised_as_daughter", "EstherE"), edges)
        self.assertIn(("AbihailEsther", "uncle_of", "MordE"), edges)
        self.assertIn(("BigthanE", "conspired_with", "TereshE"), edges)
        self.assertNotIn(("BigthaEsther", "conspired_with", "TereshE"), edges)
        for role in ("commanded", "consulted"):
            self.assertEqual(7, sum(a == "AhasE" and r == role and v.startswith("Esther 1:")
                                    for a, r, _, v in data["links"]))

    def test_nehemiah_final_reforms(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("JoiadaFatherN", "parent_of", "JoiadaSon"), edges)
        self.assertIn(("JoiadaSon", "spouse_of", "SanballatDaughterN"), edges)
        self.assertNotIn(("SanballatN", "parent_of", "JoiadaSon"), edges)
        self.assertNotIn(("JonathanLine", "spouse_of", "SanballatDaughterN"), edges)
        self.assertEqual({"ShelemiahTreasury", "ZadokTreasury", "PedaiahTreasury"},
                         {b for a, r, b, v in data["links"]
                          if r == "appointed" and v == "Nehemiah 13:13"})
        self.assertEqual(["ArtaxCourt"], [x["candidate"] for x in data["anchor_reviews"]
                                         if "Nehemiah 13:6" in x["review"]])

    def test_nehemiah_priests_and_dedication(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        line = ["JeshuaHigh", "JoiakimLine", "EliashibLine", "JoiadaLine",
                "JonathanLine", "JadduaLine"]
        for a, b in zip(line, line[1:]):
            self.assertIn((a, "parent_of", b), edges)
        self.assertNotIn(("EliashibLine", "parent_of", "NehJohanan12v23"), edges)
        houses = [(a, b) for a, r, b, v in data["links"]
                  if r == "represented_house_of" and v.startswith("Nehemiah 12:")]
        self.assertEqual(20, len(houses))
        self.assertEqual(["NehMoadiah12v17"], [b for a, b in houses if a == "NehPiltai12v17"])
        self.assertEqual(2, sum(b.startswith("NehJedaiah") for _, b in houses))
        self.assertIn(("NehJonathan12v35", "named_father_of", "ZechariahTrumpet"), edges)
        self.assertNotIn(("NehJonathan12v35", "parent_of", "ZechariahTrumpet"), edges)
        self.assertNotIn(("MattaniahClean", "parent_of", "EzraShemaiah16"), edges)

    def test_nehemiah_resident_lines(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        parents = {(a, b) for a, r, b, _ in data["links"] if r == "parent_of"}
        chain = ["Resident" + n + "12" for n in (
            "Pashur", "Zechariah", "Amzi", "Pelaliah", "Jeroham", "Adaiah")]
        self.assertTrue(set(zip(chain, chain[1:])) <= parents)
        self.assertNotIn((chain[0], chain[4]), parents)
        self.assertIn(("ResidentJoed7", "ResidentMeshullam7"), parents)
        self.assertIn(("ResidentMeshullam7", "SalluN"), parents)
        self.assertNotIn(("ChrHodaviah1Chronicles97", "ResidentMeshullam7"), parents)
        self.assertIn(("ResidentHilkiah11", "SeraiahResident"), parents)

    def test_nehemiah_seals_and_repeated_names(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        seals = [b for a, r, b, v in data["links"] if a == "NehemiahGov"
                 and r == "sealed_with" and v.startswith("Nehemiah 10:")]
        self.assertEqual(83, len(seals))
        self.assertEqual(83, len(set(seals)))
        self.assertIn("JeshuaSeal", seals)
        self.assertNotIn("JeshuaHigh", seals)
        self.assertEqual({"HananRoll10v10", "HananRoll10v22", "HananRoll10v26"},
                         {t for t in seals if t.startswith("HananRoll")})
        self.assertEqual(3, sum(t.startswith("HodijahRoll") for t in seals))
        self.assertEqual(3, sum(t.startswith("ShebaniahRoll") for t in seals))
        self.assertEqual(3, len({data["people"][t] for t in (
            "BaniRoll9v4", "BaniRoll9v4Second", "BaniRoll9v5")}))

    def test_nehemiah_water_gate(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        def group(kind, ref):
            return {a for a, r, b, v in data["links"]
                    if r == kind and b == "EzraScribe" and v == ref}
        right = group("stood_on_right_of", "Nehemiah 8:4")
        left = group("stood_on_left_of", "Nehemiah 8:4")
        teachers = group("taught_with", "Nehemiah 8:7-9")
        self.assertEqual((6, 7, 13), (len(right), len(left), len(teachers)))
        self.assertEqual(26, len(right | left | teachers))
        self.assertIn("HilkiahPlatform", right)
        self.assertNotIn("ChrHilkiah1Chronicles613", right)
        self.assertNotEqual(data["people"]["MaaseiahPlatform"], data["people"]["MaaseiahTeacher"])

    def test_nehemiah_marriages_and_letters(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("TobiahN", "parent_of", "JohananTobiah"), edges)
        self.assertIn(("TobiahN", "spouse_of", "ShechaniahDaughterN"), edges)
        self.assertIn(("JohananTobiah", "spouse_of", "MeshullamDaughterN"), edges)
        self.assertIn(("MeshullamBuilder", "parent_of", "MeshullamDaughterN"), edges)
        self.assertNotIn(("MeshullamGate", "parent_of", "MeshullamDaughterN"), edges)
        self.assertNotIn(("ShechaniahDaughterN", "parent_of", "JohananTobiah"), edges)
        self.assertEqual({"TobiahN", "SanballatN"},
                         {a for a, r, b in edges if r == "hired" and b == "ShemaiahTrap"})

    def test_nehemiah_builders(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("HachaliahN", "parent_of", "NehemiahGov"), edges)
        self.assertIn(("Wallazbuk16", "parent_of", "NehemiahAzbuk"), edges)
        self.assertNotIn(("HachaliahN", "parent_of", "NehemiahAzbuk"), edges)
        self.assertIn(("WallBerechiah4", "parent_of", "MeshullamBuilder"), edges)
        self.assertIn(("Wallbesodeiah6", "parent_of", "MeshullamGate"), edges)
        self.assertEqual({"SanballatN", "TobiahN", "GeshemN"},
                         {a for a, r, b, v in data["links"]
                          if r == "opposed" and b == "NehemiahGov" and v == "Nehemiah 2:19-20"})

    def test_ezra_register_entries(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        rows = [(a, b, ref) for a, r, b, ref in data["links"]
                if r == "listed_with" and ref.startswith("Ezra 10:")]
        people = {data["people"][t] for a, b, _ in rows for t in (a, b)}
        self.assertEqual(113, len(people))
        self.assertIn("ezra/kelita-ezra-10-23", people)
        self.assertEqual(8, len({t for a, b, ref in rows if ref == "Ezra 10:31-32"
                                 for t in (a, b)}))
        self.assertEqual(3, sum(p.startswith("ezra/eliezer-") for p in people))
        self.assertNotIn("ezra/eliezer-ezra-8-16", people)

    def test_ezra_delegation_and_custody(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        envoys = {a for a, r, b in edges if r == "sent_to" and b == "IddoCasiphia"}
        self.assertEqual(11, len(envoys))
        self.assertTrue({"ElnathanA", "ElnathanB", "ElnathanC"} <= envoys)
        self.assertTrue(all(("EzraScribe", "summoned", a) in edges for a in envoys))
        self.assertIn(("PhinehasWeigh", "parent_of", "EleazarE"), edges)
        self.assertNotIn(("Phinehas", "parent_of", "EleazarE"), edges)
        self.assertNotIn(("ChrMeraioth1Chronicles66", "parent_of", "ChrAzariahSonOfJohanan"), edges)

    def test_ezra_letters_and_prophet_line(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("IddoProphetLine", "parent_of", "BerechiahProphetLine"), edges)
        self.assertIn(("BerechiahProphetLine", "parent_of", "ZechariahProphet"), edges)
        self.assertNotIn(("IddoProphetLine", "parent_of", "ZechariahProphet"), edges)
        self.assertNotEqual(data["people"]["IddoProphetLine"], "ezra/iddo-ezra-8-17")
        self.assertIn(("RehumChancellor", "wrote_to", "ArtaxLetter"), edges)
        self.assertIn(("TatnaiE", "wrote_to", "DariusE"), edges)

    def test_ezra_return_register(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        companions = {b for a, r, b, ref in data["links"]
                      if a == "ZerubbabelC" and r == "listed_with" and ref == "Ezra 2:2"}
        self.assertEqual(10, len(companions))
        self.assertIn("NehemiahReturn", companions)
        self.assertNotIn("NehemiahGov", companions)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertEqual(8, sum(a.startswith("Ezra 2:") and r == "parallel"
                                and b.startswith("Nehemiah 7:") for a, r, b in links))

    def test_last_chronicles_reigns(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("Necho", "renamed", "Jehoiakim"), edges)
        self.assertIn(("ZedekiahKing", "uncle_of", "JehoiachinYoung"), edges)
        self.assertFalse(any(r == "sibling_of" and {a, b} == {"ZedekiahKing", "JehoiachinYoung"}
                             for a, r, b in edges))
        self.assertNotEqual(data["people"]["JehielPassover"], data["people"]["JeielPassover"])

    def test_josiah_repair_and_inquiry(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("JoahazRecorderFather", "parent_of", "JoahRecorder"), edges)
        self.assertIn(("JosiahAdult", "sent", "MaaseiahCity"), edges)
        self.assertIn(("MicahDelegate", "parent_of", "AbdonDelegate"), edges)
        self.assertNotIn(("MicahDelegate", "parent_of", "Achbor"), edges)
        self.assertIn(("Huldah", "sent_word_to", "JosiahAdult"), edges)

    def test_hezekiah_chambers_and_cleansing(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        teams = [{a for a, r, b in edges if r == "served_under" and b == supervisor}
                 for supervisor in ("CononiahStores", "ShimeiStores")]
        self.assertEqual(10, len(teams[0]))
        self.assertEqual(teams[0], teams[1])
        self.assertIn(("AzariahJoel", "parent_of", "JoelCleanse"), edges)
        self.assertIn(("JehalelelClean", "parent_of", "AzariahMerari"), edges)
        self.assertNotEqual(data["people"]["AzariahJoel"], data["people"]["AzariahMerari"])
        self.assertNotIn(("AmasaiLevi", "parent_of", "MahathClean"), edges)

    def test_amaziah_and_ephraimite_leaders(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("JoashAdult", "parent_of", "Amaziah"), edges)
        self.assertIn(("JoashNorth", "captured", "Amaziah"), edges)
        self.assertNotIn(("JoashNorth", "parent_of", "Amaziah"), edges)
        for father, son in (("Johanan", "Azariah"), ("Meshillemoth", "Berechiah"),
                            ("Shallum", "Jehizkiah"), ("Hadlai", "Amasa")):
            self.assertIn((father + "Rescue", "parent_of", son + "Rescue"), edges)

    def test_jehoiada_captains_and_joash(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        captains = {b for a, r, b in edges if a == "Jehoiada" and r == "made_covenant_with"}
        self.assertEqual(5, len(captains))
        self.assertIn(("JerohamFather23", "parent_of", "AzariahJeroham"), edges)
        self.assertIn(("ObedFather23", "parent_of", "AzariahObed"), edges)
        self.assertIn(("Jehoiada", "parent_of", "ZechariahPriest"), edges)
        self.assertNotIn(("ShimrithMoab", "parent_of", "JehozabadKing"), edges)

    def test_jehoshaphat_delegation_and_jahaziel(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        team = {b for a, r, b, ref in data["links"] if a == "JehoshaphatKing"
                and r == "commissioned" and ref.startswith("2 Chronicles 17:")}
        self.assertEqual(16, len(team))
        self.assertIn("TeacherZebadiah", team)
        self.assertNotIn("ZebadiahJudge", team)
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        line = ["MattaniahAsaph", "JeielLine", "BenaiahJeiel", "ZechariahJahaziel", "JahazielC"]
        for father, son in zip(line, line[1:]):
            self.assertIn((father, "parent_of", son), edges)
        self.assertNotIn(("MattaniahReturn", "parent_of", "JeielLine"), edges)

    def test_abijah_maternal_reports_and_asa_seers(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("UrielGibeah", "parent_of", "MichaiahGibeah"), edges)
        self.assertIn(("MichaiahGibeah", "reported_parent_of", "Abijam"), edges)
        self.assertNotIn(("MichaiahGibeah", "parent_of", "Abijam"), edges)
        self.assertIn(("OdedFather", "parent_of", "AzariahOded"), edges)
        self.assertIn(("HananiSeer", "rebuked", "Asa"), edges)
        self.assertIn(("Asa", "imprisoned", "HananiSeer"), edges)

    def test_rehoboam_children(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        parents = {(a, b) for a, rel, b, ref in data["links"] if rel == "parent_of"}
        for child in ("JeushRoyal", "ShamariahRoyal", "ZahamRoyal"):
            self.assertIn(("Rehoboam", child), parents)
            for mother in ("MahalathC", "AbihailC", "MaachahQueen"):
                self.assertNotIn((mother, child), parents)
        for child in ("Abijam", "AttaiRoyal", "ZizaRoyal", "ShelomithRoyal"):
            self.assertIn(("MaachahQueen", child), parents)
            self.assertIn(("Rehoboam", child), parents)

    def test_dedication_prayer_and_response(self):
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for petition in ("6:22-31", "6:40-42"):
            self.assertIn(["2 Chronicles 7:11-16", "recalls", "2 Chronicles " + petition], links)
        for section in ("132:6-10", "132:11-18"):
            self.assertIn(["2 Chronicles 6:40-42", "recalls", "Psalms " + section], links)

    def test_gibeon_and_tyrian_workmen(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("ExodusUriFatherOfBezaleelRoster", "parent_of", "BezaleelEx"), edges)
        self.assertIn(("Hiram", "sent", "HiramSmith"), edges)
        self.assertNotIn(("Hiram", "parent_of", "HiramSmith"), edges)
        self.assertNotIn(("HiramSmith", "parent_of", "Solomon"), edges)

    def test_chronicles_last_court(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        self.assertIn(("ZabdielCourse", "parent_of", "JashobeamCourse"), edges)
        self.assertNotIn(("ZabdielCourse", "parent_of", "Adino"), edges)
        self.assertIn(("BenaiahCounselFather", "parent_of", "JehoiadaCounsel"), edges)
        self.assertIn(("JehoiadaBenaiah", "parent_of", "Benaiah"), edges)
        self.assertIn(("David", "gave_pattern_to", "Solomon"), edges)

    def test_music_and_treasury_households(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        for father, count in (("AsaphSinger", 4), ("JeduthunC", 5), ("HemanSinger", 14)):
            sons = {b for a, r, b, ref in data["links"] if a == father
                    and r == "parent_of" and ref.startswith("1 Chronicles 25:")}
            self.assertEqual(count, len(sons))
            self.assertNotIn("ChrShimei1Chronicles2517", sons)
        for child in ("JoelLaadan", "ChrZetham"):
            self.assertIn(("JehieliTreasury", "parent_of", child), edges)
        self.assertIn(("HosahC", "appointed", "ChrSimri"), edges)

    def test_levite_register_and_priestly_lots(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, r, b) for a, r, b, _ in data["links"]}
        for child in ("ChrZetham", "JoelLaadan"):
            self.assertIn((child, "descended_from", "LaadanLev"), edges)
            self.assertNotIn(("LaadanLev", "parent_of", child), edges)
        self.assertIn(("Abiathar", "parent_of", "AhimelechSonOfAbiathar"), edges)
        self.assertNotIn(("Abiathar", "parent_of", "AbimelechPriestC"), edges)
        self.assertEqual(23, sum(a == "ChrJehoiarib1Chronicles247" and r == "listed_with"
                                 for a, r, b in edges))

    def test_census_and_temple_charge(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["Joab", "objected_to", "David", "1 Chronicles 21:2-4"], data["links"])
        self.assertIn(["David", "commissioned", "Solomon", "1 Chronicles 22:6-10"], data["links"])

    def test_chronicles_philistine_encounters(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertIn(["LahmiC", "sibling_of", "Goliath", "1 Chronicles 20:5"], data["links"])
        self.assertIn(["Sibbechai", "killed", "SippaiC", "1 Chronicles 20:4"], data["links"])
        self.assertNotEqual(data["people"]["SippaiC"], "2-samuel/saph")

    def test_thanksgiving_and_gibeon_service(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("David", "entrusted_psalm_to", "AsaphSinger"), edges)
        self.assertIn(("JeduthunC", "served_beside", "HemanSinger"), edges)

    def test_ark_procession_chiefs(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        called = {b for a, rel, b, ref in data["links"]
                  if a == "David" and rel == "summoned" and ref.startswith("1 Chronicles 15:")}
        self.assertEqual(called, {"UrielChief", "AsaiahChief", "ChrJoel1Chronicles157",
                                  "ChrShemaiah1Chronicles158", "ChrEliel1Chronicles159",
                                  "ChrAmminadab1Chronicles1510", "Zadok", "Abiathar"})
        self.assertNotEqual(data["people"]["Obededom"], data["people"]["ObedGate"])

    def test_davids_roster_keeps_patronymics_and_repeated_names(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for father, son in (("ChrEzbai", "Naarai"), ("ChrHaggeri", "Mibhar")):
            self.assertIn((father, "parent_of", son), edges)
            self.assertIn((son, "served", "David"), edges)
        for first, second in (("ChrJeremiah1Chronicles1210", "ChrJeremiah1Chronicles1213"),
                              ("ChrJozabad1Chronicles1220Mention1", "ChrJozabad1Chronicles1220Mention2")):
            self.assertNotEqual(data["people"][first], data["people"][second])
            for name in (first, second):
                self.assertIn((name, "assisted", "David"), edges)

    def test_chronicles_preserves_intervening_names(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for ancestor, middle, descendant in (
            ("ChrMalchijah1Chronicles912", "PashurChron", "ChrJeroham1Chronicles912"),
            ("ChrZichri1Chronicles915", "MicahChron", "MattaniahReturn"),
        ):
            self.assertNotIn((ancestor, "parent_of", descendant), edges)
            self.assertIn((descendant, "descended_from", ancestor), edges)
            self.assertIn((ancestor, "named_father_of", middle), edges)
            self.assertIn((middle, "named_father_of", descendant), edges)

    def test_benjaminite_namesakes_and_ephraim_line(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for first, second in (("ChrJerimoth1Chronicles77", "ChrJerimoth1Chronicles78"),
                              ("ChrTahath1Chronicles720Mention1", "ChrTahath1Chronicles720Mention2"),
                              ("ChrZebadiah1Chronicles815", "ChrZebadiah1Chronicles817")):
            self.assertNotEqual(data["people"][first], data["people"][second])
        self.assertIn(("BelahGeRoll", "parent_of", "ChrJerimoth1Chronicles77"), edges)
        self.assertIn(("BecherGeRoll", "parent_of", "ChrJerimoth1Chronicles78"), edges)
        self.assertIn(("ChrTahath1Chronicles720Mention1", "parent_of", "ChrEladah"), edges)
        self.assertIn(("ChrEladah", "parent_of", "ChrTahath1Chronicles720Mention2"), edges)

    def test_distinct_priestly_lines_and_singers(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("Zadok", "parent_of", "Ahimaaz"), edges)
        self.assertIn(("ChrZadok1Chronicles612", "parent_of", "ChrShallum1Chronicles612"), edges)
        self.assertNotIn(("Zadok", "parent_of", "ChrShallum1Chronicles612"), edges)
        for singer in ("AsaphSinger", "EthanSinger"):
            self.assertIn((singer, "served_beside", "HemanSinger"), edges)
            self.assertNotIn((singer, "sibling_of", "HemanSinger"), edges)

    def test_gadite_michaels_and_seir_captains(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertNotEqual(data["people"]["MichaelJeshishai"], data["people"]["ChrMichael1Chronicles513"])
        line = ["ChrJeshishai", "MichaelJeshishai", "ChrGilead1Chronicles514",
                "ChrJaroah", "ChrHuri", "ChrAbihail1Chronicles514", "ChrMichael1Chronicles513"]
        for parent, child in zip(line, line[1:]):
            self.assertIn((parent, "parent_of", child), edges)
        self.assertEqual({b for a, rel, b in edges if a == "IshiSeir" and rel == "parent_of"},
                         {"ChrPelatiah1Chronicles442", "ChrNeariah1Chronicles442",
                          "ChrRephaiah1Chronicles442", "ChrUzziel1Chronicles442"})

    def test_zerubbabel_preserves_both_patronymics(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        links = {(a, rel, ref) for a, rel, b, ref in data["links"] if b == "ZerubbabelC"}
        self.assertIn(("PedaiahC", "named_father_of", "1 Chronicles 3:19"), links)
        self.assertIn(("ShealtielC", "named_father_of", "Ezra 3:2"), links)
        self.assertFalse(any(rel == "parent_of" for _, rel, _ in links))

    def test_jerahmeel_and_caleb_branches(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertNotEqual(data["people"]["GazezFirst"], data["people"]["GazezSecond"])
        self.assertIn(("ChrHaran1Chronicles246", "parent_of", "GazezSecond"), edges)
        self.assertIn(("ChrEphah1Chronicles246", "parent_of", "GazezFirst"), edges)
        for person in ("ChrSeled", "ChrJether1Chronicles232"):
            self.assertFalse(any(a == person and rel == "parent_of" for a, rel, b in edges))

    def test_edomite_succession_is_not_parentage(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        succession = [(a, b) for a, rel, b, ref in data["links"]
                      if ref.startswith("1 Chronicles 1:") and rel == "succeeded"]
        self.assertEqual(len(succession), 7)
        self.assertEqual(len({data["people"][k] for pair in succession for k in pair}), 8)
        for successor, predecessor in succession:
            self.assertFalse(any(a == predecessor and b == successor and rel == "parent_of"
                                 for a, rel, b, _ in data["links"]))

    def test_exile_generation_and_release(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("Jehoiakim", "parent_of", "JehoiachinYoung"), edges)
        self.assertIn(("ZedekiahKing", "uncle_of", "JehoiachinYoung"), edges)
        self.assertNotIn(("ZedekiahKing", "sibling_of", "JehoiachinYoung"), edges)
        self.assertIn(("Evilmerodach", "released", "JehoiachinOld"), edges)
        self.assertEqual(data["people"]["JehoiachinYoung"], data["people"]["JehoiachinOld"])
        self.assertNotEqual(data["people"]["SeraiahPriest"], data["people"]["KingsSeraiah2Kings2523"])

    def test_josiah_sons_have_distinct_mothers(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for son in ("JehoahazSouth", "Jehoiakim"):
            self.assertIn(("JosiahAdult", "parent_of", son), edges)
        self.assertIn(("KingsHamutal", "parent_of", "JehoahazSouth"), edges)
        self.assertIn(("KingsZebudah", "parent_of", "Jehoiakim"), edges)
        self.assertNotIn(("KingsHamutal", "parent_of", "Jehoiakim"), edges)

    def test_josiah_delegation_and_achbor_patronymic(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("MichaiahAchbor", "parent_of", "Achbor"), edges)
        self.assertNotIn(("MichaiahAchbor", "parent_of", "AbdonDelegate"), edges)
        self.assertIn(("Shaphan", "read_to", "JosiahAdult"), edges)
        self.assertIn(("AmonKing", "parent_of", "JosiahChild"), edges)
        self.assertEqual({a for a, rel, b, ref in data["links"]
                          if rel == "consulted" and b == "Huldah" and ref.startswith("2 Kings 22:")},
                         {"HilkiahPriest", "Ahikam", "Achbor", "Shaphan", "Asahiah"})

    def test_assyrian_succession_and_isaiah_delegation(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for son in ("AdramIsa", "ShareIsa", "Esarhaddon"):
            self.assertIn(("Sennacherib", "parent_of", son), edges)
        self.assertIn(("Esarhaddon", "succeeded", "Sennacherib"), edges)
        self.assertNotIn(("Esarhaddon", "killed", "Sennacherib"), edges)
        for officer in ("EliakimHouse", "Shebna"):
            self.assertIn((officer, "consulted", "Isaiah"), edges)
        self.assertNotIn(("Joah", "consulted", "Isaiah"), edges)

    def test_hezekiah_family_and_assyrian_envoys(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertNotEqual(data["people"]["ZachariahAbi"], data["people"]["ZachariahKing"])
        self.assertIn(("ZachariahAbi", "parent_of", "KingsAbi"), edges)
        self.assertIn(("KingsAbi", "parent_of", "Hezekiah"), edges)
        for envoy in ("KingsTartan", "KingsRabsaris", "Rabshakeh"):
            self.assertIn(("Sennacherib", "sent", envoy), edges)
        for official in ("EliakimHouse", "Shebna", "Joah"):
            self.assertIn((official, "petitioned", "Rabshakeh"), edges)
            self.assertIn((official, "reported_to", "Hezekiah"), edges)

    def test_ahaz_petition_and_family(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("Ahaz", "petitioned", "Tiglath"), edges)
        self.assertNotIn(("Tiglath", "parent_of", "Ahaz"), edges)
        self.assertIn(("JothamKing", "parent_of", "Ahaz"), edges)
        self.assertIn(("Ahaz", "parent_of", "Hezekiah"), edges)
        self.assertIn(("Pekah", "succeeded", "Pekahiah"), edges)
        self.assertNotIn(("Pekahiah", "parent_of", "Pekah"), edges)

    def test_joash_opponent_and_father(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertNotEqual(data["people"]["JoashNorth"], data["people"]["JoashAdult"])
        self.assertIn(("JoashNorth", "captured", "Amaziah"), edges)
        self.assertNotIn(("JoashNorth", "parent_of", "Amaziah"), edges)
        self.assertIn(("JehoaddanJudah", "parent_of", "Amaziah"), edges)
        self.assertIn(("JoashNorth", "parent_of", "JeroboamSecond"), edges)

    def test_jehu_and_joash_households(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("Athaliah", "descended_from", "Omri"), edges)
        self.assertNotIn(("Omri", "parent_of", "Athaliah"), edges)
        self.assertIn(("Jezebel", "parent_of", "JoramNorth"), edges)
        self.assertIn(("JoramJudah", "parent_of", "Jehosheba"), edges)
        self.assertIn(("Jehosheba", "spouse_of", "Jehoiada"), edges)
        self.assertIn(("Jehosheba", "rescued", "JoashInfant"), edges)
        self.assertIn(("ZibiahJoash", "parent_of", "JoashChild"), edges)
        self.assertIn(("JoashAdult", "parent_of", "Amaziah"), edges)
        self.assertEqual(len({data["people"][name] for name in
                              ("JoashInfant", "JoashChild", "JoashAdult")}), 1)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["2 Kings 15:8-12", "recalls", "2 Kings 10:29-36"], links)

    def test_elisha_households_and_siege(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for son in ("OilSon", "OilOther"):
            self.assertIn(("OilWidow", "parent_of", son), edges)
            self.assertIn((son, "assisted", "OilWidow"), edges)
            self.assertNotIn(("KingsTheHusbandOfTheWidowWithTheOil", "parent_of", son), edges)
        for parent in ("ShunemWoman", "ShunemHusband"):
            self.assertIn((parent, "parent_of", "ShunemBoy"), edges)
        self.assertIn(("Elisha", "restored_to_life", "ShunemBoy"), edges)
        self.assertIn(("Gehazi", "deceived", "Naaman"), edges)
        self.assertIn(("SiegeMother", "reported_parent_of", "KingsTheFirstMothersSonInTheSiegeAccount"), edges)
        self.assertNotIn(("SiegeMother", "parent_of", "KingsTheFirstMothersSonInTheSiegeAccount"), edges)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["Luke 4:23-30", "recalls", "2 Kings 5:8-14"], links)
        self.assertIn(["2 Kings 8:1-6", "recalls", "2 Kings 4:32-37"], links)

    def test_kings_transition_and_mantle(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("JoramNorth", "succeeded", "AhaziahKing"), edges)
        self.assertNotIn(("AhaziahKing", "parent_of", "JoramNorth"), edges)
        self.assertIn(("JehoshaphatKing", "parent_of", "JoramJudah"), edges)
        self.assertNotEqual(data["people"]["JoramNorth"], data["people"]["JoramJudah"])
        self.assertNotIn(("Elijah", "parent_of", "Elisha"), edges)
        for captain in ("CaptainFirst", "CaptainSecond", "CaptainThird"):
            self.assertIn(("AhaziahKing", "sent", captain), edges)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["2 Kings 9:21-26", "recalls", "1 Kings 21:11-16"], links)
        self.assertIn(["2 Kings 2:1-8", "continues", "1 Kings 19:19-21"], links)

    def test_elijah_and_two_jehus(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertNotEqual(data["people"]["JehuProphet"], data["people"]["JehuKing"])
        self.assertIn(("HananiSeer", "parent_of", "JehuProphet"), edges)
        self.assertIn(("Nimshi", "parent_of", "JehoshaphatNimshi"), edges)
        self.assertIn(("JehoshaphatNimshi", "parent_of", "JehuKing"), edges)
        self.assertNotIn(("Nimshi", "parent_of", "JehuKing"), edges)
        for person in ("Hazael", "JehuKing", "Elisha"):
            self.assertIn(("Elijah", "commissioned_to_anoint", person), edges)
            self.assertNotIn(("Elijah", "anointed", person), edges)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertIn(["1 Kings 16:34-34", "recalls", "Joshua 6:26-27"], links)
        self.assertIn(["Luke 4:23-30", "recalls", "1 Kings 17:8-16"], links)

    def test_maachah_and_baasha_patronymic(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("MaachahQueen", "parent_of", "Abijam"), edges)
        self.assertIn(("Abijam", "parent_of", "Asa"), edges)
        self.assertIn(("Asa", "described_as_child_of", "MaachahQueen"), edges)
        self.assertNotIn(("MaachahQueen", "parent_of", "Asa"), edges)
        self.assertIn(("CourtAhijah1Kings1527", "parent_of", "Baasha"), edges)
        self.assertNotIn(("AhijahShilonite", "parent_of", "Baasha"), edges)

    def test_divided_kingdom_and_egyptian_household(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("Tahpenes", "weaned", "Genubath"), edges)
        self.assertNotIn(("Tahpenes", "parent_of", "Genubath"), edges)
        self.assertIn(("CourtTheSisterOfTahpenesWhoMarriedHadad", "parent_of", "Genubath"), edges)
        self.assertIn(("JeroboamWife", "parent_of", "CourtAbijah1Kings141"), edges)
        self.assertIn(("Rehoboam", "parent_of", "Abijam"), edges)
        self.assertNotEqual(data["people"]["CourtAbijah1Kings141"], data["people"]["Abijam"])
        self.assertIn(("OldBethel", "deceived", "JudahMan"), edges)
        self.assertNotIn(("OldBethel", "sibling_of", "JudahMan"), edges)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for passage in ("1 Kings 13:1-10", "1 Kings 13:26-32"):
            self.assertIn(["2 Kings 23:15-20", "recalls", passage], links)

    def test_tyre_and_temple_parallels(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertNotEqual(data["people"]["HiramSmith"], data["people"]["Hiram"])
        for parent in ("HiramMother", "HiramFather"):
            self.assertIn((parent, "parent_of", "HiramSmith"), edges)
            self.assertNotIn((parent, "parent_of", "Hiram"), edges)
        self.assertIn(("Hiram", "provided_sailors_to", "Solomon"), edges)
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        for kings, chronicles in (("6:23-30", "3:8-14"), ("7:13-22", "2:11-16"),
                                  ("7:23-26", "4:1-6"), ("9:26-28", "8:17-18")):
            self.assertIn(["1 Kings " + kings, "parallel", "2 Chronicles " + chronicles], links)

    def test_solomon_claims_and_officers(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for speaker in ("ClaimOne", "ClaimTwo"):
            self.assertIn((speaker, "claimed_as_child", "LivingBaby"), edges)
            self.assertNotIn((speaker, "parent_of", "LivingBaby"), edges)
        self.assertNotIn(("Adonijah", "spouse_of", "Abishag"), edges)
        self.assertIn(("CourtAzariahSonOfZadok", "described_as_son_of", "Zadok"), edges)
        self.assertNotIn(("Zadok", "parent_of", "CourtAzariahSonOfZadok"), edges)
        districts = {a for a, rel, b, v in data["links"]
                     if (rel, b, v) == ("served", "Solomon", "1 Kings 4:7-19")}
        self.assertEqual(len(districts), 12)
        for husband, daughter in (("CourtAhimaaz1Kings415", "CourtBasmath"),
                                  ("CourtSolomonsOfficerInDorHusbandOfTaphath", "CourtTaphath")):
            self.assertIn(husband, districts)
            self.assertIn((husband, "spouse_of", daughter), edges)
            self.assertIn(("Solomon", "parent_of", daughter), edges)

    def test_samuel_muster_and_oath(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        self.assertIn(("David", "spared", "MephJonathan"), edges)
        self.assertNotIn(("David", "spared", "MephRizpah"), edges)
        for father, child in (("BarzillaiMeholathite", "Adriel"), ("MusterDodo", "EleazarWarrior"),
                              ("DodoBethlehem", "ElhananBethlehem"), ("Jaareoregim", "ElhananGob"),
                              ("Ahithophel", "MusterEliam2Samuel2334")):
            self.assertIn((father, "parent_of", child), edges)
        for a, b in (("MusterDodo", "DodoBethlehem"), ("Barzillai", "BarzillaiMeholathite"),
                     ("MusterEliam2Samuel2334", "EliamFather"), ("Benaiah", "MusterBenaiah2Samuel2330")):
            self.assertNotEqual(data["people"][a], data["people"][b])

    def test_warning_and_return(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for runner in ("RunnerJonathan", "Ahimaaz"):
            self.assertIn(("Newswoman", "informed", runner), edges)
            self.assertIn(("WellWoman", "concealed", runner), edges)
            self.assertIn((runner, "warned", "David"), edges)
        self.assertIn(("SisterAbigail", "parent_of", "Amasa"), edges)
        self.assertNotIn(("Abigail", "parent_of", "Amasa"), edges)
        self.assertIn(("Barzillai", "recommended", "Chimham"), edges)
        self.assertNotIn(("Barzillai", "parent_of", "Chimham"), edges)
        self.assertIn(("MephJonathan", "accused", "Ziba"), edges)
        self.assertNotIn(("Saul", "parent_of", "MephJonathan"), edges)

    def test_tekoah_and_the_two_tamars(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        edges = {(a, rel, b) for a, rel, b, _ in data["links"]}
        for father, child in (("David", "TamarSister"), ("Absalom", "TamarDaughter"),
                              ("Zadok", "Ahimaaz"), ("Abiathar", "RunnerJonathan")):
            self.assertIn((father, "parent_of", child), edges)
        for son in ("TekoaSlain", "TekoaSurvivor"):
            self.assertIn(("TekoaWoman", "described_in_story", son), edges)
            self.assertIn(("TekoaHusband", "father_in_example_of", son), edges)
            self.assertFalse(any(rel == "parent_of" and b == son for _, rel, b in edges))
        self.assertIn(("Ziba", "accused", "MephJonathan"), edges)

    def test_jonathans_household_and_davids_children(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = dict(review.CAST, **data["people"])
        self.assertEqual(ids["MephJonathan"], ids["MephiboshethChild"])
        self.assertNotEqual(ids["MephJonathan"], ids["MephRizpah"])
        self.assertNotEqual(ids["SolomonBaby"], ids["FirstChild"])
        self.assertEqual(ids["SolomonBaby"], ids["Solomon"])
        edges = {(ids[a], rel, ids[b]) for a, rel, b, _ in data["links"]}
        for parent, child in (("Jonathan", "MephJonathan"), ("MephJonathan", "Micha"),
                              ("Rizpah", "MephRizpah"), ("Saul", "MephRizpah"),
                              ("Bathsheba", "FirstChild"), ("Bathsheba", "Solomon")):
            self.assertIn((ids[parent], "parent_of", ids[child]), edges)
        for parent in ("Saul", "David", "Rizpah"):
            self.assertNotIn((ids[parent], "parent_of", ids["MephJonathan"]), edges)
        self.assertIn((ids["David"], "ordered_death_of", ids["Uriah"]), edges)

    def test_hebron_and_jerusalem_roles(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        people = data["people"]
        self.assertNotEqual(people["Nathan"], people["NathanProphet"])
        links = {tuple(row[:3]) for row in data["links"]}
        for subject, relation, target in (
            ("David", "parent_of", "Nathan"),
            ("NathanProphet", "delivered_message_to", "David"),
            ("Joab", "killed", "Abner"),
            ("Abishai", "shared_responsibility_for_death_of", "Abner"),
            ("Ishbosheth", "accused", "Abner"),
            ("Baanah", "killed", "Ishbosheth"),
            ("Rechab", "killed", "Ishbosheth"),
        ):
            self.assertIn((subject, relation, target), links)
        self.assertNotIn(("David", "parent_of", "NathanProphet"), links)
        self.assertNotIn(("Abishai", "killed", "Abner"), links)
        rows = (review.HERE / "2-samuel.txt").read_text(encoding="utf8").splitlines()
        cast = {line.split()[0]: line.split(" | ")[0].split()[1:] for line in rows}
        self.assertNotIn("Rizpah", cast["3:6-11"])
        self.assertNotIn("Abishai", cast["3:22-27"])
        self.assertEqual(cast["4:4"], ["MephiboshethChild", "Nurse"])
        self.assertEqual(cast["7:4-17"], ["NathanProphet", "DavidJerusalem"])

    def test_david_at_ziklag_before_hebron(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = dict(review.CAST, **data["people"])
        studies = {(row["id"], row["stage"]) for row in data["proposals"]}
        holds = review.stage_holds(data, ids, studies)
        self.assertEqual(ids["DavidFugitive"], ids["David"])
        self.assertEqual(holds["1-samuel", 31, "DavidFugitive"], "young-adult")
        self.assertEqual(holds["2-samuel", 1, "David"], "young-adult")
        self.assertEqual(holds["2-samuel", 2, "David"], "age-30")
        lines = (review.HERE / "2-samuel.txt").read_text(encoding="utf8").splitlines()
        spans = [line.split()[0] for line in lines if line.startswith("1:")
                 and "David" in line.split(" | ")[0].split()]
        self.assertEqual(spans, ["1:1-4", "1:5-10", "1:11-12", "1:13-16", "1:17-18", "1:25-27"])

    def test_reference_poses_preserve_stage_constraints(self):
        studies = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))["proposals"]
        sight = {
            ("judges/samson", "captivity"): "closed eyelids",
            ("1-kings/ahijah-the-shilonite", "older-adult"): "unfocused gaze",
            ("genesis/isaac", "older-adult"): "dim eyes",
        }
        for row in studies:
            key = row["id"], row["stage"]
            prompt = row["prompt"].lower()
            with self.subTest(study=key):
                if key == ("john/disciple-whom-jesus-loved", "identity-review"):
                    self.assertIn("face remains obscured", prompt)
                    self.assertNotIn("direct gaze", prompt)
                    continue
                self.assertIn("eye level", prompt.replace("eye-level", "eye level"))
                if row["stage"] in ("infant", "newborn"):
                    for cue in ("frontal", "head supported", "softly closed lips"):
                        self.assertIn(cue, prompt)
                    self.assertNotIn("direct gaze", prompt)
                    continue
                self.assertIn("closed mouth", prompt)
                self.assertIn("no visible teeth", prompt)
                self.assertRegex(prompt, r"gentle smile|slight smirk|subtle grin|focused intensity")
                if key in sight:
                    self.assertIn(sight[key], prompt)
                    self.assertNotIn("direct gaze", prompt)
                else:
                    self.assertIn("direct gaze", prompt)
                    self.assertIn("face the camera squarely", prompt)
                    self.assertNotRegex(prompt, r"downcast lids|turned slightly upward|rear view|parted lips")

    def test_conditional_roster_expressions(self):
        guidance = json.loads((review.HERE / "portrait-guidance.json").read_text(encoding="utf8"))
        studies = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))["proposals"]
        targets = {row["id"] for row in guidance if row["treatment"] == "Identity review"}
        targets.add("luke/man-speaking-after-deliverance")
        prompts = {row["id"]: row["prompt"].lower() for row in studies
                   if row["stage"] == "identity-review" and row["id"] in targets}
        self.assertEqual(set(prompts), targets)
        for key, prompt in prompts.items():
            with self.subTest(person=key):
                for cue in ("frontal", "direct gaze", "closed mouth", "no visible teeth"):
                    self.assertIn(cue, prompt)
                self.assertRegex(prompt, r"gentle smile|slight smirk|subtle grin|focused intensity")
                self.assertNotRegex(prompt, r"parted lips|lips (?:are )?(?:just |slightly )?parted|mouth open|open mouth")

    def test_revelation_cast_and_sealed_tribes(self):
        rows = (review.HERE / "revelation.txt").read_text(encoding="utf8").splitlines()
        scenes = {row.split()[0]: row.split(" | ") for row in rows}
        for span in ("11:3-6", "11:7-10", "11:11-14"):
            self.assertEqual(scenes[span][0].split()[1:], ["WitnessARev", "WitnessBRev"])
        self.assertEqual(scenes["2:18-23"][0].split()[1:], ["TeacherRev"])
        names = "Juda Reuben Gad Aser Nepthalim Manasses Simeon Levi Issachar Zabulon Joseph Benjamin".split()
        words = scenes["7:4-8"][1].replace(",", "").replace(".", "").split()
        self.assertEqual([word for word in words if word in names], names)


    def test_general_letters_identity_boundaries(self):
        def cast(book, span):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(span + " ")]
            return set(row.split(" | ")[0].split()[1:])
        for book, span in (("1-peter", "5:12-14"), ("2-john", "1:1-3"),
                           ("jude", "1:1-2"), ("jude", "1:8-10")):
            self.assertEqual(cast(book, span), {"-"})
        self.assertEqual(cast("1-peter", "3:18-22"), {"NoahC"})
        self.assertEqual(cast("2-peter", "2:4-5"), {"NoahC"})
        self.assertEqual(cast("3-john", "1:5-8"), {"GaiusRecipientOfThreeJo0"})
        self.assertEqual(cast("jude", "1:11-11"), {"CainHeb", "Balaam", "Korah"})


    def test_hebrews_james_shared_studies(self):
        def cast(book, span):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(span + " ")]
            return set(row.split(" | ")[0].split()[1:])
        for book, trial, rescue in (("hebrews", "11:17-19", "11:30-31"),
                                    ("james", "2:21-24", "2:25-26")):
            self.assertEqual(cast(book, trial), {"AbrahamTrialHeb"})
            self.assertEqual(cast(book, rescue), {"Rahab"})
        self.assertEqual(cast("hebrews", "7:4-10"), {"MelchizedekHeb", "AbrahamC"})
        self.assertEqual(cast("hebrews", "13:22-25"), {"TimothyOfLystraAc53"})


    def test_pastoral_letters_cast(self):
        def cast(book, span):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(span + " ")]
            return set(row.split(" | ")[0].split()[1:])
        def description(book, span):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(span + " ")]
            return row.split(" | ")[1]
        self.assertIn("alternatives", description("titus", "3:12-15"))
        self.assertIn("grandmother", description("2-timothy", "1:3-7"))
        self.assertIn("mother", description("2-timothy", "1:3-7"))
        self.assertEqual(cast("2-timothy", "1:3-7"), {
            "LoisTimothysGrandmotherTiTwo0", "EuniceTimothysMotherTiTwo1",
            "TimothyOfLystraAc53", "PaulOfTarsusAc21"})
        self.assertTrue({"ArtemasNamedWithTit1", "TychicusOfAsiaAc87"} <= cast("titus", "3:12-15"))
        self.assertNotIn("AlexanderTheCoppersmithTiTwo10", cast("1-timothy", "1:18-20"))
        self.assertEqual(cast("philemon", "1:12-16"), {
            "PaulOfTarsusAc21", "OnesimusCommendedToCol1", "PhilemonFellowLabourerPhm0"})


    def test_letter_messengers_and_uncertain_names(self):
        def cast(book, span):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(span + " ")]
            return set(row.split(" | ")[0].split()[1:])
        paul = "PaulOfTarsusAc21"
        timothy = "TimothyOfLystraAc53"
        for ref in ("2:25-30", "4:14-20"):
            self.assertEqual(cast("philippians", ref), {paul, "EpaphroditusMessengerFromPhp0"})
        self.assertEqual(cast("philippians", "2:19-24"), {paul, timothy})
        for ref in ("1:3-8", "4:12-14"):
            self.assertIn("EpaphrasOfColosseCol0", cast("colossians", ref))
            self.assertNotIn("EpaphroditusMessengerFromPhp0", cast("colossians", ref))
        self.assertEqual(cast("colossians", "4:7-9"), {"TychicusOfAsiaAc87", "OnesimusCommendedToCol1"})
        self.assertEqual(cast("colossians", "4:10-11"),
                         {"AristarchusOfThessalonicaAc81", "JesusCalledJustusCol2"})
        for book, ref in (("1-thessalonians", "1:1-1"), ("2-thessalonians", "1:1-2")):
            self.assertEqual(cast(book, ref), {paul, timothy})
        self.assertEqual(cast("2-thessalonians", "2:6-12"), {"-"})

    def test_galatia_pillars_and_ephesus_messenger(self):
        def casts(book):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            return {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                    for row in rows if row.strip()}
        gal = casts("galatians")
        self.assertIn("JamesBrotherOfGal2", gal["1:18-24"])
        self.assertEqual(gal["2:6-10"], {"PaulOfTarsusAc21", "PeterMt", "BarnabasTheLeviteAc7"})
        self.assertIn("TitusFellowLabourerSecCor0", gal["2:1-5"])
        self.assertEqual(gal["4:21-27"], {"AbrahamC", "HagarGal8", "SarahIsa"})
        self.assertEqual(gal["4:28-31"], {"-"})
        eph = casts("ephesians")
        self.assertEqual(eph["6:18-20"], {"PaulOfTarsusAc21"})
        self.assertEqual(eph["6:21-24"], {"TychicusOfAsiaAc87"})

    def test_titus_at_troas_macedonia_and_collection(self):
        rows = (review.HERE / "2-corinthians.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        titus = "TitusFellowLabourerSecCor0"
        self.assertNotIn(titus, casts["2:12-13"])
        self.assertIn(titus, casts["7:5-7"])
        self.assertEqual(casts["8:16-21"], {titus, "BrotherPraisedAmongSecCor1"})
        self.assertEqual(casts["8:22-24"], casts["8:16-21"] | {"DiligentBrotherSentSecCor2"})
        self.assertEqual(casts["12:14-18"], {titus, "PaulOfTarsusAc21"})
        self.assertEqual(casts["12:1-6"], {"-"})

    def test_corinthian_households_and_hearers(self):
        rows = (review.HERE / "1-corinthians.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertEqual(casts["1:10-17"], {"PaulOfTarsusAc21", "CrispusSynagogueRulerAc64"})
        self.assertIn("StephanasOfAchaiaCor1", casts["16:13-18"])
        self.assertEqual(casts["15:1-11"], {"PaulOfTarsusAc21", "JesusChristMt", "PeterMt"})
        self.assertEqual(casts["16:21-24"], {"PaulOfTarsusAc21"})

    def test_romans_households_and_greetings(self):
        rows = (review.HERE / "romans.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertNotIn("AristobulusOfTheRo9", casts["16:6-10"])
        self.assertNotIn("NarcissusOfTheRo11", casts["16:11-13"])
        self.assertTrue({"RufusGreetedInRo15", "MotherOfRufusRo16"} <= casts["16:11-13"])
        self.assertTrue({"NereusOfRomeRo24", "SisterOfNereusRo25"} <= casts["16:14-16"])
        self.assertEqual(casts["16:21-24"], {"TimothyOfLystraAc53", "TertiusWriterOfRo27",
                                            "GaiusHostOfRo28", "QuartusBrotherWhoRo29"})

    def test_romans_argument_and_age_studies(self):
        rows = (review.HERE / "romans.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertEqual(casts["1:1-7"], {"PaulOfTarsusAc21"})
        self.assertEqual(casts["4:9-12"], {"AbrahamC"})
        self.assertEqual(casts["4:18-22"], {"AbrahamPromiseRo", "SarahPromiseRo"})
        self.assertEqual(casts["5:12-14"], {"AdamC"})
        for span in ("7:1-6", "7:14-20", "8:12-17"):
            self.assertEqual(casts[span], {"-"})

    def test_caesarea_and_rome_cast(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertIn("AnaniasTheHighAc97", casts["24:1-9"])
        self.assertEqual(casts["25:1-5"], {"PriestFestusAc", "PorciusFestusGovernorAc109"})
        self.assertNotIn("PaulOfTarsusAc21", casts["25:13-22"])
        self.assertIn("PaulOfTarsusAc21", casts["25:23-27"])
        self.assertNotIn("AnaniasDiscipleAtAc25", casts["26:9-18"])
        for span in ("27:1-8", "27:9-12", "27:27-32", "27:39-44", "28:11-16"):
            self.assertIn("JuliusCenturionOfAc112", casts[span])
        self.assertEqual(casts["28:30-31"], {"PaulOfTarsusAc21"})

    def test_jerusalem_witnesses_and_officers(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertEqual(casts["20:1-6"] & casts["21:27-36"],
                         {"PaulOfTarsusAc21", "TrophimusOfEphesusAc88"})
        self.assertNotIn("TrophimusOfEphesusAc88", casts["21:17-26"])
        self.assertEqual(casts["21:37-40"], {"PaulOfTarsusAc21", "ClaudiusLysiasChiefAc104"})
        self.assertIn("AnaniasDiscipleAtAc25", casts["22:6-16"])
        self.assertIn("AnaniasTheHighAc97", casts["23:1-5"])
        self.assertNotIn("AnaniasDiscipleAtAc25", casts["23:1-5"])
        self.assertEqual(casts["22:22-30"] & casts["23:12-22"],
                         {"PaulOfTarsusAc21", "ClaudiusLysiasChiefAc104"})

    def test_ephesus_and_macedonia_cast(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertNotIn("ApollosOfAlexandriaAc67", casts["19:1-7"])
        self.assertIn("GaiusOfMacedoniaAc80", casts["19:28-34"])
        self.assertNotIn("GaiusOfDerbeAc86", casts["19:28-34"])
        self.assertIn("GaiusOfDerbeAc86", casts["20:1-6"])
        self.assertNotIn("GaiusOfMacedoniaAc80", casts["20:1-6"])
        for span in ("19:28-34", "20:1-6", "27:1-8"):
            self.assertIn("AristarchusOfThessalonicaAc81", casts[span])

    def test_philippi_and_athens_cast(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        casts = {row.split()[0]: set(row.split(" | ")[0].split()[1:])
                 for row in rows if row.strip()}
        self.assertIn("LydiaSellerOfAc55", casts["16:11-15"])
        self.assertNotIn("LydiaSellerOfAc55", casts["16:35-40"])
        for companion in ("SilasCompanionOfAc52", "TimothyOfLystraAc53"):
            self.assertIn(companion, casts["17:10-15"])
            for span in ("17:16-21", "17:22-31", "17:32-34"):
                self.assertNotIn(companion, casts[span])
            self.assertIn(companion, casts["18:1-8"])

    def test_caesarea_messengers_and_prison(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        def cast(span):
            row, = [line for line in rows if line.startswith(span + " ")]
            return set(row.split(" | ")[0].split()[1:])
        messengers = {"HouseholdServantSentAc31", "HouseholdServantSentAc32", "DevoutSoldierSentAc33"}
        self.assertEqual(cast("10:1-8") & cast("10:17-23"), messengers)
        self.assertIn("JamesZMt", cast("12:1-5"))
        self.assertNotIn("JamesZMt", cast("12:12-17"))

    def test_damascus_speaker_and_recollections(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        for span in ("9:1-9", "9:10-19", "22:6-16", "26:9-18"):
            row, = [line for line in rows if line.startswith(span + " ")]
            cast = row.split(" | ")[0].split()[1:]
            self.assertIn("PaulOfTarsusAc21", cast)
            self.assertEqual("SaulDamascusAc" in cast, span in ("22:6-16", "26:9-18"))
            self.assertEqual("AnaniasDiscipleAtAc25" in cast, span in ("9:10-19", "22:6-16"))

    def test_philip_of_the_seven(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        for span in ("6:1-7", "8:5-13", "8:26-35", "8:36-40", "21:7-16"):
            row, = [line for line in rows if line.startswith(span + " ")]
            cast, description = row.split(" | ")
            self.assertIn("PhilipTheEvangelistAc15", cast.split())
            self.assertNotIn("PhilipMt", cast.split())
            if span == "8:36-40":
                self.assertIn("Jesus Christ is the Son of God", description)

    def test_matthias_selection_and_gate_witness(self):
        rows = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        def cast(span):
            row, = [line for line in rows if line.startswith(span + " ")]
            return set(row.split(" | ")[0].split()[1:])
        self.assertNotIn("MatthiasChosenWithAc1", cast("1:12-14"))
        self.assertEqual(cast("1:15-26"), {"PeterMt", "JosephCalledBarsabasAc0", "MatthiasChosenWithAc1"})
        for span in ("3:1-10", "3:11-16", "4:5-12", "4:13-22"):
            self.assertTrue({"PeterMt", "JohnZMt", "TheManHealedAc2"} <= cast(span))

    def test_resurrection_witnesses(self):
        def cast(book, ref):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(ref + " ")]
            return set(row.split(" | ")[0].split()[1:])
        self.assertNotIn("ThomasMt", cast("john", "20:19-23"))
        self.assertIn("ThomasMt", cast("john", "20:24-29"))
        self.assertIn("JoannaWifeOfChuzaLu60", cast("luke", "24:1-12"))
        self.assertNotIn("CleopasOnTheEmmausLu126", cast("mark", "16:12-13"))
        self.assertIn("CleopasOnTheEmmausLu126", cast("luke", "24:13-24"))

    def test_burial_witnesses(self):
        for book, span in (("matthew", "27:57-61"), ("mark", "15:42-47"),
                           ("luke", "23:50-56"), ("john", "19:38-42")):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in rows if line.startswith(span + " ")]
            cast = row.split(" | ")[0].split()[1:]
            self.assertIn("ArimathaeaMt", cast)
            self.assertEqual("NicodemusJoh" in cast, book == "john")
            self.assertEqual("MaryJosesMt" in cast, book == "mark")
            self.assertEqual("MagdaleneMt" in cast, book in ("mark", "matthew"))

    def test_barabbas_release_and_request(self):
        for book, span in (("matthew", "27:11-26"), ("mark", "15:6-15"),
                           ("luke", "23:13-25"), ("john", "18:39-40")):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            line, = [row for row in rows if row.startswith(span + " ")]
            cast, description = line.split(" | ")
            self.assertIn("Barabbas", description)
            self.assertEqual("BarabbasMt" in cast.split(), book != "john")
            self.assertEqual("PilateWifeMt" in cast.split(), book == "matthew")

    def test_arrest_named_participants(self):
        for book, span in (("matthew", "26:47-56"), ("mark", "14:43-52"),
                           ("luke", "22:47-53"), ("john", "18:1-11")):
            rows = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            line, = [row for row in rows if row.startswith(span + " ")]
            cast = line.split(" | ")[0].split()[1:]
            self.assertIn("JudasMt", cast)
            self.assertEqual("PeterMt" in cast, book == "john")
            self.assertEqual("MalchusJoh" in cast, book == "john")
            self.assertEqual("YoungManMr" in cast, book == "mark")

    def test_john_fourteen_speakers(self):
        rows = (review.HERE / "john.txt").read_text(encoding="utf8").splitlines()
        for span, speaker in (("14:1-7", "ThomasMt"), ("14:8-14", "PhilipMt"),
                              ("14:15-24", "OtherJudasJoh")):
            line, = [row for row in rows if row.startswith(span + " ")]
            self.assertEqual(line.split(" | ")[0].split()[1:], ["JesusChristMt", speaker])

    def test_anointing_witnesses(self):
        for book, span, token, part in (
            ("matthew", "26:6-13", "AnointMt", "head"),
            ("mark", "14:1-9", "AnointMt", "head"),
            ("john", "12:1-8", "MaryOfBethanyLu71", "feet"),
            ("luke", "7:36-43", "WomanWhoAnointedJesusLu54", "feet"),
        ):
            row, = [line for line in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                    if line.startswith(span + " ")]
            cast, text = row.split(" | ")
            subjects = {"AnointMt", "MaryOfBethanyLu71", "WomanWhoAnointedJesusLu54"}
            self.assertEqual(subjects.intersection(cast.split()), {token})
            self.assertIn(part, text)

    def test_treasury_and_resurrection_question(self):
        def cast(book, ref):
            row, = [line for line in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                    if line.startswith(ref + " ")]
            return row.split(" | ")[0].split()[1:]
        for book, ref in (("mark", "12:41-44"), ("luke", "21:1-4")):
            self.assertIn("WidowMr", cast(book, ref))
        for book, ref in (("matthew", "22:23-33"), ("mark", "12:18-27"), ("luke", "20:27-40")):
            self.assertNotIn("WidowMr", cast(book, ref))

    def test_pounds_and_talents_have_separate_casts(self):
        def story(book, ref):
            row, = [line for line in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                    if line.startswith(ref + " ")]
            cast, text = row.split(" | ")
            return set(cast.split()[1:]) - {"JesusChristMt"}, text
        pounds, luke = story("luke", "19:11-27")
        talents, matthew = story("matthew", "25:14-30")
        self.assertEqual((len(pounds), len(talents)), (4, 4))
        self.assertTrue(pounds.isdisjoint(talents))
        self.assertIn("ten pounds", luke)
        self.assertIn("napkin", luke)
        self.assertIn("talents", matthew)
        self.assertNotIn("napkin", matthew)

    def test_jericho_witnesses(self):
        for book, span, phrase in (("matthew", "20:29-34", "two blind men"),
                                   ("mark", "10:46-52", "out of Jericho"),
                                   ("luke", "18:35-43", "draws near Jericho")):
            row, = [line for line in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                    if line.startswith(span + " ")]
            cast, description = row.split(" | ")
            self.assertIn(phrase, description)
            self.assertEqual("BartimaeusMr" in cast.split(), book == "mark")

    def test_debtors_and_lost_sheep(self):
        def section(book, ref):
            row, = [line for line in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                    if line.startswith(ref + " ")]
            cast, description = row.split(" | ")
            return set(cast.split()[1:]) - {"JesusChristMt"}, description.lower()
        servants, account = section("matthew", "18:21-35")
        debtors, dinner = section("luke", "7:36-43")
        self.assertTrue(servants.isdisjoint(debtors))
        self.assertIn("ten thousand talents", account)
        self.assertIn("a hundred pence", account)
        self.assertIn("five hundred pence", dinner)
        self.assertIn("fifty", dinner)
        for book, span in (("matthew", "18:10-14"), ("luke", "15:1-7")):
            self.assertIn("ShepherdSeekingTheLostLu98", section(book, span)[0])

    def test_feedings_keep_distinct_provisions_and_witnesses(self):
        def section(book, ref):
            row, = [line for line in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                    if line.startswith(ref + " ")]
            cast, description = row.split(" | ")
            return cast.split()[1:], description.lower()
        for book, ref in (("matthew", "14:13-21"), ("mark", "6:35-44"),
                          ("luke", "9:10-17"), ("john", "6:1-15")):
            cast, description = section(book, ref)
            self.assertIn("twelve baskets", description)
            self.assertIn("five thousand", description)
            self.assertEqual("LadJoh" in cast, book == "john")
            self.assertEqual("barley" in description, book == "john")
        for book, ref in (("matthew", "15:29-39"), ("mark", "8:1-9")):
            cast, description = section(book, ref)
            self.assertNotIn("LadJoh", cast)
            for phrase in ("seven loaves", "seven baskets", "four thousand"):
                self.assertIn(phrase, description)

    def test_parable_cast_tracks_explicit_actors(self):
        def cast(book, ref):
            line, = [row for row in (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                     if row.startswith(ref + " ")]
            return line.split(" | ")[0].split()[1:]
        self.assertEqual(cast("luke", "8:4-15"), ["JesusChristMt", "SowerMt"])
        self.assertEqual(cast("luke", "13:18-21"), ["JesusChristMt", "MustardPlanterMt", "BakerMt"])
        self.assertEqual(cast("mark", "4:30-34"), ["JesusChristMt"])
        self.assertEqual(cast("mark", "4:26-29"), ["JesusChristMt", "SeedScattererMr"])

    def test_david_mourning_and_jordan_crossing(self):
        lines = (review.HERE / "2-samuel.txt").read_text(encoding="utf8").splitlines()
        cast = {head[0]: head[1:] for line in lines if line.strip()
                for head in [line.split(" | ")[0].split()]}
        for span in ("13:37-39", "17:15-22"):
            self.assertIn("DavidLater", cast[span])
            self.assertIn("Absalom", cast[span])
        self.assertTrue({"Newswoman", "WellWoman", "BahurimLad", "RunnerJonathan",
                         "Ahimaaz"}.issubset(cast["17:15-22"]))
        self.assertNotIn("TamarDaughter", cast["13:15-22"])
        self.assertNotIn("TamarSister", cast["14:21-27"])

    def test_revelation_witnesses_remain_distinct_and_unnamed(self):
        lines = (review.HERE / "revelation.txt").read_text(encoding="utf8").splitlines()
        cast = {head[0]: head[1:] for line in lines if line.strip()
                for head in [line.split(" | ")[0].split()]}
        for span in ("11:3-6", "11:7-10", "11:11-14"):
            self.assertEqual(cast[span], ["WitnessARev", "WitnessBRev"])
        self.assertEqual(cast["15:1-4"], ["-"])

    def test_hebrews_blessing_reuses_genesis_sons(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        for book, chapter, span in (("genesis", 48, "48:8-14"), ("hebrews", 11, "11:21-21")):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            line, = [row for row in lines if row.startswith(span + " ")]
            cast, pending = review.export_cast(book, chapter, line.split(" | ")[0].split()[1:], ids, holds)
            self.assertTrue({"genesis/ephraim", "genesis/manasseh"} <= set(cast))
            self.assertEqual(pending["genesis/jacob"], ["older-adult"])

    def test_ezekiel_signs_do_not_change_the_entire_chapter(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        studies = {(p["id"], p["stage"]) for p in data["proposals"]}
        holds = review.stage_holds(data, ids, studies)
        person = "ezekiel/ezekiel-son-of-buzi"
        lines = (review.HERE / "ezekiel.txt").read_text(encoding="utf8").splitlines()
        for span, expected in (("4:9-17", []), ("5:1-4", ["shorn"]), ("24:1-5", []),
                               ("24:15-18", ["bereavement-sign"]), ("24:19-27", ["bereavement-sign"]),
                               ("33:21-22", []), ("40:1-4", ["later-vision"])):
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            cast, pending = review.export_cast("ezekiel", int(span.split(":")[0]), names, ids, holds)
            self.assertEqual(cast.count(person), 1, span)
            self.assertEqual(pending.get(person, []), expected, span)

    def test_jesus_appearance_holds_keep_one_identity(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        studies = {(p["id"], p["stage"]) for p in data["proposals"]}
        holds = review.stage_holds(data, ids, studies)
        person = "matthew/jesus-christ"
        for book, spans, stage in (
            ("matthew", "1:18-25", "newborn"),
            ("matthew", "2:9-12 2:13-18 2:19-23", "young-child"),
            ("luke", "2:1-7 2:8-20 2:21-24 2:25-35 2:36-40", "newborn"),
            ("luke", "2:41-50 2:51-52", "age-12"),
            ("matthew", "17:1-8", "transfiguration"),
            ("mark", "9:2-13", "transfiguration"),
            ("luke", "9:28-36", "transfiguration"),
            ("2-peter", "1:16-18", "transfiguration"),
            ("revelation", "1:12-16 1:17-20", "candlesticks"),
            ("revelation", "19:11-16", "rider"),
        ):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            for span in spans.split():
                with self.subTest(book=book, span=span):
                    row, = [line for line in lines if line.startswith(span + " ")]
                    names = row.split(" | ")[0].split()[1:]
                    cast, pending = review.export_cast(book, int(span.split(":")[0]), names, ids, holds)
                    self.assertEqual(cast.count(person), 1)
                    self.assertEqual(pending[person], [stage])

    def test_portrait_guidance_comparisons_are_reachable(self):
        guide = json.loads((review.HERE / "portrait-guidance.json").read_text(encoding="utf8"))
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        pairs = {frozenset((a, b)) for a, _, b in links}

        def anchor(ref):
            book, loc = ref.rsplit(" ", 1)
            chapter, verse = loc.split(":")
            first = int(verse.split("-")[0])
            path = review.HERE / (book.lower().replace(" ", "-") + ".txt")
            matches = []
            for line in path.read_text(encoding="utf8").splitlines():
                if " | " not in line:
                    continue
                ch, span = line.split()[0].split(":")
                bounds = span.split("-")
                if ch == chapter and int(bounds[0]) <= first <= int(bounds[-1]):
                    matches.append(f"{book} {ch}:{bounds[0]}-{bounds[-1]}")
            self.assertEqual(len(matches), 1, ref)
            return matches[0]

        for item in guide:
            primary, *others = item["reference"].split(" and ")
            others.extend(c["reference"] for c in item.get("comparisons", []))
            self.assertTrue(others, item["id"])
            source = anchor(primary)
            for ref in others:
                target = anchor(ref)
                if target != source:
                    self.assertIn(frozenset((source, target)), pairs, item["id"])

    def test_local_office_studies_keep_their_own_evidence_and_holds(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        studies = {(p["id"], p["stage"]): p for p in data["proposals"]}
        holds = review.stage_holds(data, ids, set(studies))
        for book, span, role, ref in (
            ("nehemiah", "11:20-24", "ziha-at-ophel", "Nehemiah 11:21"),
            ("isaiah", "20:1-1", "tartan-at-ashdod", "Isaiah 20:1"),
            ("2-chronicles", "31:11-15", "jehiel-overseer-of-offerings", "2 Chronicles 31:12-13"),
        ):
            person = book + "/" + role
            study = studies[person, "adult"]
            self.assertEqual(study["evidence"][0], ref)
            self.assertTrue(study["prompt"].strip())
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            _, pending = review.export_cast(book, int(span.split(":")[0]), names, ids, holds)
            self.assertEqual(pending[person], ["adult"])

    def test_scene_only_role_index_matches_cast(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        expected = []
        for row in (review.HERE / "scene-only-roles.md").read_text(encoding="utf8").splitlines():
            if row.startswith("| `"):
                _, person, refs, decision, _ = row.split("|")
                self.assertTrue(decision.strip())
                for ref in refs.strip().split(", "):
                    book, span = ref.rsplit(" ", 1)
                    expected.append((person.strip(" `"), book.lower().replace(" ", "-"), span))
        subjects = {person for person, _, _ in expected}
        self.assertTrue(subjects)
        actual = []
        for _, slug, _ in review.BOOKS:
            for line in (review.HERE / (slug + ".txt")).read_text(encoding="utf8").splitlines():
                if " | " not in line:
                    continue
                span, *tokens = line.split(" | ")[0].split()
                for person in subjects.intersection(ids.get(token) for token in tokens):
                    actual.append((person, slug, span))
        self.assertCountEqual(actual, expected)

    def test_zerah_register_and_widow_keep_separate_roles(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        for book, span, tokens in (
            ("1-chronicles", "2:6-8", "ZimriJudah EthanJudah HemanJudah CalcolC DaraJudah"),
            ("1-chronicles", "2:34-41", "JarhaC SheshanDaughter AttaiC"),
            ("2-kings", "4:1-7", "OilWidow OilSon OilOther Elisha"),
        ):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            self.assertEqual(names, tokens.split())
            self.assertEqual(len({ids[name] for name in names}), len(names))

    def test_ezekiel_inner_measure_keeps_both_reviews(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        lines = (review.HERE / "ezekiel.txt").read_text(encoding="utf8").splitlines()
        for span in ("40:1-4", "41:1-4", "47:1-6"):
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            _, pending = review.export_cast("ezekiel", int(span.split(":")[0]), names, ids, holds)
            self.assertEqual(pending, {
                "ezekiel/ezekiel-son-of-buzi": ["later-vision"],
                "ezekiel/guide-with-measuring-reed": ["vision"],
            })

    def test_casiphia_and_banquet_roles(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        for book, span, expected, held in (
            ("ezra", "8:15-17", "EzraScribe ElnathanA ElnathanB ZechariahEnvoy ElnathanC IddoCasiphia",
             "ZechariahEnvoy"),
            ("esther", "7:9-10", "HarbonahE AhasE HamanE", "HarbonahE"),
        ):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            self.assertEqual(names, expected.split())
            cast, pending = review.export_cast(book, int(span.split(":")[0]), names, ids, holds)
            self.assertEqual(len(cast), len(names))
            self.assertEqual(pending[ids[held]], ["adult"])

    def test_luke_preserves_both_cainans_and_levi_review(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})

        def scene(book, span):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            return review.export_cast(book, int(span.split(":")[0]), names, ids, holds)

        proposed = "luke/cainan-between-sala-and-arphaxad"
        cast, pending = scene("luke", "3:36-36")
        self.assertEqual(cast[:2], [proposed, "genesis/arphaxad"])
        self.assertEqual(pending[proposed], ["genealogy"])
        self.assertNotIn("genesis/cainan", cast)
        earlier, _ = scene("luke", "3:37-38")
        self.assertIn("genesis/cainan", earlier)
        self.assertNotIn(proposed, earlier)
        for book, span in (("mark", "2:13-17"), ("luke", "5:27-32")):
            _, pending = scene(book, span)
            self.assertEqual(pending["mark/levi-at-receipt-of-custom"], ["identity-review"])

    def test_saul_sons_in_register_and_battle_order(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        jonathan, abinadab, malchishua = [
            "1-samuel/" + name + "-son-of-saul" for name in ("jonathan", "abinadab", "melchishua")]
        for book, span in (("1-samuel", "31:1-7"), ("1-chronicles", "10:1-7"),
                           ("1-chronicles", "8:29-34"), ("1-chronicles", "9:35-44")):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in lines if line.startswith(span + " ")]
            chapter = int(span.split(":")[0])
            names = row.split(" | ")[0].split()[1:]
            cast, pending = review.export_cast(book, chapter, names, ids, holds)
            order = ([jonathan, malchishua, abinadab] if chapter in (8, 9)
                     else [jonathan, abinadab, malchishua])
            self.assertEqual([person for person in cast if person in order], order)
            self.assertEqual(pending[abinadab], ["adult"])

    def test_benhadad_retreat_keeps_review_and_separate_damascus_record(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        opponent = "1-kings/benhadad-opponent-of-ahab"
        damascus = "2-kings/benhadad-at-damascus"
        for book, span in (("1-kings", "20:26-30"), ("1-kings", "20:31-34"),
                           ("2-kings", "8:7-15")):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            row, = [line for line in lines if line.startswith(span + " ")]
            names = row.split(" | ")[0].split()[1:]
            cast, pending = review.export_cast(book, int(span.split(":")[0]), names, ids, holds)
            if book == "1-kings":
                self.assertEqual(pending[opponent], ["adult"])
                self.assertNotIn(damascus, cast)
            else:
                self.assertIn(damascus, cast)
                self.assertNotIn(opponent, cast)

    def test_unnamed_groups_keep_their_members(self):
        for book, spans, tokens in (
            ("joshua", "2:1-7 2:8-14 2:15-21 2:22-24 6:22-25", "SpyA SpyB"),
            ("1-kings", "21:11-16", "WitnessOne WitnessTwo"),
            ("2-kings", "7:3-8 7:9-15", "GateManA GateManB GateManC GateManD"),
        ):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            for span in spans.split():
                row, = [line for line in lines if line.startswith(span + " ")]
                names = row.split(" | ")[0].split()[1:]
                self.assertEqual([n for n in names if n in tokens.split()], tokens.split())

    def test_documented_identity_holds_survive_export(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        expected = []
        for line in (review.HERE / "identity-cast.md").read_text(encoding="utf8").splitlines():
            if line.startswith("| `"):
                _, person, refs, decision, _ = line.split("|")
                self.assertTrue(decision.strip())
                for ref in refs.strip().split(", "):
                    book, span = ref.rsplit(" ", 1)
                    expected.append((book.lower().replace(" ", "-"), span, person.strip(" `")))
        self.assertTrue(expected)
        actual = []
        for book in data["scene_reviews"]:
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            for line in lines:
                if not line.strip():
                    continue
                span, *names = line.split(" | ")[0].split()
                _, pending = review.export_cast(book, int(span.split(":")[0]), names, ids, holds)
                for person, stages in pending.items():
                    if "identity-review" in stages:
                        actual.append((book, span, person))
        self.assertCountEqual(actual, expected)

    def test_repeated_cast_preserves_each_stage_once(self):
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        ids = {**review.CAST, **data["people"]}
        holds = review.stage_holds(data, ids, {(p["id"], p["stage"]) for p in data["proposals"]})
        cases = [
            ["judges", "16:15-22", "judges/samson", ["captivity"]],
            ["2-kings", "21:1-9", "2-kings/manasseh-son-of-hezekiah", ["adult"]],
            ["2-chronicles", "24:1-3", "2-kings/joash-son-of-ahaziah", ["adult"]],
            ["2-chronicles", "33:1-9", "2-kings/manasseh-son-of-hezekiah", ["adult"]],
            ["2-chronicles", "34:1-7", "1-kings/josiah-king-of-judah", ["youth"]],
            ["psalms", "105:16-23", "genesis/joseph", ["youth", "young-adult"]],
            ["acts", "7:9-16", "genesis/joseph", ["youth"]],
            ["acts", "7:17-29", "exodus/moses", ["infant", "age-40"]],
            ["acts", "22:1-5", "acts/paul-of-tarsus", ["student", "mature-ministry"]],
            ["acts", "22:6-16", "acts/paul-of-tarsus", ["mature-ministry"]],
            ["acts", "22:17-21", "acts/paul-of-tarsus", ["mature-ministry", "young-adult"]],
            ["acts", "26:9-18", "acts/paul-of-tarsus", ["mature-ministry"]],
            ["2-corinthians", "11:30-33", "acts/paul-of-tarsus", ["mature-ministry"]],
        ]
        for book, span, person, expected in cases:
            with self.subTest(book=book, span=span):
                lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
                line, = [row for row in lines if row.startswith(span + " ")]
                names = line.split(" | ")[0].split()[1:]
                self.assertGreater(sum(ids[name] == person for name in names), 1)
                chapter = int(span.split(":")[0])
                cast, stages = review.export_cast(book, chapter, names, ids, holds)
                self.assertEqual(cast.count(person), 1)
                self.assertEqual(stages[person], expected)

    def test_acts_upper_room_and_identity_hold(self):
        lines = (review.HERE / "acts.txt").read_text(encoding="utf8").splitlines()
        line, = [row for row in lines if row.startswith("1:12-14 ")]
        self.assertEqual(line.split(" | ")[0].split()[1:], [
            "PeterMt", "JamesZMt", "JohnZMt", "AndrewMt", "PhilipMt", "ThomasMt",
            "BartholomewMt", "MatthewMt", "JamesAMt", "SimonMt", "JudasJamesLu", "MaryMt"])
        data = json.loads((review.HERE / "family-review.json").read_text(encoding="utf8"))
        self.assertEqual(data["scene_reviews"]["acts"]["JudasJamesLu"]["1"], "identity-review")

    def test_parallel_cast_keeps_account_specific_identities(self):
        def cast(book, span):
            lines = (review.HERE / (book + ".txt")).read_text(encoding="utf8").splitlines()
            matches = [line.split(" | ")[0].split()[1:] for line in lines
                       if line.startswith(span + " ")]
            self.assertEqual(len(matches), 1)
            return set(matches[0])

        servants = {"FirstServantMr", "SecondServantMr", "ThirdServantMr"}
        for book, span in (("matthew", "21:33-46"), ("mark", "12:1-12"), ("luke", "20:9-19")):
            roles = cast(book, span)
            self.assertTrue({"VineyardOwnerMt", "HeirMt"} <= roles)
            if book == "mark":
                self.assertTrue(servants <= roles)
            else:
                self.assertTrue(servants.isdisjoint(roles))
        self.assertIn("BartimaeusMr", cast("mark", "10:46-52"))
        self.assertNotIn("BartimaeusMr", cast("matthew", "20:29-34"))
        self.assertNotIn("BartimaeusMr", cast("luke", "18:35-43"))

    def test_scene_links_use_real_sections_and_distinct_pairs(self):
        books = {}
        for book in review.CODES:
            path = review.HERE / (book.lower().replace(" ", "-") + ".txt")
            books[book] = []
            for line in path.read_text(encoding="utf8").splitlines():
                if " | " not in line:
                    continue
                chapter, span = line.split()[0].split(":")
                bounds = span.split("-")
                books[book].append((int(chapter), int(bounds[0]), int(bounds[-1])))
        links = json.loads((review.HERE / "scene-links.json").read_text(encoding="utf8"))
        self.assertEqual(review.scene_links(books, links), links)
        self.assertIn(["Judges 16:15-22", "recalls", "Judges 13:1-7"], links)
        for source, targets in {
            "Psalms 83:9-10": ["Judges 7:16-22","Judges 4:1-5","Judges 4:11-16","Judges 4:17-24","Judges 5:19-23"],
            "Psalms 83:11-12": ["Judges 7:23-25","Judges 8:18-21"],
            "Isaiah 9:1-7": ["Judges 6:1-10","Judges 7:16-22"],
            "Isaiah 10:24-34": ["Judges 7:23-25","Exodus 14:15-20","Exodus 14:21-25","Exodus 14:26-31"],
            "1 Samuel 12:6-15": ["Genesis 46:28-30","Exodus 3:7-10","Exodus 4:27-31","Judges 4:1-5","Judges 6:25-32","Judges 11:29-33","1 Samuel 7:5-12","1 Samuel 11:1-5"],
        }.items():
            for target in targets:
                self.assertIn([source, "recalls", target], links)
        for source, targets in {
            "Nehemiah 9:6-8": ["Genesis 1:14-19","Genesis 1:20-23","Genesis 11:31-32","Genesis 15:2-6","Genesis 15:7-11","Genesis 15:17-21","Genesis 17:1-8"],
            "Nehemiah 9:9-15": ["Exodus 2:23-25","Exodus 3:7-10","Exodus 14:21-25","Exodus 14:26-31","Exodus 13:20-22","Exodus 19:16-20","Exodus 20:8-11","Exodus 16:13-21","Exodus 17:5-7"],
            "Nehemiah 9:16-21": ["Numbers 14:1-10","Exodus 32:1-6","Exodus 13:20-22","Exodus 16:31-36","Deuteronomy 8:1-6","Deuteronomy 29:1-9"],
            "Nehemiah 9:22-25": ["Numbers 21:21-32","Numbers 21:33-35","Deuteronomy 6:10-19","Joshua 24:1-13"],
            "Psalms 78:1-8": ["Deuteronomy 6:1-9","Deuteronomy 6:20-25"],
            "Psalms 78:9-16": ["Exodus 14:21-25","Exodus 13:20-22","Exodus 17:5-7","Numbers 20:7-13"],
            "Psalms 78:17-31": ["Exodus 16:13-21","Numbers 11:4-15","Numbers 11:31-35"],
            "Psalms 78:40-55": ["Exodus 7:19-25","Exodus 8:20-24","Exodus 8:1-7","Exodus 10:12-20","Exodus 9:22-26","Exodus 12:29-36","Exodus 14:26-31","Joshua 24:1-13"],
            "Psalms 106:6-15": ["Numbers 11:4-15","Numbers 11:31-35"],
            "Psalms 106:16-23": ["Numbers 16:1-11","Numbers 16:20-35","Exodus 32:1-6","Exodus 32:11-14"],
            "Joshua 24:1-13": ["Genesis 11:27-30","Genesis 12:4-5","Genesis 12:6-9","Genesis 21:1-8","Genesis 25:19-26","Genesis 36:1-8","Genesis 46:5-7","Exodus 7:1-7","Exodus 12:29-36","Exodus 12:37-42","Exodus 14:5-9","Exodus 14:15-20","Exodus 14:26-31","Numbers 21:21-32","Numbers 21:33-35","Numbers 22:1-14","Numbers 23:1-12","Numbers 24:10-14","Joshua 3:14-17","Joshua 6:15-21","Exodus 23:27-30","Deuteronomy 7:17-26","Deuteronomy 6:10-19"],
            "Joshua 24:29-33": ["Genesis 33:17-20","Genesis 50:24-26"],
            "Psalms 106:24-33": ["Numbers 14:1-10","Numbers 14:26-38","Numbers 25:1-5","Numbers 25:6-9","Numbers 25:10-18","Numbers 20:7-13"],
        }.items():
            for target in targets:
                self.assertIn([source, "recalls", target], links)
        for source, targets in {
            "Psalms 135:1-7": ["Exodus 19:3-6"],
            "Psalms 135:8-14": ["Exodus 12:29-36","Exodus 7:1-7","Numbers 21:21-32","Numbers 21:33-35","Joshua 12:1-6","Joshua 12:7-24","Joshua 21:41-45"],
            "Psalms 136:1-9": ["Genesis 1:1-2","Genesis 1:6-10","Genesis 1:14-19"],
            "Psalms 136:10-16": ["Exodus 12:37-42","Exodus 14:5-9","Exodus 14:21-25","Exodus 13:20-22","Exodus 15:22-26"],
            "Psalms 136:17-22": ["Numbers 21:21-32","Numbers 21:33-35","Numbers 32:33-42","Deuteronomy 3:1-11","Deuteronomy 3:12-17","Joshua 12:1-6"],
        }.items():
            for target in targets:
                self.assertIn([source, "recalls", target], links)
        for source, targets in {
            "Psalms 135:1-7": ["Jeremiah 10:11-16","Jeremiah 51:11-19"],
            "Psalms 135:8-14": ["Deuteronomy 32:36-43","Psalms 136:17-22"],
            "Psalms 135:15-21": ["Psalms 115:1-8"],
            "Psalms 136:10-16": ["Exodus 15:1-12","Exodus 15:19-21"],
            "Psalms 136:23-26": ["Psalms 104:27-35","Psalms 145:14-21"],
        }.items():
            for target in targets:
                self.assertIn([source, "parallel", target], links)
        for expected in (
            ["Jonah 1:7-12","continues","Jonah 1:1-6"],
            ["Jonah 1:13-17","continues","Jonah 1:7-12"],
            ["Jonah 2:1-6","continues","Jonah 1:13-17"],
            ["Jonah 2:7-10","continues","Jonah 2:1-6"],
            ["Jonah 3:1-4","continues","Jonah 2:7-10"],
            ["Jonah 3:5-10","continues","Jonah 3:1-4"],
            ["Jonah 4:1-5","continues","Jonah 3:5-10"],
            ["Jonah 4:6-11","continues","Jonah 4:1-5"],
            ["Matthew 12:38-45","parallel","Luke 11:27-36"],
            ["Matthew 12:38-45","recalls","Jonah 1:13-17"],
            ["Matthew 16:1-4","recalls","Jonah 1:13-17"],
            ["Jonah 3:1-4","recalls","Jonah 1:1-6"],
            ["Matthew 12:38-45","recalls","Jonah 3:1-4"],
            ["Matthew 12:38-45","recalls","Jonah 3:5-10"],
            ["Matthew 12:38-45","recalls","1 Kings 10:1-5"],
            ["Matthew 12:38-45","recalls","2 Chronicles 9:1-4"],
            ["Luke 11:27-36","recalls","Jonah 3:1-4"],
            ["Luke 11:27-36","recalls","Jonah 3:5-10"],
            ["Luke 11:27-36","recalls","1 Kings 10:1-5"],
            ["Luke 11:27-36","recalls","2 Chronicles 9:1-4"],
        ):
            self.assertIn(expected, links)
        daniel = ["Daniel 1:1-2","Daniel 1:3-7","Daniel 1:8-16","Daniel 1:17-21","Daniel 2:1-13","Daniel 2:14-23","Daniel 2:24-30","Daniel 2:31-35","Daniel 2:36-45","Daniel 2:46-49","Daniel 3:1-7","Daniel 3:8-18","Daniel 3:19-23","Daniel 3:24-27","Daniel 3:28-30","Daniel 4:1-9","Daniel 4:10-18","Daniel 4:19-27","Daniel 4:28-33","Daniel 4:34-37","Daniel 5:1-4","Daniel 5:5-9","Daniel 5:10-16","Daniel 5:17-24","Daniel 5:25-31","Daniel 6:1-9","Daniel 6:10-17","Daniel 6:18-23","Daniel 6:24-28"]
        for earlier, later in zip(daniel, daniel[1:]):
            self.assertIn([later, "continues", earlier], links)
        for expected in (
            ["Daniel 2:14-23","recalls","Daniel 1:3-7"],
            ["Daniel 3:8-18","recalls","Daniel 2:46-49"],
            ["Daniel 4:1-9","recalls","Daniel 1:3-7"],
            ["Daniel 4:1-9","recalls","Daniel 2:46-49"],
            ["Daniel 5:1-4","recalls","Daniel 1:1-2"],
            ["Daniel 5:10-16","recalls","Daniel 1:3-7"],
            ["Daniel 5:10-16","recalls","Daniel 2:36-45"],
            ["Daniel 5:10-16","recalls","Daniel 2:46-49"],
            ["Daniel 5:17-24","recalls","Daniel 4:28-33"],
            ["Daniel 5:17-24","recalls","Daniel 4:34-37"],
            ["Daniel 5:17-24","recalls","Daniel 5:1-4"],
        ):
            self.assertIn(expected, links)
        visions = ["Daniel 7:1-8","Daniel 7:9-14","Daniel 7:15-22","Daniel 7:23-28","Daniel 8:1-8","Daniel 8:9-14","Daniel 8:15-19","Daniel 8:20-27","Daniel 9:1-3","Daniel 9:4-14","Daniel 9:15-19","Daniel 9:20-23","Daniel 9:24-27","Daniel 10:1-9","Daniel 10:10-14","Daniel 10:15-21","Daniel 11:1-4","Daniel 11:5-9","Daniel 11:10-19","Daniel 11:20-28","Daniel 11:29-35","Daniel 11:36-39","Daniel 11:40-45","Daniel 12:1-4","Daniel 12:5-10","Daniel 12:11-13"]
        for earlier, later in zip(visions, visions[1:]):
            self.assertIn([later, "continues", earlier], links)
        for expected in (
            ["Daniel 7:15-22","recalls","Daniel 7:1-8"],
            ["Daniel 8:1-8","recalls","Daniel 7:1-8"],
            ["Daniel 8:20-27","recalls","Daniel 8:1-8"],
            ["Daniel 8:20-27","recalls","Daniel 8:9-14"],
            ["Daniel 9:1-3","recalls","Jeremiah 25:8-14"],
            ["Daniel 9:1-3","recalls","Jeremiah 29:8-14"],
            ["Daniel 9:4-14","recalls","Deuteronomy 28:15-35"],
            ["Daniel 9:4-14","recalls","Leviticus 26:27-39"],
            ["Daniel 9:4-14","recalls","Leviticus 26:40-46"],
            ["Daniel 9:15-19","recalls","Exodus 12:37-42"],
            ["Daniel 9:15-19","recalls","Exodus 13:3-10"],
            ["Daniel 9:20-23","recalls","Daniel 8:15-19"],
            ["Daniel 10:1-9","recalls","Daniel 1:3-7"],
            ["Daniel 12:1-4","recalls","Daniel 10:10-14"],
            ["Daniel 12:1-4","recalls","Daniel 10:15-21"],
            ["Daniel 12:11-13","recalls","Daniel 11:29-35"],
            ["Daniel 9:1-3","parallel","2 Chronicles 36:17-21"],
        ):
            self.assertIn(expected, links)
        hosea = ["Hosea 1:1-5","Hosea 1:6-9","Hosea 1:10-11","Hosea 2:1-5","Hosea 2:6-13","Hosea 2:14-20","Hosea 2:21-23","Hosea 3:1-5","Hosea 4:1-5","Hosea 4:6-10","Hosea 4:11-15","Hosea 4:16-19","Hosea 5:1-7","Hosea 5:8-15","Hosea 6:1-3","Hosea 6:4-11","Hosea 7:1-7","Hosea 7:8-16","Hosea 8:1-6","Hosea 8:7-14","Hosea 9:1-6","Hosea 9:7-10","Hosea 9:11-17","Hosea 10:1-8","Hosea 10:9-15","Hosea 11:1-4","Hosea 11:5-7","Hosea 11:8-12","Hosea 12:1-6","Hosea 12:7-14","Hosea 13:1-4","Hosea 13:5-11","Hosea 13:12-16","Hosea 14:1-3","Hosea 14:4-9"]
        for earlier, later in zip(hosea, hosea[1:]):
            self.assertIn([later, "continues", earlier], links)
        for source, targets in {"2:1-5":["Hosea 1:6-9"],"2:14-20":["Joshua 7:22-26","Exodus 15:1-12","Exodus 15:19-21"],"2:21-23":["Hosea 1:1-5","Hosea 1:6-9"],"9:7-10":["Judges 19:22-30","Numbers 25:1-5"],"10:9-15":["Judges 20:12-28","Judges 20:29-41"],"11:1-4":["Exodus 4:18-23","Exodus 12:37-42"],"11:8-12":["Deuteronomy 29:22-29"],"12:1-6":["Genesis 25:19-26","Genesis 32:24-32","Genesis 28:16-19","Genesis 35:9-15"],"12:7-14":["Genesis 27:41-46","Genesis 28:1-5","Genesis 29:15-20","Genesis 29:21-30","Genesis 31:25-42","Exodus 12:37-42"],"13:5-11":["1 Samuel 8:1-9","1 Samuel 8:19-22"]}.items():
            for target in targets:
                self.assertIn(["Hosea " + source, "recalls", target], links)
        for expected in (
            ["Joel 1:5-12","continues","Joel 1:1-4"],
            ["Joel 1:13-20","continues","Joel 1:5-12"],
            ["Joel 2:1-11","continues","Joel 1:13-20"],
            ["Joel 2:12-17","continues","Joel 2:1-11"],
            ["Joel 2:18-27","continues","Joel 2:12-17"],
            ["Joel 2:28-32","continues","Joel 2:18-27"],
            ["Joel 3:1-8","continues","Joel 2:28-32"],
            ["Joel 3:9-16","continues","Joel 3:1-8"],
            ["Joel 3:17-21","continues","Joel 3:9-16"],
            ["Joel 2:18-27","recalls","Joel 1:1-4"],
            ["Joel 2:18-27","recalls","Joel 1:5-12"],
            ["Joel 2:18-27","recalls","Joel 1:13-20"],
            ["Revelation 14:17-20","recalls","Joel 3:9-16"],
            ["Acts 2:14-21","recalls","Joel 2:28-32"],
        ):
            self.assertIn(expected, links)
        amos = ["Amos 1:1-5","Amos 1:6-10","Amos 1:11-15","Amos 2:1-5","Amos 2:6-12","Amos 2:13-16","Amos 3:1-8","Amos 3:9-15","Amos 4:1-5","Amos 4:6-11","Amos 4:12-13","Amos 5:1-9","Amos 5:10-17","Amos 5:18-27","Amos 6:1-7","Amos 6:8-14","Amos 7:1-9","Amos 7:10-13","Amos 7:14-17","Amos 8:1-6","Amos 8:7-14","Amos 9:1-6","Amos 9:7-10","Amos 9:11-15"]
        for earlier, later in zip(amos, amos[1:]):
            self.assertIn([later, "continues", earlier], links)
        for expected in (
            ["Amos 2:6-12","recalls","Exodus 22:25-27"],
            ["Amos 2:6-12","recalls","Deuteronomy 24:6-13"],
            ["Amos 2:6-12","recalls","Numbers 6:1-12"],
            ["Amos 2:6-12","recalls","Exodus 12:37-42"],
            ["Amos 2:6-12","recalls","Numbers 14:26-38"],
            ["Amos 2:6-12","recalls","Numbers 21:21-32"],
            ["Amos 2:6-12","recalls","Numbers 21:33-35"],
            ["Amos 3:1-8","recalls","Exodus 12:37-42"],
            ["Amos 4:6-11","recalls","Genesis 19:23-29"],
            ["Amos 8:1-6","recalls","Amos 2:6-12"],
            ["Amos 8:1-6","recalls","Leviticus 19:29-37"],
            ["Amos 8:1-6","recalls","Deuteronomy 25:11-19"],
            ["Amos 9:7-10","recalls","Exodus 12:37-42"],
            ["Zechariah 14:1-5","recalls","Amos 1:1-5"],
            ["Acts 7:39-43","recalls","Amos 5:18-27"],
            ["Acts 15:13-21","recalls","Amos 9:11-15"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Obadiah 1:10-14","continues","Obadiah 1:1-9"],
            ["Obadiah 1:15-18","continues","Obadiah 1:10-14"],
            ["Obadiah 1:19-21","continues","Obadiah 1:15-18"],
            ["Obadiah 1:1-9","recalls","Genesis 36:1-8"],
            ["Obadiah 1:10-14","recalls","Genesis 25:19-26"],
            ["Obadiah 1:1-9","parallel","Jeremiah 49:7-16"],
            ["Obadiah 1:10-14","parallel","Amos 1:11-15"],
            ["Obadiah 1:10-14","parallel","Psalms 137:5-9"],
            ["Obadiah 1:10-14","parallel","Ezekiel 35:1-9"],
            ["Obadiah 1:10-14","parallel","Ezekiel 35:10-15"],
            ["Obadiah 1:10-14","parallel","Joel 3:17-21"],
            ["Obadiah 1:15-18","parallel","Lamentations 4:21-22"],
            ["Obadiah 1:15-18","parallel","Jeremiah 49:7-16"],
            ["Obadiah 1:15-18","parallel","Joel 2:28-32"],
        ):
            self.assertIn(expected, links)
        micah = ["Micah 1:1-7","Micah 1:8-16","Micah 2:1-5","Micah 2:6-11","Micah 2:12-13","Micah 3:1-4","Micah 3:5-8","Micah 3:9-12","Micah 4:1-5","Micah 4:6-10","Micah 4:11-13","Micah 5:1-5","Micah 5:6-9","Micah 5:10-15","Micah 6:1-3","Micah 6:4-4","Micah 6:5-5","Micah 6:6-8","Micah 6:9-16","Micah 7:1-6","Micah 7:7-13","Micah 7:14-20"]
        for earlier, later in zip(micah, micah[1:]):
            self.assertIn([later, "continues", earlier], links)
        for expected in (
            ["Micah 6:4-4","recalls","Exodus 12:29-36"],
            ["Micah 6:4-4","recalls","Exodus 12:37-42"],
            ["Micah 6:4-4","recalls","Exodus 15:19-21"],
            ["Micah 6:5-5","recalls","Numbers 22:1-14"],
            ["Micah 6:5-5","recalls","Numbers 23:1-12"],
            ["Micah 6:5-5","recalls","Numbers 23:13-26"],
            ["Micah 6:5-5","recalls","Numbers 24:1-9"],
            ["Micah 6:5-5","recalls","Numbers 24:10-14"],
            ["Micah 6:5-5","recalls","Joshua 3:1-6"],
            ["Micah 6:5-5","recalls","Joshua 3:14-17"],
            ["Micah 6:5-5","recalls","Joshua 4:19-24"],
            ["Micah 6:9-16","recalls","Leviticus 19:29-37"],
            ["Micah 6:9-16","recalls","Deuteronomy 25:11-19"],
            ["Micah 6:9-16","recalls","1 Kings 16:21-28"],
            ["Micah 6:9-16","recalls","1 Kings 16:29-33"],
            ["Micah 7:14-20","recalls","Exodus 14:26-31"],
            ["Micah 7:14-20","recalls","Genesis 22:15-19"],
            ["Micah 7:14-20","recalls","Genesis 28:10-15"],
            ["Micah 7:14-20","recalls","Genesis 35:9-15"],
            ["Jeremiah 26:16-19","recalls","Micah 3:9-12"],
            ["Micah 4:1-5","parallel","Isaiah 2:1-5"],
            ["Matthew 10:34-42","recalls","Micah 7:1-6"],
            ["Luke 12:49-59","parallel","Micah 7:1-6"],
            ["Matthew 2:1-8","recalls","Micah 5:1-5"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Nahum 1:9-15","continues","Nahum 1:1-8"],
            ["Nahum 2:1-7","continues","Nahum 1:9-15"],
            ["Nahum 2:8-13","continues","Nahum 2:1-7"],
            ["Nahum 3:1-7","continues","Nahum 2:8-13"],
            ["Nahum 3:8-13","continues","Nahum 3:1-7"],
            ["Nahum 3:14-19","continues","Nahum 3:8-13"],
            ["Habakkuk 1:5-11","continues","Habakkuk 1:1-4"],
            ["Habakkuk 1:12-17","continues","Habakkuk 1:5-11"],
            ["Habakkuk 2:1-4","continues","Habakkuk 1:12-17"],
            ["Habakkuk 2:5-11","continues","Habakkuk 2:1-4"],
            ["Habakkuk 2:12-17","continues","Habakkuk 2:5-11"],
            ["Habakkuk 2:18-20","continues","Habakkuk 2:12-17"],
            ["Habakkuk 3:1-6","continues","Habakkuk 2:18-20"],
            ["Habakkuk 3:7-15","continues","Habakkuk 3:1-6"],
            ["Habakkuk 3:16-19","continues","Habakkuk 3:7-15"],
            ["Nahum 1:9-15","parallel","Isaiah 52:7-12"],
            ["Nahum 2:8-13","parallel","Zephaniah 2:12-15"],
            ["Nahum 3:8-13","parallel","Jeremiah 46:13-26"],
            ["Habakkuk 2:12-17","parallel","Isaiah 11:6-9"],
            ["Habakkuk 2:18-20","parallel","Psalms 115:1-8"],
            ["Habakkuk 3:7-15","parallel","Joshua 10:8-15"],
            ["Habakkuk 3:7-15","parallel","Exodus 15:1-12"],
            ["Habakkuk 3:16-19","parallel","Psalms 18:25-36"],
            ["Habakkuk 3:16-19","parallel","2 Samuel 22:32-46"],
            ["Acts 13:38-43","recalls","Habakkuk 1:5-11"],
            ["Romans 1:16-17","recalls","Habakkuk 2:1-4"],
            ["Galatians 3:10-14","recalls","Habakkuk 2:1-4"],
            ["Hebrews 10:35-39","recalls","Habakkuk 2:1-4"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Zephaniah 1:7-13","continues","Zephaniah 1:1-6"],
            ["Zephaniah 1:14-18","continues","Zephaniah 1:7-13"],
            ["Zephaniah 2:1-3","continues","Zephaniah 1:14-18"],
            ["Zephaniah 2:4-7","continues","Zephaniah 2:1-3"],
            ["Zephaniah 2:8-11","continues","Zephaniah 2:4-7"],
            ["Zephaniah 2:12-15","continues","Zephaniah 2:8-11"],
            ["Zephaniah 3:1-7","continues","Zephaniah 2:12-15"],
            ["Zephaniah 3:8-13","continues","Zephaniah 3:1-7"],
            ["Zephaniah 3:14-20","continues","Zephaniah 3:8-13"],
            ["Haggai 1:7-11","continues","Haggai 1:1-6"],
            ["Haggai 1:12-15","continues","Haggai 1:7-11"],
            ["Haggai 2:1-9","continues","Haggai 1:12-15"],
            ["Haggai 2:10-19","continues","Haggai 2:1-9"],
            ["Haggai 2:20-23","continues","Haggai 2:10-19"],
            ["Zephaniah 2:8-11","recalls","Genesis 19:23-29"],
            ["Haggai 2:1-9","recalls","Exodus 19:3-6"],
            ["Ezra 6:13-15","recalls","Ezra 5:1-2"],
            ["Zephaniah 1:1-6","parallel","2 Kings 23:4-9"],
            ["Zephaniah 3:14-20","parallel","Micah 4:6-10"],
            ["Haggai 1:12-15","parallel","Ezra 5:1-2"],
            ["Haggai 2:1-9","parallel","Ezra 3:10-13"],
            ["Haggai 2:10-19","parallel","Zechariah 8:9-17"],
            ["Haggai 2:10-19","parallel","Zechariah 4:8-14"],
            ["Ezra 6:13-15","parallel","Zechariah 4:8-14"],
            ["Hebrews 12:25-29","recalls","Haggai 2:1-9"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Zechariah 1:7-17","continues","Zechariah 1:1-6"],
            ["Zechariah 1:18-21","continues","Zechariah 1:7-17"],
            ["Zechariah 2:1-5","continues","Zechariah 1:18-21"],
            ["Zechariah 3:1-5","continues","Zechariah 2:6-13"],
            ["Zechariah 3:6-10","continues","Zechariah 3:1-5"],
            ["Zechariah 4:1-7","continues","Zechariah 3:6-10"],
            ["Zechariah 4:8-14","continues","Zechariah 4:1-7"],
            ["Zechariah 5:1-4","continues","Zechariah 4:8-14"],
            ["Zechariah 5:5-11","continues","Zechariah 5:1-4"],
            ["Zechariah 6:1-8","continues","Zechariah 5:5-11"],
            ["Zechariah 6:9-15","continues","Zechariah 6:1-8"],
            ["Zechariah 7:1-7","continues","Zechariah 6:9-15"],
            ["Zechariah 7:8-14","continues","Zechariah 7:1-7"],
            ["Zechariah 8:1-8","continues","Zechariah 7:8-14"],
            ["Zechariah 8:9-17","continues","Zechariah 8:1-8"],
            ["Zechariah 8:18-23","continues","Zechariah 8:9-17"],
            ["Zechariah 9:1-8","continues","Zechariah 8:18-23"],
            ["Zechariah 9:9-12","continues","Zechariah 9:1-8"],
            ["Zechariah 9:13-17","continues","Zechariah 9:9-12"],
            ["Zechariah 10:1-5","continues","Zechariah 9:13-17"],
            ["Zechariah 10:6-12","continues","Zechariah 10:1-5"],
            ["Zechariah 11:1-3","continues","Zechariah 10:6-12"],
            ["Zechariah 11:4-14","continues","Zechariah 11:1-3"],
            ["Zechariah 11:15-17","continues","Zechariah 11:4-14"],
            ["Zechariah 12:1-8","continues","Zechariah 11:15-17"],
            ["Zechariah 12:9-14","continues","Zechariah 12:1-8"],
            ["Zechariah 13:1-6","continues","Zechariah 12:9-14"],
            ["Zechariah 13:7-9","continues","Zechariah 13:1-6"],
            ["Zechariah 14:1-5","continues","Zechariah 13:7-9"],
            ["Zechariah 14:6-11","continues","Zechariah 14:1-5"],
            ["Zechariah 14:12-15","continues","Zechariah 14:6-11"],
            ["Zechariah 14:16-21","continues","Zechariah 14:12-15"],
            ["Malachi 1:6-14","continues","Malachi 1:1-5"],
            ["Malachi 2:1-9","continues","Malachi 1:6-14"],
            ["Malachi 2:10-17","continues","Malachi 2:1-9"],
            ["Malachi 3:1-6","continues","Malachi 2:10-17"],
            ["Malachi 3:7-12","continues","Malachi 3:1-6"],
            ["Malachi 3:13-18","continues","Malachi 3:7-12"],
            ["Malachi 4:1-3","continues","Malachi 3:13-18"],
            ["Malachi 4:4-4","continues","Malachi 4:1-3"],
            ["Malachi 4:5-6","continues","Malachi 4:4-4"],
            ["Matthew 11:7-15","recalls","Malachi 3:1-6"],
            ["Mark 1:1-8","recalls","Malachi 3:1-6"],
            ["Luke 7:24-35","recalls","Malachi 3:1-6"],
            ["Luke 1:5-17","recalls","Malachi 4:5-6"],
            ["Matthew 11:7-15","recalls","Malachi 4:5-6"],
            ["Matthew 17:9-13","recalls","Malachi 4:5-6"],
            ["Mark 9:2-13","recalls","Malachi 4:5-6"],
            ["Zechariah 8:18-23","recalls","Zechariah 7:1-7"],
            ["Zechariah 6:9-15","recalls","Zechariah 3:6-10"],
            ["Malachi 1:1-5","recalls","Genesis 25:19-26"],
            ["Malachi 1:1-5","recalls","Genesis 36:1-8"],
            ["Malachi 4:4-4","recalls","Deuteronomy 4:9-14"],
            ["Malachi 4:4-4","recalls","Deuteronomy 5:1-5"],
            ["Zechariah 3:6-10","parallel","Micah 4:1-5"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 1:7-11","continues","Matthew 1:1-6"],
            ["Matthew 1:12-17","continues","Matthew 1:7-11"],
            ["Matthew 1:18-25","continues","Matthew 1:12-17"],
            ["Matthew 1:1-6","parallel","Genesis 21:1-8"],
            ["Matthew 1:1-6","parallel","Genesis 25:19-26"],
            ["Matthew 1:1-6","parallel","Genesis 29:31-35"],
            ["Matthew 1:1-6","parallel","Genesis 38:27-30"],
            ["Matthew 1:1-6","parallel","1 Chronicles 2:1-5"],
            ["Matthew 1:1-6","parallel","1 Chronicles 2:9-17"],
            ["Matthew 1:1-6","parallel","1 Chronicles 3:1-9"],
            ["Matthew 1:1-6","parallel","2 Samuel 12:24-25"],
            ["Matthew 1:1-6","parallel","Luke 3:32-33"],
            ["Matthew 1:1-6","parallel","Luke 3:34-35"],
            ["Matthew 1:7-11","parallel","1 Chronicles 3:10-16"],
            ["Matthew 1:7-11","parallel","2 Chronicles 22:1-6"],
            ["Matthew 1:7-11","parallel","2 Chronicles 22:10-12"],
            ["Matthew 1:7-11","parallel","2 Chronicles 24:1-3"],
            ["Matthew 1:7-11","parallel","2 Chronicles 24:23-27"],
            ["Matthew 1:7-11","parallel","2 Chronicles 25:1-4"],
            ["Matthew 1:7-11","parallel","2 Chronicles 26:1-5"],
            ["Matthew 1:7-11","parallel","2 Kings 23:31-35"],
            ["Matthew 1:7-11","parallel","2 Kings 24:1-7"],
            ["Matthew 1:7-11","parallel","2 Kings 24:8-17"],
            ["Matthew 1:7-11","parallel","2 Chronicles 36:5-8"],
            ["Matthew 1:12-17","parallel","1 Chronicles 3:17-20"],
            ["Matthew 1:12-17","parallel","Ezra 3:1-3"],
            ["Matthew 1:12-17","parallel","Haggai 1:1-6"],
            ["Matthew 1:12-17","parallel","Luke 3:23-27"],
            ["Luke 3:28-31","parallel","1 Chronicles 3:1-9"],
            ["Luke 3:32-33","parallel","Ruth 4:18-22"],
            ["Luke 3:32-33","parallel","1 Chronicles 2:9-17"],
            ["Luke 3:34-35","parallel","Genesis 21:1-8"],
            ["Luke 3:34-35","parallel","Genesis 25:19-26"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Luke 1:5-17","recalls","1 Chronicles 24:7-19"],
            ["Luke 1:26-38","recalls","Luke 1:5-17"],
            ["Luke 1:26-38","recalls","2 Samuel 7:4-17"],
            ["Luke 1:26-38","recalls","Psalms 89:1-4"],
            ["Luke 1:26-38","recalls","Psalms 132:11-18"],
            ["Luke 1:46-56","recalls","Genesis 17:1-8"],
            ["Luke 1:46-56","recalls","Genesis 22:15-19"],
            ["Luke 1:67-80","recalls","Genesis 22:15-19"],
            ["Luke 1:67-80","recalls","Psalms 89:1-4"],
            ["Luke 1:67-80","recalls","2 Samuel 7:4-17"],
            ["Luke 1:67-80","recalls","Luke 1:5-17"],
            ["Luke 1:67-80","recalls","Malachi 3:1-6"],
            ["Luke 2:21-24","recalls","Genesis 17:9-14"],
            ["Luke 2:21-24","recalls","Leviticus 12:1-5"],
            ["Luke 2:21-24","recalls","Exodus 13:11-16"],
            ["Luke 2:25-35","recalls","Isaiah 42:5-9"],
            ["Luke 2:25-35","recalls","Isaiah 49:1-6"],
            ["Matthew 2:13-18","recalls","Matthew 2:1-8"],
            ["Luke 1:46-56","parallel","1 Samuel 2:1-10"],
            ["Luke 1:26-38","parallel","Matthew 1:18-25"],
            ["Luke 2:21-24","parallel","Matthew 1:18-25"],
            ["Luke 2:36-40","parallel","Matthew 2:19-23"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 3:7-12","continues","Matthew 3:1-6"],
            ["Matthew 3:13-17","continues","Matthew 3:7-12"],
            ["Matthew 4:1-4","continues","Matthew 3:13-17"],
            ["Matthew 4:5-11","continues","Matthew 4:1-4"],
            ["Mark 1:9-13","continues","Mark 1:1-8"],
            ["Luke 3:7-14","continues","Luke 3:1-6"],
            ["Luke 3:15-20","continues","Luke 3:7-14"],
            ["Luke 3:21-22","continues","Luke 3:15-20"],
            ["Luke 3:23-27","continues","Luke 3:21-22"],
            ["John 1:29-34","continues","John 1:19-28"],
            ["John 1:35-42","continues","John 1:29-34"],
            ["Matthew 3:1-6","parallel","Mark 1:1-8"],
            ["Matthew 3:1-6","parallel","Luke 3:1-6"],
            ["Mark 1:1-8","parallel","Luke 3:1-6"],
            ["Mark 1:1-8","parallel","Luke 3:15-20"],
            ["Matthew 3:7-12","parallel","Luke 3:7-14"],
            ["Matthew 3:7-12","parallel","Luke 3:15-20"],
            ["Matthew 3:13-17","parallel","Mark 1:9-13"],
            ["Matthew 3:13-17","parallel","Luke 3:21-22"],
            ["Mark 1:9-13","parallel","Luke 3:21-22"],
            ["Mark 1:9-13","parallel","Luke 4:1-13"],
            ["Matthew 4:1-4","parallel","Luke 4:1-13"],
            ["Matthew 4:1-4","parallel","Mark 1:9-13"],
            ["Matthew 4:5-11","parallel","Luke 4:1-13"],
            ["Matthew 4:5-11","parallel","Mark 1:9-13"],
            ["John 1:19-28","parallel","Matthew 3:1-6"],
            ["John 1:19-28","parallel","Mark 1:1-8"],
            ["John 1:19-28","parallel","Luke 3:1-6"],
            ["John 1:29-34","recalls","Matthew 3:13-17"],
            ["John 1:29-34","recalls","Mark 1:9-13"],
            ["John 1:29-34","recalls","Luke 3:21-22"],
            ["Luke 4:1-13","recalls","Luke 3:21-22"],
            ["Matthew 3:1-6","recalls","Isaiah 40:1-5"],
            ["Mark 1:1-8","recalls","Isaiah 40:1-5"],
            ["Luke 3:1-6","recalls","Isaiah 40:1-5"],
            ["John 1:19-28","recalls","Isaiah 40:1-5"],
            ["Matthew 4:1-4","recalls","Deuteronomy 8:1-6"],
            ["Luke 4:1-13","recalls","Deuteronomy 8:1-6"],
            ["Matthew 4:5-11","recalls","Deuteronomy 6:10-19"],
            ["Luke 4:1-13","recalls","Deuteronomy 6:10-19"],
            ["Matthew 4:5-11","recalls","Psalms 91:9-16"],
            ["Luke 4:1-13","recalls","Psalms 91:9-16"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 4:12-17","continues","Matthew 4:5-11"],
            ["Matthew 4:18-22","continues","Matthew 4:12-17"],
            ["Matthew 4:23-25","continues","Matthew 4:18-22"],
            ["Mark 1:14-20","continues","Mark 1:9-13"],
            ["Mark 1:21-28","continues","Mark 1:14-20"],
            ["Mark 1:29-34","continues","Mark 1:21-28"],
            ["Mark 1:35-39","continues","Mark 1:29-34"],
            ["Luke 4:31-37","continues","Luke 4:23-30"],
            ["Luke 4:38-44","continues","Luke 4:31-37"],
            ["Luke 5:1-11","continues","Luke 4:38-44"],
            ["John 1:43-51","continues","John 1:35-42"],
            ["John 2:1-11","continues","John 1:43-51"],
            ["Matthew 4:12-17","parallel","Mark 1:14-20"],
            ["Matthew 4:12-17","parallel","Luke 4:14-22"],
            ["Matthew 4:18-22","parallel","Mark 1:14-20"],
            ["Matthew 4:18-22","parallel","Luke 5:1-11"],
            ["Mark 1:14-20","parallel","Luke 5:1-11"],
            ["Mark 1:21-28","parallel","Luke 4:31-37"],
            ["Matthew 8:14-17","parallel","Mark 1:29-34"],
            ["Matthew 8:14-17","parallel","Luke 4:38-44"],
            ["Mark 1:29-34","parallel","Luke 4:38-44"],
            ["Mark 1:35-39","parallel","Luke 4:38-44"],
            ["John 1:35-42","parallel","Mark 3:13-19"],
            ["John 1:35-42","parallel","Luke 6:12-16"],
            ["John 1:43-51","parallel","Genesis 28:10-15"],
            ["Matthew 4:12-17","recalls","Isaiah 9:1-7"],
            ["Matthew 8:14-17","recalls","Isaiah 53:4-6"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 8:1-4","parallel","Mark 1:40-45"],
            ["Matthew 8:1-4","parallel","Luke 5:12-16"],
            ["Mark 1:40-45","parallel","Luke 5:12-16"],
            ["Matthew 12:1-8","parallel","Mark 2:23-28"],
            ["Matthew 12:1-8","parallel","Luke 6:1-5"],
            ["Mark 2:23-28","parallel","Luke 6:1-5"],
            ["Matthew 12:9-14","parallel","Mark 3:1-6"],
            ["Matthew 12:9-14","parallel","Luke 6:6-11"],
            ["Mark 3:1-6","parallel","Luke 6:6-11"],
            ["Matthew 8:1-4","continues","Matthew 7:24-29"],
            ["Matthew 8:5-13","continues","Matthew 8:1-4"],
            ["Matthew 8:14-17","continues","Matthew 8:5-13"],
            ["Mark 1:40-45","continues","Mark 1:35-39"],
            ["Mark 2:1-12","continues","Mark 1:40-45"],
            ["Luke 5:12-16","continues","Luke 5:1-11"],
            ["Luke 5:17-26","continues","Luke 5:12-16"],
            ["Matthew 12:9-14","continues","Matthew 12:1-8"],
            ["Matthew 12:15-21","continues","Matthew 12:9-14"],
            ["Mark 2:23-28","continues","Mark 2:18-22"],
            ["Mark 3:1-6","continues","Mark 2:23-28"],
            ["Mark 3:7-12","continues","Mark 3:1-6"],
            ["Luke 6:1-5","continues","Luke 5:33-39"],
            ["Luke 6:6-11","continues","Luke 6:1-5"],
            ["Luke 6:12-16","continues","Luke 6:6-11"],
            ["Matthew 8:1-4","recalls","Leviticus 14:1-9"],
            ["Matthew 8:1-4","recalls","Leviticus 14:10-20"],
            ["Matthew 8:1-4","recalls","Leviticus 14:21-32"],
            ["Mark 1:40-45","recalls","Leviticus 14:1-9"],
            ["Mark 1:40-45","recalls","Leviticus 14:10-20"],
            ["Mark 1:40-45","recalls","Leviticus 14:21-32"],
            ["Luke 5:12-16","recalls","Leviticus 14:1-9"],
            ["Luke 5:12-16","recalls","Leviticus 14:10-20"],
            ["Luke 5:12-16","recalls","Leviticus 14:21-32"],
            ["Matthew 12:1-8","recalls","1 Samuel 21:1-9"],
            ["Matthew 12:1-8","recalls","Leviticus 24:1-9"],
            ["Matthew 12:1-8","recalls","Deuteronomy 23:15-25"],
            ["Matthew 12:1-8","recalls","Exodus 20:8-11"],
            ["Mark 2:23-28","recalls","1 Samuel 21:1-9"],
            ["Mark 2:23-28","recalls","Leviticus 24:1-9"],
            ["Mark 2:23-28","recalls","Deuteronomy 23:15-25"],
            ["Mark 2:23-28","recalls","Exodus 20:8-11"],
            ["Luke 6:1-5","recalls","1 Samuel 21:1-9"],
            ["Luke 6:1-5","recalls","Leviticus 24:1-9"],
            ["Luke 6:1-5","recalls","Deuteronomy 23:15-25"],
            ["Luke 6:1-5","recalls","Exodus 20:8-11"],
            ["Matthew 12:1-8","recalls","Numbers 28:1-15"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 5:1-12","continues","Matthew 4:23-25"],
            ["Matthew 5:13-16","continues","Matthew 5:1-12"],
            ["Matthew 5:17-20","continues","Matthew 5:13-16"],
            ["Matthew 5:21-26","continues","Matthew 5:17-20"],
            ["Matthew 5:27-32","continues","Matthew 5:21-26"],
            ["Matthew 5:33-37","continues","Matthew 5:27-32"],
            ["Matthew 5:38-48","continues","Matthew 5:33-37"],
            ["Matthew 6:1-4","continues","Matthew 5:38-48"],
            ["Matthew 6:5-15","continues","Matthew 6:1-4"],
            ["Matthew 6:16-24","continues","Matthew 6:5-15"],
            ["Matthew 6:25-34","continues","Matthew 6:16-24"],
            ["Matthew 7:1-6","continues","Matthew 6:25-34"],
            ["Matthew 7:7-12","continues","Matthew 7:1-6"],
            ["Matthew 7:13-20","continues","Matthew 7:7-12"],
            ["Matthew 7:21-23","continues","Matthew 7:13-20"],
            ["Matthew 7:24-29","continues","Matthew 7:21-23"],
            ["Luke 6:17-26","continues","Luke 6:12-16"],
            ["Luke 6:27-38","continues","Luke 6:17-26"],
            ["Luke 6:39-45","continues","Luke 6:27-38"],
            ["Luke 6:46-49","continues","Luke 6:39-45"],
            ["Matthew 5:1-12","recalls","Psalms 37:10-17"],
            ["Matthew 5:21-26","recalls","Exodus 20:12-17"],
            ["Matthew 5:21-26","recalls","Deuteronomy 5:16-21"],
            ["Matthew 5:27-32","recalls","Exodus 20:12-17"],
            ["Matthew 5:27-32","recalls","Deuteronomy 5:16-21"],
            ["Matthew 5:27-32","recalls","Deuteronomy 24:1-5"],
            ["Matthew 5:33-37","recalls","Leviticus 19:11-18"],
            ["Matthew 5:33-37","recalls","Isaiah 66:1-4"],
            ["Matthew 5:38-48","recalls","Exodus 21:22-27"],
            ["Matthew 5:38-48","recalls","Leviticus 24:13-22"],
            ["Matthew 5:38-48","recalls","Deuteronomy 19:14-21"],
            ["Matthew 5:38-48","recalls","Leviticus 19:11-18"],
            ["Matthew 5:1-12","parallel","Luke 6:17-26"],
            ["Matthew 5:13-16","parallel","Luke 11:27-36"],
            ["Matthew 5:17-20","parallel","Luke 16:9-18"],
            ["Matthew 5:21-26","parallel","Luke 12:49-59"],
            ["Matthew 5:27-32","parallel","Luke 16:9-18"],
            ["Matthew 5:38-48","parallel","Luke 6:27-38"],
            ["Matthew 6:5-15","parallel","Luke 11:1-13"],
            ["Matthew 6:16-24","parallel","Luke 11:27-36"],
            ["Matthew 6:16-24","parallel","Luke 12:22-34"],
            ["Matthew 6:16-24","parallel","Luke 16:9-18"],
            ["Matthew 6:25-34","parallel","Luke 12:22-34"],
            ["Matthew 7:1-6","parallel","Luke 6:27-38"],
            ["Matthew 7:1-6","parallel","Luke 6:39-45"],
            ["Matthew 7:7-12","parallel","Luke 6:27-38"],
            ["Matthew 7:7-12","parallel","Luke 11:1-13"],
            ["Matthew 7:13-20","parallel","Luke 6:39-45"],
            ["Matthew 7:13-20","parallel","Luke 13:22-30"],
            ["Matthew 7:21-23","parallel","Luke 6:46-49"],
            ["Matthew 7:21-23","parallel","Luke 13:22-30"],
            ["Matthew 7:24-29","parallel","Luke 6:46-49"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 8:18-22","continues","Matthew 8:14-17"],
            ["Matthew 8:23-27","continues","Matthew 8:18-22"],
            ["Matthew 8:28-34","continues","Matthew 8:23-27"],
            ["Matthew 9:1-8","continues","Matthew 8:28-34"],
            ["Matthew 9:18-26","continues","Matthew 9:14-17"],
            ["Matthew 9:27-34","continues","Matthew 9:18-26"],
            ["Mark 5:1-10","continues","Mark 4:35-41"],
            ["Mark 5:11-20","continues","Mark 5:1-10"],
            ["Mark 5:21-24","continues","Mark 5:11-20"],
            ["Mark 5:25-34","continues","Mark 5:21-24"],
            ["Mark 5:35-43","continues","Mark 5:25-34"],
            ["Luke 8:26-39","continues","Luke 8:22-25"],
            ["Luke 8:40-48","continues","Luke 8:26-39"],
            ["Luke 8:49-56","continues","Luke 8:40-48"],
            ["Matthew 8:5-13","parallel","Luke 7:1-10"],
            ["Matthew 8:18-22","parallel","Luke 9:57-62"],
            ["Matthew 8:23-27","parallel","Mark 4:35-41"],
            ["Matthew 8:23-27","parallel","Luke 8:22-25"],
            ["Mark 4:35-41","parallel","Luke 8:22-25"],
            ["Matthew 8:28-34","parallel","Mark 5:1-10"],
            ["Matthew 8:28-34","parallel","Luke 8:26-39"],
            ["Mark 5:1-10","parallel","Luke 8:26-39"],
            ["Matthew 8:28-34","parallel","Mark 5:11-20"],
            ["Mark 5:11-20","parallel","Luke 8:26-39"],
            ["Matthew 9:18-26","parallel","Mark 5:21-24"],
            ["Matthew 9:18-26","parallel","Luke 8:40-48"],
            ["Mark 5:21-24","parallel","Luke 8:40-48"],
            ["Matthew 9:18-26","parallel","Mark 5:25-34"],
            ["Mark 5:25-34","parallel","Luke 8:40-48"],
            ["Matthew 9:18-26","parallel","Mark 5:35-43"],
            ["Matthew 9:18-26","parallel","Luke 8:49-56"],
            ["Mark 5:35-43","parallel","Luke 8:49-56"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 10:1-4","continues","Matthew 9:35-38"],
            ["Matthew 10:5-15","continues","Matthew 10:1-4"],
            ["Matthew 10:16-23","continues","Matthew 10:5-15"],
            ["Matthew 10:24-33","continues","Matthew 10:16-23"],
            ["Matthew 10:34-42","continues","Matthew 10:24-33"],
            ["Matthew 11:1-6","continues","Matthew 10:34-42"],
            ["Matthew 11:7-15","continues","Matthew 11:1-6"],
            ["Matthew 11:16-19","continues","Matthew 11:7-15"],
            ["Matthew 11:20-24","continues","Matthew 11:16-19"],
            ["Matthew 11:25-30","continues","Matthew 11:20-24"],
            ["Luke 7:11-17","continues","Luke 7:1-10"],
            ["Luke 7:18-23","continues","Luke 7:11-17"],
            ["Luke 7:24-35","continues","Luke 7:18-23"],
            ["Mark 6:7-13","continues","Mark 3:13-19"],
            ["Mark 6:30-34","continues","Mark 6:7-13"],
            ["Luke 9:1-9","continues","Luke 6:12-16"],
            ["Luke 9:10-17","continues","Luke 9:1-9"],
            ["Mark 6:21-29","continues","Mark 6:14-20"],
            ["Matthew 10:1-4","parallel","Mark 3:13-19"],
            ["Matthew 10:1-4","parallel","Luke 6:12-16"],
            ["Matthew 10:5-15","parallel","Mark 6:7-13"],
            ["Matthew 10:5-15","parallel","Luke 9:1-9"],
            ["Mark 6:7-13","parallel","Luke 9:1-9"],
            ["Matthew 11:1-6","parallel","Luke 7:18-23"],
            ["Matthew 11:7-15","parallel","Luke 7:24-35"],
            ["Matthew 11:16-19","parallel","Luke 7:24-35"],
            ["Luke 7:18-23","recalls","Isaiah 35:5-10"],
            ["Luke 7:18-23","recalls","Isaiah 61:1-3"],
            ["Matthew 11:1-6","recalls","Isaiah 35:5-10"],
            ["Matthew 11:1-6","recalls","Isaiah 61:1-3"],
            ["Matthew 14:1-12","parallel","Mark 6:14-20"],
            ["Matthew 14:1-12","parallel","Mark 6:21-29"],
            ["Matthew 14:1-12","parallel","Luke 9:1-9"],
            ["Mark 6:14-20","parallel","Luke 9:1-9"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 13:1-9","continues","Matthew 12:46-50"],
            ["Matthew 13:10-23","continues","Matthew 13:1-9"],
            ["Matthew 13:24-30","continues","Matthew 13:10-23"],
            ["Matthew 13:31-35","continues","Matthew 13:24-30"],
            ["Matthew 13:36-43","continues","Matthew 13:31-35"],
            ["Matthew 13:44-52","continues","Matthew 13:36-43"],
            ["Matthew 13:53-58","continues","Matthew 13:44-52"],
            ["Mark 4:1-9","continues","Mark 3:31-35"],
            ["Mark 4:10-20","continues","Mark 4:1-9"],
            ["Mark 4:21-25","continues","Mark 4:10-20"],
            ["Mark 4:26-29","continues","Mark 4:21-25"],
            ["Mark 4:30-34","continues","Mark 4:26-29"],
            ["Mark 4:35-41","continues","Mark 4:30-34"],
            ["Luke 8:4-15","continues","Luke 8:1-3"],
            ["Luke 8:16-21","continues","Luke 8:4-15"],
            ["Luke 8:22-25","continues","Luke 8:16-21"],
            ["Matthew 13:1-9","parallel","Mark 4:1-9"],
            ["Matthew 13:1-9","parallel","Luke 8:4-15"],
            ["Matthew 13:10-23","parallel","Mark 4:10-20"],
            ["Matthew 13:10-23","parallel","Luke 8:4-15"],
            ["Mark 4:1-9","parallel","Luke 8:4-15"],
            ["Mark 4:10-20","parallel","Luke 8:4-15"],
            ["Mark 4:21-25","parallel","Luke 8:16-21"],
            ["Matthew 12:46-50","parallel","Mark 3:31-35"],
            ["Matthew 12:46-50","parallel","Luke 8:16-21"],
            ["Mark 3:31-35","parallel","Luke 8:16-21"],
            ["Matthew 13:31-35","parallel","Mark 4:30-34"],
            ["Matthew 13:31-35","parallel","Luke 13:18-21"],
            ["Mark 4:30-34","parallel","Luke 13:18-21"],
            ["Matthew 13:36-43","recalls","Matthew 13:24-30"],
            ["Matthew 13:31-35","recalls","Psalms 78:1-8"],
            ["Matthew 13:10-23","recalls","Isaiah 6:9-13"],
            ["Mark 4:10-20","recalls","Isaiah 6:9-13"],
            ["Luke 8:4-15","recalls","Isaiah 6:9-13"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 14:13-21","continues","Matthew 14:1-12"],
            ["Matthew 14:34-36","continues","Matthew 14:22-33"],
            ["Matthew 15:1-9","continues","Matthew 14:34-36"],
            ["Matthew 15:10-20","continues","Matthew 15:1-9"],
            ["Matthew 15:21-28","continues","Matthew 15:10-20"],
            ["Matthew 15:29-39","continues","Matthew 15:21-28"],
            ["Matthew 16:1-4","continues","Matthew 15:29-39"],
            ["Matthew 16:5-12","continues","Matthew 16:1-4"],
            ["Mark 6:35-44","continues","Mark 6:30-34"],
            ["Mark 6:53-56","continues","Mark 6:45-52"],
            ["Mark 7:1-13","continues","Mark 6:53-56"],
            ["Mark 7:14-23","continues","Mark 7:1-13"],
            ["Mark 7:24-30","continues","Mark 7:14-23"],
            ["Mark 7:31-37","continues","Mark 7:24-30"],
            ["Mark 8:1-9","continues","Mark 7:31-37"],
            ["Matthew 15:1-9","parallel","Mark 7:1-13"],
            ["Matthew 15:10-20","parallel","Mark 7:14-23"],
            ["Matthew 15:21-28","parallel","Mark 7:24-30"],
            ["Matthew 16:1-4","parallel","Mark 8:10-21"],
            ["Matthew 15:1-9","recalls","Exodus 20:12-17"],
            ["Matthew 15:1-9","recalls","Exodus 21:12-17"],
            ["Matthew 15:1-9","recalls","Isaiah 29:9-16"],
            ["Mark 7:1-13","recalls","Exodus 20:12-17"],
            ["Mark 7:1-13","recalls","Exodus 21:12-17"],
            ["Mark 7:1-13","recalls","Isaiah 29:9-16"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 16:13-20","continues","Matthew 16:5-12"],
            ["Matthew 16:21-28","continues","Matthew 16:13-20"],
            ["Matthew 17:1-8","continues","Matthew 16:21-28"],
            ["Matthew 17:9-13","continues","Matthew 17:1-8"],
            ["Matthew 17:14-21","continues","Matthew 17:9-13"],
            ["Matthew 17:22-27","continues","Matthew 17:14-21"],
            ["Matthew 18:1-9","continues","Matthew 17:22-27"],
            ["Mark 8:22-26","continues","Mark 8:10-21"],
            ["Mark 8:27-33","continues","Mark 8:22-26"],
            ["Mark 8:34-38","continues","Mark 8:27-33"],
            ["Mark 9:1-1","continues","Mark 8:34-38"],
            ["Mark 9:2-13","continues","Mark 9:1-1"],
            ["Mark 9:14-29","continues","Mark 9:2-13"],
            ["Mark 9:30-37","continues","Mark 9:14-29"],
            ["Mark 9:38-41","continues","Mark 9:30-37"],
            ["Mark 9:42-50","continues","Mark 9:38-41"],
            ["Luke 9:18-27","continues","Luke 9:10-17"],
            ["Luke 9:28-36","continues","Luke 9:18-27"],
            ["Luke 9:37-45","continues","Luke 9:28-36"],
            ["Luke 9:46-50","continues","Luke 9:37-45"],
            ["Luke 9:51-56","continues","Luke 9:46-50"],
            ["Luke 9:57-62","continues","Luke 9:51-56"],
            ["Mark 9:1-1","parallel","Matthew 16:21-28"],
            ["Mark 9:1-1","parallel","Luke 9:18-27"],
            ["Matthew 17:22-27","parallel","Mark 9:30-37"],
            ["Matthew 17:22-27","parallel","Luke 9:37-45"],
            ["Mark 9:30-37","parallel","Luke 9:37-45"],
            ["Matthew 18:1-9","parallel","Mark 9:42-50"],
            ["Matthew 17:9-13","recalls","Matthew 11:7-15"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 18:10-14","continues","Matthew 18:1-9"],
            ["Matthew 18:15-20","continues","Matthew 18:10-14"],
            ["Matthew 18:21-35","continues","Matthew 18:15-20"],
            ["Matthew 19:1-9","continues","Matthew 18:21-35"],
            ["Luke 7:36-43","continues","Luke 7:24-35"],
            ["Luke 7:44-50","continues","Luke 7:36-43"],
            ["Luke 8:1-3","continues","Luke 7:44-50"],
            ["Luke 15:8-10","continues","Luke 15:1-7"],
            ["Luke 15:11-19","continues","Luke 15:8-10"],
            ["Luke 15:20-24","continues","Luke 15:11-19"],
            ["Luke 15:25-32","continues","Luke 15:20-24"],
            ["Luke 16:1-8","continues","Luke 15:25-32"],
            ["Matthew 18:15-20","recalls","Deuteronomy 19:14-21"],
            ["Matthew 18:10-14","parallel","Luke 15:1-7"],
            ["Matthew 18:21-35","parallel","Luke 17:1-10"],
            ["Matthew 18:1-9","parallel","Luke 17:1-10"],
            ["Mark 9:42-50","parallel","Luke 17:1-10"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 19:10-15","continues","Matthew 19:1-9"],
            ["Matthew 19:16-22","continues","Matthew 19:10-15"],
            ["Matthew 19:23-30","continues","Matthew 19:16-22"],
            ["Matthew 20:1-16","continues","Matthew 19:23-30"],
            ["Matthew 20:17-19","continues","Matthew 20:1-16"],
            ["Matthew 20:20-28","continues","Matthew 20:17-19"],
            ["Matthew 20:29-34","continues","Matthew 20:20-28"],
            ["Matthew 21:1-11","continues","Matthew 20:29-34"],
            ["Mark 10:13-16","continues","Mark 10:1-12"],
            ["Mark 10:17-31","continues","Mark 10:13-16"],
            ["Mark 10:32-45","continues","Mark 10:17-31"],
            ["Mark 10:46-52","continues","Mark 10:32-45"],
            ["Mark 11:1-11","continues","Mark 10:46-52"],
            ["Luke 18:18-30","continues","Luke 18:15-17"],
            ["Luke 18:31-34","continues","Luke 18:18-30"],
            ["Luke 18:35-43","continues","Luke 18:31-34"],
            ["Luke 19:1-10","continues","Luke 18:35-43"],
            ["Matthew 19:1-9","parallel","Mark 10:1-12"],
            ["Matthew 19:10-15","parallel","Mark 10:13-16"],
            ["Matthew 19:10-15","parallel","Luke 18:15-17"],
            ["Mark 10:13-16","parallel","Luke 18:15-17"],
            ["Matthew 19:16-22","parallel","Mark 10:17-31"],
            ["Matthew 19:16-22","parallel","Luke 18:18-30"],
            ["Matthew 19:23-30","parallel","Mark 10:17-31"],
            ["Matthew 19:23-30","parallel","Luke 18:18-30"],
            ["Mark 10:17-31","parallel","Luke 18:18-30"],
            ["Matthew 20:17-19","parallel","Mark 10:32-45"],
            ["Matthew 20:17-19","parallel","Luke 18:31-34"],
            ["Mark 10:32-45","parallel","Luke 18:31-34"],
            ["Matthew 20:20-28","parallel","Mark 10:32-45"],
            ["Matthew 20:29-34","parallel","Mark 10:46-52"],
            ["Matthew 20:29-34","parallel","Luke 18:35-43"],
            ["Mark 10:46-52","parallel","Luke 18:35-43"],
            ["Matthew 19:1-9","recalls","Genesis 1:24-28"],
            ["Matthew 19:1-9","recalls","Genesis 2:21-25"],
            ["Matthew 19:1-9","recalls","Deuteronomy 24:1-5"],
            ["Mark 10:1-12","recalls","Genesis 1:24-28"],
            ["Mark 10:1-12","recalls","Genesis 2:21-25"],
            ["Mark 10:1-12","recalls","Deuteronomy 24:1-5"],
            ["Matthew 19:16-22","recalls","Exodus 20:12-17"],
            ["Mark 10:17-31","recalls","Exodus 20:12-17"],
            ["Luke 18:18-30","recalls","Exodus 20:12-17"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Luke 19:11-27","continues","Luke 19:1-10"],
            ["Luke 19:28-40","continues","Luke 19:11-27"],
            ["Luke 19:41-48","continues","Luke 19:28-40"],
            ["Luke 20:1-8","continues","Luke 19:41-48"],
            ["Luke 20:9-19","continues","Luke 20:1-8"],
            ["Matthew 21:12-17","continues","Matthew 21:1-11"],
            ["Matthew 21:18-22","continues","Matthew 21:12-17"],
            ["Matthew 21:23-32","continues","Matthew 21:18-22"],
            ["Matthew 21:33-46","continues","Matthew 21:23-32"],
            ["Mark 11:12-19","continues","Mark 11:1-11"],
            ["Mark 11:27-33","continues","Mark 11:20-26"],
            ["Mark 12:1-12","continues","Mark 11:27-33"],
            ["John 12:1-8","continues","John 11:55-57"],
            ["John 12:9-19","continues","John 12:1-8"],
            ["John 12:20-26","continues","John 12:9-19"],
            ["John 12:9-19","recalls","John 11:38-44"],
            ["Matthew 21:12-17","recalls","Psalms 8:1-2"],
            ["Matthew 21:12-17","recalls","Isaiah 56:3-8"],
            ["Matthew 21:12-17","recalls","Jeremiah 7:1-11"],
            ["Mark 11:12-19","recalls","Isaiah 56:3-8"],
            ["Mark 11:12-19","recalls","Jeremiah 7:1-11"],
            ["Luke 19:41-48","recalls","Isaiah 56:3-8"],
            ["Luke 19:41-48","recalls","Jeremiah 7:1-11"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 22:1-14","continues","Matthew 21:33-46"],
            ["Matthew 22:15-22","continues","Matthew 22:1-14"],
            ["Matthew 22:23-33","continues","Matthew 22:15-22"],
            ["Matthew 22:34-40","continues","Matthew 22:23-33"],
            ["Matthew 22:41-46","continues","Matthew 22:34-40"],
            ["Matthew 23:1-12","continues","Matthew 22:41-46"],
            ["Mark 12:13-17","continues","Mark 12:1-12"],
            ["Mark 12:18-27","continues","Mark 12:13-17"],
            ["Mark 12:28-34","continues","Mark 12:18-27"],
            ["Mark 12:35-40","continues","Mark 12:28-34"],
            ["Mark 12:41-44","continues","Mark 12:35-40"],
            ["Mark 13:1-4","continues","Mark 12:41-44"],
            ["Luke 20:20-26","continues","Luke 20:9-19"],
            ["Luke 20:27-40","continues","Luke 20:20-26"],
            ["Luke 20:41-47","continues","Luke 20:27-40"],
            ["Luke 21:1-4","continues","Luke 20:41-47"],
            ["Luke 21:5-11","continues","Luke 21:1-4"],
            ["Matthew 22:23-33","recalls","Deuteronomy 25:5-10"],
            ["Mark 12:18-27","recalls","Deuteronomy 25:5-10"],
            ["Luke 20:27-40","recalls","Deuteronomy 25:5-10"],
            ["Matthew 21:33-46","recalls","Isaiah 5:1-7"],
            ["Mark 12:1-12","recalls","Isaiah 5:1-7"],
            ["Matthew 23:1-12","parallel","Mark 12:35-40"],
            ["Matthew 23:1-12","parallel","Luke 20:41-47"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 24:1-8","continues","Matthew 23:29-39"],
            ["Matthew 24:9-14","continues","Matthew 24:1-8"],
            ["Matthew 24:15-28","continues","Matthew 24:9-14"],
            ["Matthew 24:29-35","continues","Matthew 24:15-28"],
            ["Matthew 24:36-44","continues","Matthew 24:29-35"],
            ["Matthew 24:45-51","continues","Matthew 24:36-44"],
            ["Matthew 25:1-13","continues","Matthew 24:45-51"],
            ["Mark 13:5-13","continues","Mark 13:1-4"],
            ["Mark 13:14-23","continues","Mark 13:5-13"],
            ["Mark 13:24-31","continues","Mark 13:14-23"],
            ["Mark 13:32-37","continues","Mark 13:24-31"],
            ["Mark 14:1-9","continues","Mark 13:32-37"],
            ["Luke 21:12-19","continues","Luke 21:5-11"],
            ["Luke 21:20-24","continues","Luke 21:12-19"],
            ["Luke 21:25-33","continues","Luke 21:20-24"],
            ["Luke 21:34-38","continues","Luke 21:25-33"],
            ["Luke 22:1-6","continues","Luke 21:34-38"],
            ["Luke 17:22-37","continues","Luke 17:20-21"],
            ["Luke 18:1-8","continues","Luke 17:22-37"],
            ["Luke 17:22-37","recalls","Genesis 7:11-16"],
            ["Luke 17:22-37","recalls","Genesis 19:12-22"],
            ["Luke 17:22-37","recalls","Genesis 19:23-29"],
            ["Luke 17:22-37","parallel","Matthew 24:36-44"],
            ["Luke 17:22-37","parallel","Matthew 24:15-28"],
            ["Luke 17:22-37","parallel","Mark 13:14-23"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 25:14-30","continues","Matthew 25:1-13"],
            ["Matthew 25:31-46","continues","Matthew 25:14-30"],
            ["Matthew 26:1-5","continues","Matthew 25:31-46"],
            ["Matthew 26:6-13","continues","Matthew 26:1-5"],
            ["Matthew 26:14-16","continues","Matthew 26:6-13"],
            ["Matthew 26:17-25","continues","Matthew 26:14-16"],
            ["Mark 14:10-16","continues","Mark 14:1-9"],
            ["Mark 14:17-26","continues","Mark 14:10-16"],
            ["Luke 22:7-13","continues","Luke 22:1-6"],
            ["Luke 22:14-23","continues","Luke 22:7-13"],
            ["Matthew 26:6-13","recalls","Deuteronomy 15:1-11"],
            ["Mark 14:1-9","recalls","Deuteronomy 15:1-11"],
            ["John 12:1-8","recalls","Deuteronomy 15:1-11"],
            ["John 12:1-8","recalls","John 11:1-6"],
            ["Matthew 26:17-25","recalls","Exodus 12:1-14"],
            ["Mark 14:10-16","recalls","Exodus 12:1-14"],
            ["Luke 22:7-13","recalls","Exodus 12:1-14"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 26:26-30","continues","Matthew 26:17-25"],
            ["Matthew 26:31-35","continues","Matthew 26:26-30"],
            ["Matthew 26:36-46","continues","Matthew 26:31-35"],
            ["Mark 14:27-31","continues","Mark 14:17-26"],
            ["Mark 14:32-42","continues","Mark 14:27-31"],
            ["Luke 22:24-30","continues","Luke 22:14-23"],
            ["Luke 22:31-38","continues","Luke 22:24-30"],
            ["Luke 22:39-46","continues","Luke 22:31-38"],
            ["John 13:1-11","continues","John 12:44-50"],
            ["John 13:12-20","continues","John 13:1-11"],
            ["John 13:21-30","continues","John 13:12-20"],
            ["John 13:31-38","continues","John 13:21-30"],
            ["John 14:1-7","continues","John 13:31-38"],
            ["Luke 22:31-38","recalls","Luke 9:1-9"],
        ):
            self.assertIn(expected, links)
        self.assertIn(["Luke 22:31-38", "recalls", "Luke 10:1-12"], links)
        for expected in (
            ["John 14:8-14","continues","John 14:1-7"],
            ["John 14:15-24","continues","John 14:8-14"],
            ["John 14:25-31","continues","John 14:15-24"],
            ["John 15:1-8","continues","John 14:25-31"],
            ["John 15:9-17","continues","John 15:1-8"],
            ["John 15:18-27","continues","John 15:9-17"],
            ["John 16:1-4","continues","John 15:18-27"],
            ["John 16:5-15","continues","John 16:1-4"],
            ["John 16:16-24","continues","John 16:5-15"],
            ["John 16:25-33","continues","John 16:16-24"],
            ["John 17:1-5","continues","John 16:25-33"],
            ["John 17:6-12","continues","John 17:1-5"],
            ["John 17:13-19","continues","John 17:6-12"],
            ["John 17:20-26","continues","John 17:13-19"],
            ["John 18:1-11","continues","John 17:20-26"],
            ["John 15:9-17","recalls","John 13:31-38"],
            ["John 15:18-27","recalls","John 13:12-20"],
            ["John 15:18-27","recalls","Psalms 35:19-28"],
            ["John 15:18-27","recalls","Psalms 69:1-4"],
            ["John 15:18-27","recalls","John 14:15-24"],
            ["John 16:5-15","recalls","John 14:25-31"],
            ["John 17:6-12","recalls","John 6:35-40"],
            ["John 17:6-12","recalls","John 10:19-30"],
            ["John 20:19-23","recalls","John 14:25-31"],
            ["John 20:19-23","recalls","John 16:16-24"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 26:47-56","continues","Matthew 26:36-46"],
            ["Matthew 26:57-68","continues","Matthew 26:47-56"],
            ["Matthew 26:69-75","continues","Matthew 26:57-68"],
            ["Matthew 27:1-2","continues","Matthew 26:69-75"],
            ["Mark 14:43-52","continues","Mark 14:32-42"],
            ["Mark 14:53-65","continues","Mark 14:43-52"],
            ["Mark 14:66-72","continues","Mark 14:53-65"],
            ["Mark 15:1-5","continues","Mark 14:66-72"],
            ["Luke 22:47-53","continues","Luke 22:39-46"],
            ["Luke 22:54-62","continues","Luke 22:47-53"],
            ["Luke 22:63-71","continues","Luke 22:54-62"],
            ["Luke 23:1-12","continues","Luke 22:63-71"],
            ["John 18:12-18","continues","John 18:1-11"],
            ["John 18:28-38","continues","John 18:19-27"],
            ["John 18:39-40","continues","John 18:28-38"],
            ["Matthew 26:57-68","recalls","Psalms 110:1-4"],
            ["Matthew 26:57-68","recalls","Daniel 7:9-14"],
            ["Matthew 26:57-68","recalls","John 2:18-25"],
            ["Mark 14:53-65","recalls","Psalms 110:1-4"],
            ["Mark 14:53-65","recalls","Daniel 7:9-14"],
            ["Mark 14:53-65","recalls","John 2:18-25"],
            ["Luke 22:63-71","recalls","Psalms 110:1-4"],
            ["John 18:12-18","recalls","John 13:31-38"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 27:3-10","continues","Matthew 27:1-2"],
            ["Matthew 27:11-26","continues","Matthew 27:3-10"],
            ["Matthew 27:27-32","continues","Matthew 27:11-26"],
            ["Matthew 27:33-44","continues","Matthew 27:27-32"],
            ["Mark 15:6-15","continues","Mark 15:1-5"],
            ["Mark 15:16-21","continues","Mark 15:6-15"],
            ["Mark 15:22-32","continues","Mark 15:16-21"],
            ["Luke 23:13-25","continues","Luke 23:1-12"],
            ["Luke 23:26-31","continues","Luke 23:13-25"],
            ["Luke 23:32-43","continues","Luke 23:26-31"],
            ["John 19:1-7","continues","John 18:39-40"],
            ["John 19:8-16","continues","John 19:1-7"],
            ["John 19:17-24","continues","John 19:8-16"],
            ["Acts 1:15-26","recalls","Matthew 27:3-10"],
            ["Acts 3:11-16","recalls","Matthew 27:11-26"],
            ["Acts 3:11-16","recalls","Mark 15:6-15"],
            ["Acts 3:11-16","recalls","John 19:8-16"],
            ["Acts 13:26-37","recalls","John 19:8-16"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 27:45-50","continues","Matthew 27:33-44"],
            ["Matthew 27:51-56","continues","Matthew 27:45-50"],
            ["Matthew 27:57-61","continues","Matthew 27:51-56"],
            ["Matthew 27:62-66","continues","Matthew 27:57-61"],
            ["Matthew 28:1-7","continues","Matthew 27:62-66"],
            ["Mark 15:33-41","continues","Mark 15:22-32"],
            ["Mark 15:42-47","continues","Mark 15:33-41"],
            ["Mark 16:1-8","continues","Mark 15:42-47"],
            ["Luke 23:44-49","continues","Luke 23:32-43"],
            ["Luke 23:50-56","continues","Luke 23:44-49"],
            ["Luke 24:1-12","continues","Luke 23:50-56"],
            ["John 19:25-27","continues","John 19:17-24"],
            ["John 19:28-30","continues","John 19:25-27"],
            ["John 19:31-37","continues","John 19:28-30"],
            ["John 19:38-42","continues","John 19:31-37"],
            ["John 20:1-10","continues","John 19:38-42"],
            ["John 19:38-42","recalls","John 3:1-8"],
            ["John 7:45-53","recalls","John 3:1-8"],
            ["Luke 23:50-56","recalls","Exodus 20:8-11"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Matthew 28:11-15","continues","Matthew 28:8-10"],
            ["Matthew 28:16-20","continues","Matthew 28:11-15"],
            ["John 20:30-31","continues","John 20:24-29"],
            ["John 21:1-8","continues","John 20:30-31"],
            ["Luke 24:1-12","recalls","Luke 9:18-27"],
            ["Luke 24:1-12","recalls","Luke 18:31-34"],
            ["Luke 24:1-12","recalls","Luke 8:1-3"],
            ["Mark 16:9-11","recalls","Luke 8:1-3"],
            ["John 21:9-14","recalls","John 20:19-23"],
            ["John 21:9-14","recalls","John 20:24-29"],
            ["Luke 24:44-49","recalls","Luke 18:31-34"],
            ["Matthew 28:16-20","recalls","Matthew 26:31-35"],
            ["John 20:11-18","recalls","John 19:25-27"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 2:1-4","continues","Acts 1:15-26"],
            ["Acts 3:1-10","continues","Acts 2:42-47"],
            ["Acts 4:32-37","continues","Acts 4:23-31"],
            ["Acts 5:12-16","continues","Acts 5:7-11"],
            ["Acts 6:1-7","continues","Acts 5:33-42"],
            ["Acts 1:1-5","recalls","Luke 1:1-4"],
            ["Acts 1:1-5","recalls","John 14:25-31"],
            ["Acts 1:15-26","recalls","Luke 3:21-22"],
            ["Acts 1:15-26","recalls","Acts 1:6-11"],
            ["Acts 1:15-26","recalls","John 18:1-11"],
            ["Acts 2:1-4","recalls","Acts 1:6-11"],
            ["Acts 2:22-36","recalls","Acts 2:1-4"],
            ["Acts 4:13-22","recalls","Acts 3:1-10"],
            ["Acts 4:32-37","recalls","Acts 2:42-47"],
            ["Acts 5:27-32","recalls","Acts 4:13-22"],
            ["Acts 5:12-16","recalls","Acts 3:11-16"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 8:26-35","continues","Acts 8:14-25"],
            ["Acts 9:1-9","continues","Acts 8:1-4"],
            ["Acts 7:9-16","recalls","Genesis 23:17-20"],
            ["Acts 7:9-16","recalls","Genesis 33:17-20"],
            ["Acts 7:9-16","recalls","Genesis 50:4-14"],
            ["Acts 7:9-16","recalls","Joshua 24:29-33"],
            ["Acts 22:17-21","recalls","Acts 8:1-4"],
            ["Acts 11:19-26","recalls","Acts 7:51-60"],
            ["Acts 8:5-13","recalls","Acts 6:1-7"],
            ["Acts 8:14-25","recalls","Acts 1:6-11"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 9:32-35","continues","Acts 9:26-31"],
            ["Acts 26:9-18","parallel","Acts 22:6-16"],
            ["Acts 10:17-23","recalls","Acts 9:36-43"],
            ["Acts 10:24-33","recalls","Acts 9:36-43"],
            ["Galatians 1:11-17","recalls","Acts 9:1-9"],
            ["Galatians 1:11-17","recalls","Acts 9:20-25"],
            ["Galatians 1:18-24","recalls","Acts 9:26-31"],
            ["1 Corinthians 9:1-6","recalls","Acts 9:1-9"],
            ["Acts 9:26-31","recalls","Acts 9:1-9"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 11:1-10","continues","Acts 10:44-48"],
            ["Acts 11:19-26","continues","Acts 11:11-18"],
            ["Acts 12:1-5","continues","Acts 11:27-30"],
            ["Acts 12:24-25","continues","Acts 12:18-23"],
            ["Acts 11:19-26","recalls","Acts 9:26-31"],
            ["Acts 12:12-17","recalls","Acts 12:1-5"],
            ["Acts 12:24-25","recalls","Acts 12:12-17"],
            ["Acts 15:6-12","recalls","Acts 11:11-18"],
            ["Acts 10:34-43","recalls","Luke 24:36-43"],
            ["Acts 10:34-43","recalls","Acts 1:6-11"],
            ["Acts 11:11-18","recalls","Acts 10:34-43"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 14:19-23","route","Acts 14:1-7"],
            ["Acts 14:19-23","route","Acts 13:44-52"],
            ["Acts 14:24-28","route","Acts 13:13-25"],
            ["Acts 14:24-28","route","Acts 13:1-3"],
            ["Acts 15:22-35","recalls","Acts 15:1-5"],
            ["Acts 15:36-41","recalls","Acts 14:19-23"],
            ["Acts 15:36-41","recalls","Acts 13:4-12"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 16:1-5","route","Acts 14:19-23"],
            ["Acts 16:35-40","recalls","Acts 16:16-24"],
            ["Acts 16:35-40","route","Acts 16:11-15"],
            ["Acts 18:1-8","route","Acts 17:10-15"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 19:1-7","route","Acts 18:18-23"],
            ["Acts 19:1-7","recalls","Mark 1:1-8"],
            ["Acts 19:1-7","recalls","Matthew 3:7-12"],
            ["Acts 19:35-41","recalls","Acts 19:21-27"],
            ["Acts 20:1-6","route","Acts 19:21-27"],
            ["Acts 20:1-6","route","Acts 19:28-34"],
            ["Acts 27:1-8","route","Acts 19:28-34"],
            ["Acts 23:6-11","recalls","Acts 19:21-27"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 21:7-16","recalls","Acts 11:27-30"],
            ["Acts 21:7-16","route","Acts 8:36-40"],
            ["Acts 21:7-16","recalls","Acts 20:17-27"],
            ["Acts 21:27-36","recalls","Acts 21:7-16"],
            ["Acts 21:27-36","route","Acts 20:1-6"],
            ["Acts 21:17-26","recalls","Acts 15:13-21"],
            ["Acts 22:22-30","parallel","Acts 16:35-40"],
            ["Acts 23:23-30","recalls","Acts 23:6-11"],
            ["Acts 23:31-35","recalls","Acts 21:37-40"],
            ["Acts 23:31-35","route","Acts 21:7-16"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Acts 24:1-9","recalls","Acts 23:23-30"],
            ["Acts 24:22-27","recalls","Acts 23:31-35"],
            ["Acts 25:13-22","recalls","Acts 25:1-5"],
            ["Acts 25:23-27","recalls","Acts 25:6-12"],
            ["Acts 26:1-8","recalls","Acts 23:6-11"],
            ["Acts 26:19-23","recalls","Acts 21:27-36"],
            ["Acts 27:1-8","continues","Acts 25:6-12"],
            ["Acts 27:21-26","recalls","Acts 27:9-12"],
            ["Acts 27:39-44","continues","Acts 27:21-26"],
            ["Acts 28:1-6","continues","Acts 27:21-26"],
            ["Acts 28:11-16","route","Acts 27:1-8"],
            ["Acts 28:11-16","continues","Acts 23:6-11"],
            ["Acts 28:17-22","recalls","Acts 21:27-36"],
            ["Acts 28:17-22","recalls","Acts 26:1-8"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Romans 1:1-7","recalls","Matthew 1:1-6"],
            ["Romans 1:1-7","parallel","Acts 13:13-25"],
            ["2 Timothy 2:8-13","parallel","Romans 1:1-7"],
            ["Romans 15:22-29","recalls","Romans 1:8-15"],
            ["Romans 15:30-33","parallel","Romans 1:8-15"],
            ["Acts 28:11-16","route","Romans 1:8-15"],
            ["Romans 5:12-14","recalls","Genesis 3:6-7"],
            ["Romans 5:12-14","recalls","Genesis 5:1-5"],
            ["1 Corinthians 15:20-28","parallel","Romans 5:15-19"],
            ["1 Corinthians 15:42-49","parallel","Romans 5:12-14"],
            ["Romans 7:7-13","recalls","Deuteronomy 5:16-21"],
            ["Romans 2:1-11","continues","Romans 1:24-32"],
            ["Romans 3:9-18","continues","Romans 3:1-8"],
            ["Romans 3:19-20","continues","Romans 3:9-18"],
            ["Romans 3:21-26","continues","Romans 3:19-20"],
            ["Romans 3:27-31","continues","Romans 3:21-26"],
            ["Romans 4:1-8","continues","Romans 3:27-31"],
            ["Romans 4:9-12","continues","Romans 4:1-8"],
            ["Romans 4:13-17","continues","Romans 4:9-12"],
            ["Romans 4:18-22","continues","Romans 4:13-17"],
            ["Romans 4:23-25","continues","Romans 4:18-22"],
            ["Romans 5:1-5","continues","Romans 4:23-25"],
            ["Romans 5:15-19","continues","Romans 5:12-14"],
            ["Romans 5:20-21","continues","Romans 5:15-19"],
            ["Romans 6:1-11","continues","Romans 5:20-21"],
            ["Romans 6:12-14","continues","Romans 6:1-11"],
            ["Romans 6:15-23","continues","Romans 6:12-14"],
            ["Romans 7:1-6","continues","Romans 6:15-23"],
            ["Romans 7:7-13","continues","Romans 7:1-6"],
            ["Romans 7:14-20","continues","Romans 7:7-13"],
            ["Romans 7:21-25","continues","Romans 7:14-20"],
            ["Romans 8:1-4","continues","Romans 7:21-25"],
            ["Romans 8:5-11","continues","Romans 8:1-4"],
            ["Romans 8:12-17","continues","Romans 8:5-11"],
            ["Romans 8:18-25","continues","Romans 8:12-17"],
            ["Romans 8:26-30","continues","Romans 8:18-25"],
            ["Romans 8:31-34","continues","Romans 8:26-30"],
            ["Romans 8:35-39","continues","Romans 8:31-34"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Romans 11:1-6","parallel","2 Corinthians 11:22-29"],
            ["Romans 13:8-10","recalls","Deuteronomy 5:16-21"],
            ["Romans 16:3-5","recalls","Acts 18:24-28"],
            ["Romans 15:22-29","route","Acts 28:11-16"],
            ["Romans 16:25-27","recalls","Romans 1:1-7"],
            ["Romans 9:6-13","continues","Romans 9:1-5"],
            ["Romans 9:14-18","continues","Romans 9:6-13"],
            ["Romans 9:19-24","continues","Romans 9:14-18"],
            ["Romans 9:25-29","continues","Romans 9:19-24"],
            ["Romans 9:30-33","continues","Romans 9:25-29"],
            ["Romans 10:1-4","continues","Romans 9:30-33"],
            ["Romans 10:5-13","continues","Romans 10:1-4"],
            ["Romans 10:14-17","continues","Romans 10:5-13"],
            ["Romans 10:18-21","continues","Romans 10:14-17"],
            ["Romans 11:1-6","continues","Romans 10:18-21"],
            ["Romans 11:7-10","continues","Romans 11:1-6"],
            ["Romans 11:11-15","continues","Romans 11:7-10"],
            ["Romans 11:16-24","continues","Romans 11:11-15"],
            ["Romans 11:25-32","continues","Romans 11:16-24"],
            ["Romans 11:33-36","continues","Romans 11:25-32"],
            ["Romans 12:3-8","continues","Romans 12:1-2"],
            ["Romans 12:9-13","continues","Romans 12:3-8"],
            ["Romans 12:14-16","continues","Romans 12:9-13"],
            ["Romans 12:17-21","continues","Romans 12:14-16"],
            ["Romans 13:8-10","continues","Romans 13:1-7"],
            ["Romans 13:11-14","continues","Romans 13:8-10"],
            ["Romans 14:5-9","continues","Romans 14:1-4"],
            ["Romans 14:10-13","continues","Romans 14:5-9"],
            ["Romans 14:14-18","continues","Romans 14:10-13"],
            ["Romans 14:19-23","continues","Romans 14:14-18"],
            ["Romans 15:1-6","continues","Romans 14:19-23"],
            ["Romans 15:7-13","continues","Romans 15:1-6"],
            ["Romans 15:22-29","continues","Romans 15:14-21"],
            ["Romans 15:30-33","continues","Romans 15:22-29"],
            ["Romans 16:3-5","continues","Romans 16:1-2"],
            ["Romans 16:6-10","continues","Romans 16:3-5"],
            ["Romans 16:11-13","continues","Romans 16:6-10"],
            ["Romans 16:14-16","continues","Romans 16:11-13"],
            ["Romans 16:17-20","continues","Romans 16:14-16"],
            ["Romans 16:21-24","continues","Romans 16:17-20"],
            ["Romans 16:25-27","continues","Romans 16:21-24"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["1 Corinthians 1:10-17","continues","1 Corinthians 1:1-9"],
            ["1 Corinthians 1:18-25","continues","1 Corinthians 1:10-17"],
            ["1 Corinthians 1:26-31","continues","1 Corinthians 1:18-25"],
            ["1 Corinthians 2:1-5","continues","1 Corinthians 1:26-31"],
            ["1 Corinthians 2:6-9","continues","1 Corinthians 2:1-5"],
            ["1 Corinthians 2:10-16","continues","1 Corinthians 2:6-9"],
            ["1 Corinthians 3:1-4","continues","1 Corinthians 2:10-16"],
            ["1 Corinthians 3:5-9","continues","1 Corinthians 3:1-4"],
            ["1 Corinthians 3:10-15","continues","1 Corinthians 3:5-9"],
            ["1 Corinthians 3:16-17","continues","1 Corinthians 3:10-15"],
            ["1 Corinthians 3:18-23","continues","1 Corinthians 3:16-17"],
            ["1 Corinthians 4:1-5","continues","1 Corinthians 3:18-23"],
            ["1 Corinthians 4:6-13","continues","1 Corinthians 4:1-5"],
            ["1 Corinthians 4:14-17","continues","1 Corinthians 4:6-13"],
            ["1 Corinthians 4:18-21","continues","1 Corinthians 4:14-17"],
            ["1 Corinthians 5:6-8","continues","1 Corinthians 5:1-5"],
            ["1 Corinthians 5:9-13","continues","1 Corinthians 5:6-8"],
            ["1 Corinthians 6:9-11","continues","1 Corinthians 6:1-8"],
            ["1 Corinthians 6:12-20","continues","1 Corinthians 6:9-11"],
            ["1 Corinthians 7:8-16","continues","1 Corinthians 7:1-7"],
            ["1 Corinthians 7:17-24","continues","1 Corinthians 7:8-16"],
            ["1 Corinthians 7:25-31","continues","1 Corinthians 7:17-24"],
            ["1 Corinthians 7:32-35","continues","1 Corinthians 7:25-31"],
            ["1 Corinthians 7:36-40","continues","1 Corinthians 7:32-35"],
            ["1 Corinthians 8:7-13","continues","1 Corinthians 8:1-6"],
            ["1 Corinthians 9:1-6","continues","1 Corinthians 8:7-13"],
            ["1 Corinthians 9:7-14","continues","1 Corinthians 9:1-6"],
            ["1 Corinthians 9:15-18","continues","1 Corinthians 9:7-14"],
            ["1 Corinthians 9:19-23","continues","1 Corinthians 9:15-18"],
            ["1 Corinthians 9:24-27","continues","1 Corinthians 9:19-23"],
            ["1 Corinthians 10:1-5","continues","1 Corinthians 9:24-27"],
            ["1 Corinthians 10:6-13","continues","1 Corinthians 10:1-5"],
            ["1 Corinthians 10:14-22","continues","1 Corinthians 10:6-13"],
            ["1 Corinthians 10:23-33","continues","1 Corinthians 10:14-22"],
            ["1 Corinthians 11:1-1","continues","1 Corinthians 10:23-33"],
            ["1 Corinthians 11:17-22","continues","1 Corinthians 11:2-16"],
            ["1 Corinthians 11:23-26","continues","1 Corinthians 11:17-22"],
            ["1 Corinthians 11:27-34","continues","1 Corinthians 11:23-26"],
            ["1 Corinthians 12:4-11","continues","1 Corinthians 12:1-3"],
            ["1 Corinthians 12:12-20","continues","1 Corinthians 12:4-11"],
            ["1 Corinthians 12:21-27","continues","1 Corinthians 12:12-20"],
            ["1 Corinthians 12:28-31","continues","1 Corinthians 12:21-27"],
            ["1 Corinthians 13:1-3","continues","1 Corinthians 12:28-31"],
            ["1 Corinthians 13:4-7","continues","1 Corinthians 13:1-3"],
            ["1 Corinthians 13:8-13","continues","1 Corinthians 13:4-7"],
            ["1 Corinthians 14:1-5","continues","1 Corinthians 13:8-13"],
            ["1 Corinthians 14:6-12","continues","1 Corinthians 14:1-5"],
            ["1 Corinthians 14:13-19","continues","1 Corinthians 14:6-12"],
            ["1 Corinthians 14:20-25","continues","1 Corinthians 14:13-19"],
            ["1 Corinthians 14:26-33","continues","1 Corinthians 14:20-25"],
            ["1 Corinthians 14:34-40","continues","1 Corinthians 14:26-33"],
            ["1 Corinthians 15:12-19","continues","1 Corinthians 15:1-11"],
            ["1 Corinthians 15:20-28","continues","1 Corinthians 15:12-19"],
            ["1 Corinthians 15:29-34","continues","1 Corinthians 15:20-28"],
            ["1 Corinthians 15:35-41","continues","1 Corinthians 15:29-34"],
            ["1 Corinthians 15:42-49","continues","1 Corinthians 15:35-41"],
            ["1 Corinthians 15:50-58","continues","1 Corinthians 15:42-49"],
            ["1 Corinthians 16:5-9","continues","1 Corinthians 16:1-4"],
            ["1 Corinthians 16:13-18","continues","1 Corinthians 16:10-12"],
            ["1 Corinthians 16:21-24","continues","1 Corinthians 16:19-20"],
            ["1 Corinthians 3:1-4","recalls","1 Corinthians 1:10-17"],
            ["1 Corinthians 3:18-23","recalls","1 Corinthians 1:10-17"],
            ["1 Corinthians 4:6-13","recalls","1 Corinthians 3:5-9"],
            ["1 Corinthians 10:14-22","continues","1 Corinthians 8:1-6"],
            ["1 Corinthians 10:23-33","continues","1 Corinthians 8:7-13"],
            ["1 Corinthians 11:23-26","parallel","1 Corinthians 10:14-22"],
            ["1 Corinthians 12:21-27","parallel","1 Corinthians 3:16-17"],
            ["1 Corinthians 14:1-5","continues","1 Corinthians 12:4-11"],
            ["1 Corinthians 16:10-12","recalls","1 Corinthians 4:14-17"],
            ["1 Corinthians 16:13-18","recalls","1 Corinthians 1:10-17"],
            ["1 Corinthians 2:1-5","recalls","Acts 18:1-8"],
            ["1 Corinthians 7:36-40","parallel","Romans 7:1-6"],
            ["1 Corinthians 8:7-13","parallel","Romans 14:14-18"],
            ["1 Corinthians 10:23-33","parallel","Romans 14:19-23"],
            ["1 Corinthians 12:12-20","parallel","Romans 12:3-8"],
            ["1 Corinthians 16:1-4","parallel","Romans 15:22-29"],
            ["1 Corinthians 16:1-4","parallel","2 Corinthians 9:1-5"],
            ["1 Corinthians 16:5-9","route","Acts 19:21-27"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["2 Corinthians 1:3-7","continues","2 Corinthians 1:1-2"],
            ["2 Corinthians 1:8-11","continues","2 Corinthians 1:3-7"],
            ["2 Corinthians 1:12-14","continues","2 Corinthians 1:8-11"],
            ["2 Corinthians 1:15-22","continues","2 Corinthians 1:12-14"],
            ["2 Corinthians 1:23-24","continues","2 Corinthians 1:15-22"],
            ["2 Corinthians 2:1-4","continues","2 Corinthians 1:23-24"],
            ["2 Corinthians 2:5-11","continues","2 Corinthians 2:1-4"],
            ["2 Corinthians 2:14-17","continues","2 Corinthians 2:12-13"],
            ["2 Corinthians 3:1-6","continues","2 Corinthians 2:14-17"],
            ["2 Corinthians 3:7-11","continues","2 Corinthians 3:1-6"],
            ["2 Corinthians 3:12-18","continues","2 Corinthians 3:7-11"],
            ["2 Corinthians 4:1-6","continues","2 Corinthians 3:12-18"],
            ["2 Corinthians 4:7-12","continues","2 Corinthians 4:1-6"],
            ["2 Corinthians 4:13-15","continues","2 Corinthians 4:7-12"],
            ["2 Corinthians 4:16-18","continues","2 Corinthians 4:13-15"],
            ["2 Corinthians 5:1-5","continues","2 Corinthians 4:16-18"],
            ["2 Corinthians 5:6-10","continues","2 Corinthians 5:1-5"],
            ["2 Corinthians 5:11-15","continues","2 Corinthians 5:6-10"],
            ["2 Corinthians 5:16-21","continues","2 Corinthians 5:11-15"],
            ["2 Corinthians 6:1-2","continues","2 Corinthians 5:16-21"],
            ["2 Corinthians 6:3-10","continues","2 Corinthians 6:1-2"],
            ["2 Corinthians 6:11-13","continues","2 Corinthians 6:3-10"],
            ["2 Corinthians 6:14-18","continues","2 Corinthians 6:11-13"],
            ["2 Corinthians 7:1-1","continues","2 Corinthians 6:14-18"],
            ["2 Corinthians 7:2-4","continues","2 Corinthians 7:1-1"],
            ["2 Corinthians 7:5-7","continues","2 Corinthians 7:2-4"],
            ["2 Corinthians 7:8-12","continues","2 Corinthians 7:5-7"],
            ["2 Corinthians 7:13-16","continues","2 Corinthians 7:8-12"],
            ["2 Corinthians 8:10-15","continues","2 Corinthians 8:6-9"],
            ["2 Corinthians 8:16-21","continues","2 Corinthians 8:10-15"],
            ["2 Corinthians 10:7-11","continues","2 Corinthians 10:1-6"],
            ["2 Corinthians 10:12-18","continues","2 Corinthians 10:7-11"],
            ["2 Corinthians 11:1-4","continues","2 Corinthians 10:12-18"],
            ["2 Corinthians 11:5-12","continues","2 Corinthians 11:1-4"],
            ["2 Corinthians 11:13-15","continues","2 Corinthians 11:5-12"],
            ["2 Corinthians 11:16-21","continues","2 Corinthians 11:13-15"],
            ["2 Corinthians 11:22-29","continues","2 Corinthians 11:16-21"],
            ["2 Corinthians 11:30-33","continues","2 Corinthians 11:22-29"],
            ["2 Corinthians 12:7-10","continues","2 Corinthians 12:1-6"],
            ["2 Corinthians 12:11-13","continues","2 Corinthians 12:7-10"],
            ["2 Corinthians 12:14-18","continues","2 Corinthians 12:11-13"],
            ["2 Corinthians 12:19-21","continues","2 Corinthians 12:14-18"],
            ["2 Corinthians 13:1-4","continues","2 Corinthians 12:19-21"],
            ["2 Corinthians 13:5-10","continues","2 Corinthians 13:1-4"],
            ["2 Corinthians 13:11-14","continues","2 Corinthians 13:5-10"],
            ["2 Corinthians 7:8-12","recalls","2 Corinthians 2:1-4"],
            ["2 Corinthians 12:14-18","recalls","2 Corinthians 8:6-9"],
            ["2 Corinthians 13:1-4","recalls","2 Corinthians 12:14-18"],
            ["2 Corinthians 12:11-13","recalls","2 Corinthians 11:5-12"],
            ["2 Corinthians 1:15-22","parallel","1 Corinthians 16:5-9"],
            ["2 Corinthians 5:6-10","parallel","Romans 14:10-13"],
            ["2 Corinthians 6:14-18","parallel","1 Corinthians 3:16-17"],
            ["2 Corinthians 8:1-5","parallel","Romans 15:22-29"],
            ["2 Corinthians 8:10-15","parallel","1 Corinthians 16:1-4"],
            ["2 Corinthians 11:1-4","recalls","Genesis 3:1-5"],
            ["2 Corinthians 11:5-12","parallel","1 Corinthians 9:15-18"],
            ["2 Corinthians 13:5-10","parallel","1 Corinthians 11:27-34"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Galatians 1:6-10","continues","Galatians 1:1-5"],
            ["Galatians 1:11-17","continues","Galatians 1:6-10"],
            ["Galatians 1:18-24","continues","Galatians 1:11-17"],
            ["Galatians 2:1-5","continues","Galatians 1:18-24"],
            ["Galatians 2:6-10","continues","Galatians 2:1-5"],
            ["Galatians 2:15-21","continues","Galatians 2:11-14"],
            ["Galatians 3:1-5","continues","Galatians 2:15-21"],
            ["Galatians 3:6-9","continues","Galatians 3:1-5"],
            ["Galatians 3:10-14","continues","Galatians 3:6-9"],
            ["Galatians 3:15-18","continues","Galatians 3:10-14"],
            ["Galatians 3:19-22","continues","Galatians 3:15-18"],
            ["Galatians 3:23-29","continues","Galatians 3:19-22"],
            ["Galatians 4:1-7","continues","Galatians 3:23-29"],
            ["Galatians 4:8-11","continues","Galatians 4:1-7"],
            ["Galatians 4:12-16","continues","Galatians 4:8-11"],
            ["Galatians 4:17-20","continues","Galatians 4:12-16"],
            ["Galatians 4:28-31","continues","Galatians 4:21-27"],
            ["Galatians 5:1-6","continues","Galatians 4:28-31"],
            ["Galatians 5:7-12","continues","Galatians 5:1-6"],
            ["Galatians 5:13-15","continues","Galatians 5:7-12"],
            ["Galatians 5:16-21","continues","Galatians 5:13-15"],
            ["Galatians 5:22-26","continues","Galatians 5:16-21"],
            ["Galatians 6:1-5","continues","Galatians 5:22-26"],
            ["Galatians 6:6-10","continues","Galatians 6:1-5"],
            ["Ephesians 1:3-6","continues","Ephesians 1:1-2"],
            ["Ephesians 1:7-12","continues","Ephesians 1:3-6"],
            ["Ephesians 1:13-14","continues","Ephesians 1:7-12"],
            ["Ephesians 1:15-23","continues","Ephesians 1:13-14"],
            ["Ephesians 2:1-7","continues","Ephesians 1:15-23"],
            ["Ephesians 2:8-10","continues","Ephesians 2:1-7"],
            ["Ephesians 2:11-13","continues","Ephesians 2:8-10"],
            ["Ephesians 2:14-18","continues","Ephesians 2:11-13"],
            ["Ephesians 2:19-22","continues","Ephesians 2:14-18"],
            ["Ephesians 3:1-6","continues","Ephesians 2:19-22"],
            ["Ephesians 3:7-13","continues","Ephesians 3:1-6"],
            ["Ephesians 3:14-19","continues","Ephesians 3:7-13"],
            ["Ephesians 3:20-21","continues","Ephesians 3:14-19"],
            ["Ephesians 4:7-10","continues","Ephesians 4:1-6"],
            ["Ephesians 4:11-16","continues","Ephesians 4:7-10"],
            ["Ephesians 4:17-24","continues","Ephesians 4:11-16"],
            ["Ephesians 4:25-28","continues","Ephesians 4:17-24"],
            ["Ephesians 4:29-32","continues","Ephesians 4:25-28"],
            ["Ephesians 5:1-7","continues","Ephesians 4:29-32"],
            ["Ephesians 5:8-14","continues","Ephesians 5:1-7"],
            ["Ephesians 5:15-21","continues","Ephesians 5:8-14"],
            ["Ephesians 5:22-24","continues","Ephesians 5:15-21"],
            ["Ephesians 5:25-33","continues","Ephesians 5:22-24"],
            ["Ephesians 6:1-4","continues","Ephesians 5:25-33"],
            ["Ephesians 6:5-9","continues","Ephesians 6:1-4"],
            ["Ephesians 6:14-17","continues","Ephesians 6:10-13"],
            ["Ephesians 6:18-20","continues","Ephesians 6:14-17"],
            ["Ephesians 6:21-24","continues","Ephesians 6:18-20"],
            ["Galatians 2:15-21","parallel","Romans 3:21-26"],
            ["Galatians 3:15-18","parallel","Romans 4:13-17"],
            ["Galatians 3:19-22","parallel","Romans 3:19-20"],
            ["Galatians 4:1-7","parallel","Romans 8:12-17"],
            ["Galatians 4:28-31","parallel","Romans 9:6-13"],
            ["Galatians 5:7-12","parallel","1 Corinthians 5:6-8"],
            ["Galatians 5:16-21","parallel","Romans 8:5-11"],
            ["Galatians 6:11-18","parallel","2 Corinthians 5:16-21"],
            ["Ephesians 1:3-6","parallel","Galatians 4:1-7"],
            ["Ephesians 1:13-14","parallel","2 Corinthians 1:15-22"],
            ["Ephesians 2:8-10","parallel","Romans 3:27-31"],
            ["Ephesians 2:19-22","parallel","1 Corinthians 3:10-15"],
            ["Ephesians 3:1-6","parallel","Galatians 3:23-29"],
            ["Ephesians 4:11-16","parallel","1 Corinthians 12:21-27"],
            ["Ephesians 4:29-32","recalls","Ephesians 1:13-14"],
            ["Ephesians 5:8-14","parallel","Romans 13:11-14"],
            ["Ephesians 6:18-20","parallel","Colossians 4:2-6"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Philippians 1:3-11","continues","Philippians 1:1-2"],
            ["Philippians 1:12-18","continues","Philippians 1:3-11"],
            ["Philippians 1:19-26","continues","Philippians 1:12-18"],
            ["Philippians 1:27-30","continues","Philippians 1:19-26"],
            ["Philippians 2:1-4","continues","Philippians 1:27-30"],
            ["Philippians 2:5-11","continues","Philippians 2:1-4"],
            ["Philippians 2:12-18","continues","Philippians 2:5-11"],
            ["Philippians 2:19-24","continues","Philippians 2:12-18"],
            ["Philippians 2:25-30","continues","Philippians 2:19-24"],
            ["Philippians 3:4-11","continues","Philippians 3:1-3"],
            ["Philippians 3:12-16","continues","Philippians 3:4-11"],
            ["Philippians 3:17-21","continues","Philippians 3:12-16"],
            ["Philippians 4:1-3","continues","Philippians 3:17-21"],
            ["Philippians 4:4-7","continues","Philippians 4:1-3"],
            ["Philippians 4:8-9","continues","Philippians 4:4-7"],
            ["Philippians 4:14-20","continues","Philippians 4:10-13"],
            ["Philippians 4:21-23","continues","Philippians 4:14-20"],
            ["Colossians 1:3-8","continues","Colossians 1:1-2"],
            ["Colossians 1:9-14","continues","Colossians 1:3-8"],
            ["Colossians 1:15-20","continues","Colossians 1:9-14"],
            ["Colossians 1:21-23","continues","Colossians 1:15-20"],
            ["Colossians 1:24-29","continues","Colossians 1:21-23"],
            ["Colossians 2:1-5","continues","Colossians 1:24-29"],
            ["Colossians 2:6-10","continues","Colossians 2:1-5"],
            ["Colossians 2:11-15","continues","Colossians 2:6-10"],
            ["Colossians 2:16-19","continues","Colossians 2:11-15"],
            ["Colossians 2:20-23","continues","Colossians 2:16-19"],
            ["Colossians 3:1-4","continues","Colossians 2:20-23"],
            ["Colossians 3:5-11","continues","Colossians 3:1-4"],
            ["Colossians 3:12-17","continues","Colossians 3:5-11"],
            ["Colossians 3:22-25","continues","Colossians 3:18-21"],
            ["Colossians 4:1-1","continues","Colossians 3:22-25"],
            ["Colossians 4:2-6","continues","Colossians 4:1-1"],
            ["Colossians 4:10-11","continues","Colossians 4:7-9"],
            ["Colossians 4:12-14","continues","Colossians 4:10-11"],
            ["Colossians 4:15-16","continues","Colossians 4:12-14"],
            ["Colossians 4:17-18","continues","Colossians 4:15-16"],
            ["1 Thessalonians 1:2-5","continues","1 Thessalonians 1:1-1"],
            ["1 Thessalonians 1:6-10","continues","1 Thessalonians 1:2-5"],
            ["1 Thessalonians 2:1-4","continues","1 Thessalonians 1:6-10"],
            ["1 Thessalonians 2:5-8","continues","1 Thessalonians 2:1-4"],
            ["1 Thessalonians 2:9-12","continues","1 Thessalonians 2:5-8"],
            ["1 Thessalonians 2:13-16","continues","1 Thessalonians 2:9-12"],
            ["1 Thessalonians 2:17-20","continues","1 Thessalonians 2:13-16"],
            ["1 Thessalonians 4:9-12","continues","1 Thessalonians 4:1-8"],
            ["1 Thessalonians 5:1-3","continues","1 Thessalonians 4:13-18"],
            ["1 Thessalonians 5:4-11","continues","1 Thessalonians 5:1-3"],
            ["1 Thessalonians 5:12-15","continues","1 Thessalonians 5:4-11"],
            ["1 Thessalonians 5:16-22","continues","1 Thessalonians 5:12-15"],
            ["1 Thessalonians 5:23-28","continues","1 Thessalonians 5:16-22"],
            ["2 Thessalonians 1:3-5","continues","2 Thessalonians 1:1-2"],
            ["2 Thessalonians 1:6-10","continues","2 Thessalonians 1:3-5"],
            ["2 Thessalonians 1:11-12","continues","2 Thessalonians 1:6-10"],
            ["2 Thessalonians 2:3-5","continues","2 Thessalonians 2:1-2"],
            ["2 Thessalonians 2:6-12","continues","2 Thessalonians 2:3-5"],
            ["2 Thessalonians 2:13-17","continues","2 Thessalonians 2:6-12"],
            ["2 Thessalonians 3:1-5","continues","2 Thessalonians 2:13-17"],
            ["Philippians 1:1-2","parallel","Colossians 1:1-2"],
            ["Philippians 2:19-24","parallel","1 Corinthians 4:14-17"],
            ["Philippians 3:4-11","parallel","2 Corinthians 11:22-29"],
            ["Philippians 3:12-16","parallel","1 Corinthians 9:24-27"],
            ["Philippians 3:17-21","parallel","1 Corinthians 15:50-58"],
            ["Colossians 1:9-14","parallel","Ephesians 1:7-12"],
            ["Colossians 1:15-20","parallel","Ephesians 1:15-23"],
            ["Colossians 1:24-29","parallel","Ephesians 3:1-6"],
            ["Colossians 2:11-15","parallel","Romans 6:1-11"],
            ["Colossians 2:16-19","parallel","Romans 14:5-9"],
            ["Colossians 3:5-11","parallel","Ephesians 4:17-24"],
            ["Colossians 4:17-18","parallel","1 Corinthians 16:21-24"],
            ["1 Thessalonians 4:9-12","parallel","2 Thessalonians 3:11-13"],
            ["2 Thessalonians 1:3-5","parallel","1 Thessalonians 1:2-5"],
            ["2 Thessalonians 2:1-2","parallel","1 Thessalonians 4:13-18"],
            ["2 Thessalonians 2:1-2","parallel","1 Thessalonians 5:1-3"],
            ["2 Thessalonians 3:16-18","parallel","Colossians 4:17-18"],
            ["Colossians 4:12-14","recalls","Colossians 1:3-8"],
            ["1 Thessalonians 3:1-5","route","Acts 17:10-15"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["1 Timothy 1:3-7","continues","1 Timothy 1:1-2"],
            ["1 Timothy 1:8-11","continues","1 Timothy 1:3-7"],
            ["1 Timothy 1:12-17","continues","1 Timothy 1:8-11"],
            ["1 Timothy 1:18-20","continues","1 Timothy 1:12-17"],
            ["1 Timothy 2:8-10","continues","1 Timothy 2:1-7"],
            ["1 Timothy 2:11-15","continues","1 Timothy 2:8-10"],
            ["1 Timothy 3:8-13","continues","1 Timothy 3:1-7"],
            ["1 Timothy 3:14-16","continues","1 Timothy 3:8-13"],
            ["1 Timothy 4:6-10","continues","1 Timothy 4:1-5"],
            ["1 Timothy 4:11-16","continues","1 Timothy 4:6-10"],
            ["1 Timothy 5:3-8","continues","1 Timothy 5:1-2"],
            ["1 Timothy 5:9-10","continues","1 Timothy 5:3-8"],
            ["1 Timothy 5:11-16","continues","1 Timothy 5:9-10"],
            ["1 Timothy 5:21-25","continues","1 Timothy 5:17-20"],
            ["1 Timothy 6:6-10","continues","1 Timothy 6:3-5"],
            ["1 Timothy 6:11-16","continues","1 Timothy 6:6-10"],
            ["1 Timothy 6:17-19","continues","1 Timothy 6:11-16"],
            ["1 Timothy 6:20-21","continues","1 Timothy 6:17-19"],
            ["2 Timothy 1:3-7","continues","2 Timothy 1:1-2"],
            ["2 Timothy 1:8-12","continues","2 Timothy 1:3-7"],
            ["2 Timothy 1:13-14","continues","2 Timothy 1:8-12"],
            ["2 Timothy 1:15-18","continues","2 Timothy 1:13-14"],
            ["2 Timothy 2:1-2","continues","2 Timothy 1:15-18"],
            ["2 Timothy 2:8-13","continues","2 Timothy 2:3-7"],
            ["2 Timothy 2:14-19","continues","2 Timothy 2:8-13"],
            ["2 Timothy 2:20-22","continues","2 Timothy 2:14-19"],
            ["2 Timothy 2:23-26","continues","2 Timothy 2:20-22"],
            ["2 Timothy 3:6-9","continues","2 Timothy 3:1-5"],
            ["2 Timothy 3:10-13","continues","2 Timothy 3:6-9"],
            ["2 Timothy 3:14-17","continues","2 Timothy 3:10-13"],
            ["2 Timothy 4:1-5","continues","2 Timothy 3:14-17"],
            ["2 Timothy 4:6-8","continues","2 Timothy 4:1-5"],
            ["Titus 1:5-9","continues","Titus 1:1-4"],
            ["Titus 1:10-16","continues","Titus 1:5-9"],
            ["Titus 2:1-5","continues","Titus 1:10-16"],
            ["Titus 2:6-10","continues","Titus 2:1-5"],
            ["Titus 2:11-15","continues","Titus 2:6-10"],
            ["Titus 3:4-8","continues","Titus 3:1-3"],
            ["Titus 3:9-11","continues","Titus 3:4-8"],
            ["2 Timothy 1:3-7","parallel","1 Timothy 4:11-16"],
            ["Titus 3:9-11","parallel","1 Timothy 1:3-7"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Hebrews 1:5-14","continues","Hebrews 1:1-4"],
            ["Hebrews 2:1-4","continues","Hebrews 1:5-14"],
            ["Hebrews 2:5-9","continues","Hebrews 2:1-4"],
            ["Hebrews 2:10-13","continues","Hebrews 2:5-9"],
            ["Hebrews 2:14-18","continues","Hebrews 2:10-13"],
            ["Hebrews 3:1-6","continues","Hebrews 2:14-18"],
            ["Hebrews 3:7-11","continues","Hebrews 3:1-6"],
            ["Hebrews 3:12-15","continues","Hebrews 3:7-11"],
            ["Hebrews 3:16-19","continues","Hebrews 3:12-15"],
            ["Hebrews 4:1-5","continues","Hebrews 3:16-19"],
            ["Hebrews 4:6-10","continues","Hebrews 4:1-5"],
            ["Hebrews 4:11-13","continues","Hebrews 4:6-10"],
            ["Hebrews 4:14-16","continues","Hebrews 4:11-13"],
            ["Hebrews 5:1-4","continues","Hebrews 4:14-16"],
            ["Hebrews 5:5-10","continues","Hebrews 5:1-4"],
            ["Hebrews 6:1-3","continues","Hebrews 5:11-14"],
            ["Hebrews 6:4-8","continues","Hebrews 6:1-3"],
            ["Hebrews 6:9-12","continues","Hebrews 6:4-8"],
            ["Hebrews 6:13-15","continues","Hebrews 6:9-12"],
            ["Hebrews 6:16-20","continues","Hebrews 6:13-15"],
            ["Hebrews 7:1-3","continues","Hebrews 6:16-20"],
            ["Hebrews 7:4-10","continues","Hebrews 7:1-3"],
            ["Hebrews 7:11-19","continues","Hebrews 7:4-10"],
            ["Hebrews 7:20-22","continues","Hebrews 7:11-19"],
            ["Hebrews 7:23-28","continues","Hebrews 7:20-22"],
            ["Hebrews 8:1-5","continues","Hebrews 7:23-28"],
            ["Hebrews 8:6-13","continues","Hebrews 8:1-5"],
            ["Hebrews 9:1-5","continues","Hebrews 8:6-13"],
            ["Hebrews 9:6-10","continues","Hebrews 9:1-5"],
            ["Hebrews 9:11-15","continues","Hebrews 9:6-10"],
            ["Hebrews 9:16-22","continues","Hebrews 9:11-15"],
            ["Hebrews 9:23-28","continues","Hebrews 9:16-22"],
            ["Hebrews 10:1-4","continues","Hebrews 9:23-28"],
            ["Hebrews 10:5-10","continues","Hebrews 10:1-4"],
            ["Hebrews 10:11-18","continues","Hebrews 10:5-10"],
            ["Hebrews 10:19-25","continues","Hebrews 10:11-18"],
            ["Hebrews 10:26-31","continues","Hebrews 10:19-25"],
            ["Hebrews 10:35-39","continues","Hebrews 10:32-34"],
            ["Hebrews 11:1-3","continues","Hebrews 10:35-39"],
            ["Hebrews 12:1-3","continues","Hebrews 11:36-40"],
            ["Hebrews 12:4-11","continues","Hebrews 12:1-3"],
            ["Hebrews 12:12-15","continues","Hebrews 12:4-11"],
            ["Hebrews 12:16-17","continues","Hebrews 12:12-15"],
            ["Hebrews 12:18-21","continues","Hebrews 12:16-17"],
            ["Hebrews 12:22-24","continues","Hebrews 12:18-21"],
            ["Hebrews 12:25-29","continues","Hebrews 12:22-24"],
            ["Hebrews 13:10-14","continues","Hebrews 13:7-9"],
            ["Hebrews 13:15-17","continues","Hebrews 13:10-14"],
            ["Hebrews 13:22-25","continues","Hebrews 13:18-21"],
            ["James 1:5-8","continues","James 1:1-4"],
            ["James 1:12-15","continues","James 1:9-11"],
            ["James 1:16-18","continues","James 1:12-15"],
            ["James 1:22-25","continues","James 1:19-21"],
            ["James 1:26-27","continues","James 1:22-25"],
            ["James 2:5-7","continues","James 2:1-4"],
            ["James 2:8-13","continues","James 2:5-7"],
            ["James 2:18-20","continues","James 2:14-17"],
            ["James 2:21-24","continues","James 2:18-20"],
            ["James 2:25-26","continues","James 2:21-24"],
            ["James 3:3-6","continues","James 3:1-2"],
            ["James 3:7-12","continues","James 3:3-6"],
            ["James 3:13-18","continues","James 3:7-12"],
            ["James 4:1-3","continues","James 3:13-18"],
            ["James 4:4-10","continues","James 4:1-3"],
            ["James 4:11-12","continues","James 4:4-10"],
            ["James 5:1-6","continues","James 4:13-17"],
            ["James 5:7-11","continues","James 5:1-6"],
            ["James 5:17-18","continues","James 5:13-16"],
            ["Hebrews 11:22-22","parallel","Exodus 13:17-19"],
            ["James 2:21-24","parallel","Hebrews 11:17-19"],
            ["James 2:25-26","parallel","Hebrews 11:30-31"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["1 Peter 1:3-9","continues","1 Peter 1:1-2"],
            ["1 Peter 1:10-12","continues","1 Peter 1:3-9"],
            ["1 Peter 1:13-16","continues","1 Peter 1:10-12"],
            ["1 Peter 1:17-21","continues","1 Peter 1:13-16"],
            ["1 Peter 1:22-25","continues","1 Peter 1:17-21"],
            ["1 Peter 2:1-3","continues","1 Peter 1:22-25"],
            ["1 Peter 2:4-8","continues","1 Peter 2:1-3"],
            ["1 Peter 2:9-10","continues","1 Peter 2:4-8"],
            ["1 Peter 2:13-17","continues","1 Peter 2:11-12"],
            ["1 Peter 2:18-20","continues","1 Peter 2:13-17"],
            ["1 Peter 2:21-25","continues","1 Peter 2:18-20"],
            ["1 Peter 3:1-6","continues","1 Peter 2:21-25"],
            ["1 Peter 3:7-7","continues","1 Peter 3:1-6"],
            ["1 Peter 3:8-12","continues","1 Peter 3:7-7"],
            ["1 Peter 3:13-17","continues","1 Peter 3:8-12"],
            ["1 Peter 3:18-22","continues","1 Peter 3:13-17"],
            ["1 Peter 4:1-6","continues","1 Peter 3:18-22"],
            ["1 Peter 4:12-16","continues","1 Peter 4:7-11"],
            ["1 Peter 4:17-19","continues","1 Peter 4:12-16"],
            ["1 Peter 5:5-7","continues","1 Peter 5:1-4"],
            ["1 Peter 5:8-11","continues","1 Peter 5:5-7"],
            ["2 Peter 1:5-11","continues","2 Peter 1:1-4"],
            ["2 Peter 1:12-15","continues","2 Peter 1:5-11"],
            ["2 Peter 1:16-18","continues","2 Peter 1:12-15"],
            ["2 Peter 1:19-21","continues","2 Peter 1:16-18"],
            ["2 Peter 2:4-5","continues","2 Peter 2:1-3"],
            ["2 Peter 2:6-9","continues","2 Peter 2:4-5"],
            ["2 Peter 2:10-14","continues","2 Peter 2:6-9"],
            ["2 Peter 2:15-16","continues","2 Peter 2:10-14"],
            ["2 Peter 2:17-19","continues","2 Peter 2:15-16"],
            ["2 Peter 2:20-22","continues","2 Peter 2:17-19"],
            ["2 Peter 3:3-7","continues","2 Peter 3:1-2"],
            ["2 Peter 3:8-9","continues","2 Peter 3:3-7"],
            ["2 Peter 3:10-13","continues","2 Peter 3:8-9"],
            ["2 Peter 3:14-16","continues","2 Peter 3:10-13"],
            ["2 Peter 3:17-18","continues","2 Peter 3:14-16"],
            ["1 John 1:5-7","continues","1 John 1:1-4"],
            ["1 John 1:8-10","continues","1 John 1:5-7"],
            ["1 John 2:1-2","continues","1 John 1:8-10"],
            ["1 John 2:3-6","continues","1 John 2:1-2"],
            ["1 John 2:7-11","continues","1 John 2:3-6"],
            ["1 John 2:15-17","continues","1 John 2:12-14"],
            ["1 John 2:24-27","continues","1 John 2:18-23"],
            ["1 John 2:28-29","continues","1 John 2:24-27"],
            ["1 John 3:1-3","continues","1 John 2:28-29"],
            ["1 John 3:4-10","continues","1 John 3:1-3"],
            ["1 John 3:11-15","continues","1 John 3:4-10"],
            ["1 John 3:16-18","continues","1 John 3:11-15"],
            ["1 John 3:19-24","continues","1 John 3:16-18"],
            ["1 John 4:7-12","continues","1 John 4:1-6"],
            ["1 John 4:13-16","continues","1 John 4:7-12"],
            ["1 John 4:17-21","continues","1 John 4:13-16"],
            ["1 John 5:1-5","continues","1 John 4:17-21"],
            ["1 John 5:6-8","continues","1 John 5:1-5"],
            ["1 John 5:9-12","continues","1 John 5:6-8"],
            ["1 John 5:13-15","continues","1 John 5:9-12"],
            ["1 John 5:16-17","continues","1 John 5:13-15"],
            ["1 John 5:18-21","continues","1 John 5:16-17"],
            ["2 John 1:4-6","continues","2 John 1:1-3"],
            ["2 John 1:7-9","continues","2 John 1:4-6"],
            ["2 John 1:10-11","continues","2 John 1:7-9"],
            ["2 John 1:12-13","continues","2 John 1:10-11"],
            ["3 John 1:5-8","continues","3 John 1:1-4"],
            ["3 John 1:9-10","continues","3 John 1:5-8"],
            ["3 John 1:11-12","continues","3 John 1:9-10"],
            ["3 John 1:13-14","continues","3 John 1:11-12"],
            ["Jude 1:3-4","continues","Jude 1:1-2"],
            ["Jude 1:5-7","continues","Jude 1:3-4"],
            ["Jude 1:8-10","continues","Jude 1:5-7"],
            ["Jude 1:11-11","continues","Jude 1:8-10"],
            ["Jude 1:12-13","continues","Jude 1:11-11"],
            ["Jude 1:14-16","continues","Jude 1:12-13"],
            ["Jude 1:17-19","continues","Jude 1:14-16"],
            ["Jude 1:20-23","continues","Jude 1:17-19"],
            ["Jude 1:24-25","continues","Jude 1:20-23"],
            ["1 John 3:16-18","parallel","James 2:14-17"],
            ["1 John 3:11-15","parallel","Hebrews 11:4-4"],
            ["1 John 3:11-15","parallel","Jude 1:11-11"],
            ["2 John 1:10-11","parallel","3 John 1:5-8"],
            ["3 John 1:5-8","parallel","1 John 3:16-18"],
            ["Jude 1:12-13","parallel","2 Peter 2:17-19"],
            ["Jude 1:20-23","parallel","James 5:19-20"],
            ["1 Peter 3:18-22","parallel","Hebrews 11:7-7"],
            ["2 Peter 2:4-5","parallel","Hebrews 11:7-7"],
            ["1 Peter 5:1-4","parallel","Titus 1:5-9"],
        ):
            self.assertIn(expected, links)
        for expected in (
            ["Revelation 1:4-8","continues","Revelation 1:1-3"],
            ["Revelation 1:9-11","continues","Revelation 1:4-8"],
            ["Revelation 1:12-16","continues","Revelation 1:9-11"],
            ["Revelation 1:17-20","continues","Revelation 1:12-16"],
            ["Revelation 2:1-7","continues","Revelation 1:17-20"],
            ["Revelation 2:14-17","continues","Revelation 2:12-13"],
            ["Revelation 2:24-29","continues","Revelation 2:18-23"],
            ["Revelation 3:19-22","continues","Revelation 3:14-18"],
            ["Revelation 4:1-3","continues","Revelation 3:19-22"],
            ["Revelation 4:4-6","continues","Revelation 4:1-3"],
            ["Revelation 4:7-8","continues","Revelation 4:4-6"],
            ["Revelation 4:9-11","continues","Revelation 4:7-8"],
            ["Revelation 5:1-4","continues","Revelation 4:9-11"],
            ["Revelation 5:5-7","continues","Revelation 5:1-4"],
            ["Revelation 5:8-10","continues","Revelation 5:5-7"],
            ["Revelation 5:11-14","continues","Revelation 5:8-10"],
            ["Revelation 6:1-2","continues","Revelation 5:11-14"],
            ["Revelation 6:3-4","continues","Revelation 6:1-2"],
            ["Revelation 6:5-6","continues","Revelation 6:3-4"],
            ["Revelation 6:7-8","continues","Revelation 6:5-6"],
            ["Revelation 6:9-11","continues","Revelation 6:7-8"],
            ["Revelation 6:12-14","continues","Revelation 6:9-11"],
            ["Revelation 6:15-17","continues","Revelation 6:12-14"],
            ["Revelation 7:1-3","continues","Revelation 6:15-17"],
            ["Revelation 7:4-8","continues","Revelation 7:1-3"],
            ["Revelation 7:9-12","continues","Revelation 7:4-8"],
            ["Revelation 7:13-17","continues","Revelation 7:9-12"],
            ["Revelation 8:1-2","continues","Revelation 7:13-17"],
            ["Revelation 8:3-6","continues","Revelation 8:1-2"],
            ["Revelation 8:7-7","continues","Revelation 8:3-6"],
            ["Revelation 8:8-9","continues","Revelation 8:7-7"],
            ["Revelation 8:10-11","continues","Revelation 8:8-9"],
            ["Revelation 8:12-13","continues","Revelation 8:10-11"],
            ["Revelation 9:1-2","continues","Revelation 8:12-13"],
            ["Revelation 9:3-6","continues","Revelation 9:1-2"],
            ["Revelation 9:7-12","continues","Revelation 9:3-6"],
            ["Revelation 9:13-16","continues","Revelation 9:7-12"],
            ["Revelation 9:17-19","continues","Revelation 9:13-16"],
            ["Revelation 9:20-21","continues","Revelation 9:17-19"],
            ["Revelation 10:1-4","continues","Revelation 9:20-21"],
            ["Revelation 10:5-7","continues","Revelation 10:1-4"],
            ["Revelation 10:8-11","continues","Revelation 10:5-7"],
            ["Revelation 11:1-2","continues","Revelation 10:8-11"],
            ["Revelation 11:3-6","continues","Revelation 11:1-2"],
            ["Revelation 11:15-18","continues","Revelation 11:11-14"],
            ["Revelation 11:19-19","continues","Revelation 11:15-18"],
            ["Revelation 12:1-2","continues","Revelation 11:19-19"],
            ["Revelation 12:3-6","continues","Revelation 12:1-2"],
            ["Revelation 12:7-9","continues","Revelation 12:3-6"],
            ["Revelation 12:10-12","continues","Revelation 12:7-9"],
            ["Revelation 12:13-17","continues","Revelation 12:10-12"],
            ["Revelation 13:1-4","continues","Revelation 12:13-17"],
            ["Revelation 13:5-10","continues","Revelation 13:1-4"],
            ["Revelation 13:11-15","continues","Revelation 13:5-10"],
            ["Revelation 13:16-18","continues","Revelation 13:11-15"],
            ["Revelation 14:1-5","continues","Revelation 13:16-18"],
            ["Revelation 14:6-7","continues","Revelation 14:1-5"],
            ["Revelation 14:8-8","continues","Revelation 14:6-7"],
            ["Revelation 14:9-12","continues","Revelation 14:8-8"],
            ["Revelation 14:13-13","continues","Revelation 14:9-12"],
            ["Revelation 14:14-16","continues","Revelation 14:13-13"],
            ["Revelation 14:17-20","continues","Revelation 14:14-16"],
            ["Revelation 15:1-4","continues","Revelation 14:17-20"],
            ["Revelation 15:5-8","continues","Revelation 15:1-4"],
            ["Revelation 16:1-2","continues","Revelation 15:5-8"],
            ["Revelation 16:3-3","continues","Revelation 16:1-2"],
            ["Revelation 16:4-7","continues","Revelation 16:3-3"],
            ["Revelation 16:8-9","continues","Revelation 16:4-7"],
            ["Revelation 16:10-11","continues","Revelation 16:8-9"],
            ["Revelation 16:12-16","continues","Revelation 16:10-11"],
            ["Revelation 16:17-21","continues","Revelation 16:12-16"],
            ["Revelation 17:1-2","continues","Revelation 16:17-21"],
            ["Revelation 17:3-6","continues","Revelation 17:1-2"],
            ["Revelation 17:7-11","continues","Revelation 17:3-6"],
            ["Revelation 17:12-14","continues","Revelation 17:7-11"],
            ["Revelation 17:15-18","continues","Revelation 17:12-14"],
            ["Revelation 18:1-3","continues","Revelation 17:15-18"],
            ["Revelation 18:4-8","continues","Revelation 18:1-3"],
            ["Revelation 18:9-10","continues","Revelation 18:4-8"],
            ["Revelation 18:11-16","continues","Revelation 18:9-10"],
            ["Revelation 18:17-19","continues","Revelation 18:11-16"],
            ["Revelation 18:20-20","continues","Revelation 18:17-19"],
            ["Revelation 18:21-24","continues","Revelation 18:20-20"],
            ["Revelation 19:1-5","continues","Revelation 18:21-24"],
            ["Revelation 19:6-10","continues","Revelation 19:1-5"],
            ["Revelation 19:11-16","continues","Revelation 19:6-10"],
            ["Revelation 19:17-18","continues","Revelation 19:11-16"],
            ["Revelation 19:19-21","continues","Revelation 19:17-18"],
            ["Revelation 20:1-3","continues","Revelation 19:19-21"],
            ["Revelation 20:4-6","continues","Revelation 20:1-3"],
            ["Revelation 20:7-10","continues","Revelation 20:4-6"],
            ["Revelation 20:11-15","continues","Revelation 20:7-10"],
            ["Revelation 21:1-4","continues","Revelation 20:11-15"],
            ["Revelation 21:5-8","continues","Revelation 21:1-4"],
            ["Revelation 21:9-14","continues","Revelation 21:5-8"],
            ["Revelation 21:15-17","continues","Revelation 21:9-14"],
            ["Revelation 21:18-21","continues","Revelation 21:15-17"],
            ["Revelation 21:22-27","continues","Revelation 21:18-21"],
            ["Revelation 22:1-2","continues","Revelation 21:22-27"],
            ["Revelation 22:3-5","continues","Revelation 22:1-2"],
            ["Revelation 22:6-9","continues","Revelation 22:3-5"],
            ["Revelation 22:10-11","continues","Revelation 22:6-9"],
            ["Revelation 22:12-15","continues","Revelation 22:10-11"],
            ["Revelation 22:16-17","continues","Revelation 22:12-15"],
            ["Revelation 22:18-19","continues","Revelation 22:16-17"],
            ["Revelation 22:20-21","continues","Revelation 22:18-19"],
            ["Revelation 14:1-5","parallel","Revelation 7:4-8"],
            ["Revelation 11:7-10","parallel","Revelation 17:7-11"],
            ["Revelation 19:6-10","parallel","Revelation 22:6-9"],
            ["Revelation 20:7-10","parallel","Revelation 12:7-9"],
            ["Revelation 21:9-14","parallel","Revelation 17:1-2"],
            ["Revelation 22:18-19","parallel","Revelation 1:1-3"],
        ):
            self.assertIn(expected, links)
        esther = ["Esther 1:1-4","Esther 1:5-8","Esther 1:9-12","Esther 1:13-20","Esther 1:21-22","Esther 2:1-4","Esther 2:5-7","Esther 2:8-11","Esther 2:12-14","Esther 2:15-18","Esther 2:19-23","Esther 3:1-6","Esther 3:7-11","Esther 3:12-15","Esther 4:1-4","Esther 4:5-9","Esther 4:10-14","Esther 4:15-17","Esther 5:1-5","Esther 5:6-8","Esther 5:9-14","Esther 6:1-3","Esther 6:4-9","Esther 6:10-11","Esther 6:12-14","Esther 7:1-6","Esther 7:7-8","Esther 7:9-10","Esther 8:1-2","Esther 8:3-8","Esther 8:9-14","Esther 8:15-17","Esther 9:1-5","Esther 9:6-10","Esther 9:11-15","Esther 9:16-19","Esther 9:20-28","Esther 9:29-32","Esther 10:1-3"]
        for earlier, later in zip(esther, esther[1:]):
            self.assertIn([later, "continues", earlier], links)
        for source, targets in {"2:15-18":["1:9-12","2:5-7"],"4:5-9":["3:12-15"],"6:1-3":["2:19-23"],"7:9-10":["2:19-23"],"8:1-2":["3:7-11","2:5-7"],"8:3-8":["3:12-15"],"9:1-5":["8:9-14","3:12-15"],"9:20-28":["3:7-11","7:9-10","9:11-15"],"9:29-32":["2:15-18"]}.items():
            for target in targets:
                self.assertIn(["Esther " + source, "recalls", "Esther " + target], links)
        ruth = ["Ruth 1:1-2","Ruth 1:3-5","Ruth 1:6-10","Ruth 1:11-14","Ruth 1:15-18","Ruth 1:19-22","Ruth 2:1-3","Ruth 2:4-7","Ruth 2:8-13","Ruth 2:14-16","Ruth 2:17-20","Ruth 2:21-23","Ruth 3:1-5","Ruth 3:6-9","Ruth 3:10-13","Ruth 3:14-18","Ruth 4:1-4","Ruth 4:5-8","Ruth 4:9-12","Ruth 4:13-17","Ruth 4:18-22"]
        for earlier, later in zip(ruth, ruth[1:]):
            self.assertIn([later, "continues", earlier], links)
        for target in ("Genesis 29:31-35", "Genesis 30:22-24", "Genesis 38:27-30", "Ruth 1:3-5"):
            self.assertIn(["Ruth 4:9-12", "recalls", target], links)
        for target in ("1 Chronicles 2:1-5", "1 Chronicles 2:9-17", "Matthew 1:1-6"):
            self.assertIn(["Ruth 4:18-22", "parallel", target], links)
        for section in ("Joshua 2:8-14", "Joshua 2:15-21"):
            self.assertIn(["Joshua 6:22-25", "fulfills_oath", section], links)
        chapters = {int(a.split()[1].split(":")[0]) for a, kind, _ in links
                    if a.startswith("Revelation ") and kind == "recalls"}
        self.assertEqual(chapters, set(range(1, 23)))
        for source, target in (
            ("9:3-6", "Exodus 10:12-20"), ("9:7-12", "Joel 2:1-11"),
            ("11:3-6", "Zechariah 4:8-14"), ("13:1-4", "Revelation 12:3-6"),
            ("22:1-2", "Genesis 2:8-14"), ("22:1-2", "Ezekiel 47:7-12"),
        ):
            self.assertIn(["Revelation " + source, "recalls", target], links)
        path = [f"Acts {ch}:{a}-{b}" for ch, a, b in books["Acts"]
                if ch > 20 or (ch == 20 and a == 28)]
        self.assertEqual((path[0], path[-1]), ("Acts 20:28-38", "Acts 28:30-31"))
        for previous, current in zip(path, path[1:]):
            self.assertIn([current, "continues", previous], links)
        meals = (("Matthew 16:5-12", "Matthew 14:13-21", "Matthew 15:29-39"),
                 ("Mark 8:10-21", "Mark 6:35-44", "Mark 8:1-9"))
        for recall, first, second in meals:
            for target in (first, second):
                self.assertIn([recall, "recalls", target], links)
        for _, first, _ in meals:
            for _, _, second in meals:
                self.assertFalse(any(kind == "parallel" and {a, b} == {first, second}
                                     for a, kind, b in links))
        a, kind, b = links[0]
        for bad in (None, [a], [[a, kind, a]], [links[0], [b, kind, a]],
                    [[a, kind, "Exodus 12:1-99"]], [[a, "unknown", b]], [[a, kind, {}]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                review.scene_links(books, bad)

    def test_complete_citation_index(self):
        self.assertEqual(len(review.CODES), 66)
        self.assertEqual(len(set(review.CODES.values())), 66)
        self.assertEqual(review.CODES['Ecclesiastes'], 'Ec')
        self.assertEqual(review.CODES['Song of Solomon'], 'Song')
        self.assertEqual(review.CODES['1 Chronicles'], '1Ch')
        self.assertEqual(review.CODES['Revelation'], 'Re')


class JobCastTests(unittest.TestCase):
    def test_rejects_a_later_daughter_in_the_earlier_household(self):
        scenes = Path(__file__).with_name('job.txt').read_text(encoding='utf8').splitlines()
        review.check_job_cast(scenes)
        scenes[0] = scenes[0].replace(' | ', ' JemimaUz | ')
        with self.assertRaisesRegex(ValueError, 'Job later household'):
            review.check_job_cast(scenes)

    def test_rejects_a_missing_speaker_even_when_the_verse_range_is_intact(self):
        scenes = Path(__file__).with_name('job.txt').read_text(encoding='utf8').splitlines()
        changed = [s.replace('EliphazUz', 'BildadUz') if s.startswith('4:') else s
                   for s in scenes]
        with self.assertRaisesRegex(ValueError, 'Job speaker'):
            review.check_job_cast(changed)


class ReviewGroups(unittest.TestCase):
    def test_no_cast_is_not_a_portrait_match(self):
        self.assertEqual(review.review_group(['-'], False), 'unassigned')

    def test_stage_hold_overrides_matching_identity(self):
        self.assertEqual(review.review_group(['DavidLast'], True), 'flagged')
        self.assertEqual(review.review_group(['Samson', 'Manoah'], False), 'cast_match')


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.key = 'judges/samson'
        self.people = {self.key: {'state': 'escalated', 'portraits': []}}
        self.v2 = dict(id=self.key + '/portraits/adult/primary/v002',
                       stage='adult', slot='primary', current=True, status='approved')
        self.row = dict(id=self.key, images=[self.v2['id']], history=[
            dict(self.v2, current=False, status='escalated', id=self.v2['id'][:-1] + '1'), self.v2])

    def selected(self):
        source = Mock()
        source.read_text.return_value = json.dumps(dict(rows=[self.row]))
        return review.approved_people(self.people, source)

    def test_owner_revision_overrides_older_approval_only_for_that_version(self):
        for asset in review.REVISION_HOLDS:
            key, suffix = asset.split('/portraits/')
            stage, slot, version = suffix.split('/')
            self.assertEqual((slot, version), ('primary', 'v001'))
            old = dict(id=asset, stage=stage, slot=slot, current=True, status='approved')
            self.people = {key: dict(state='approved', portraits=[
                dict(asset_id=asset, decision='approved')])}
            self.row = dict(id=key, images=[asset], history=[old])
            self.assertEqual(self.selected(), set())
            self.assertEqual(review.approved_people(self.people, None), set())
            new = dict(old, id=asset[:-1] + '2')
            old['current'] = False
            self.row.update(images=[new['id']], history=[old, new])
            self.assertEqual(self.selected(), {key})

    def test_superseded_hold(self):
        self.assertEqual(self.selected(), {self.key})
        self.assertEqual(self.people[self.key]['state'], 'escalated')

    def test_current_must_be_approved(self):
        self.v2['status'] = 'escalated'
        self.assertRaises(ValueError, self.selected)

    def test_two_current_in_same_slot(self):
        self.row['history'].append(self.v2.copy())
        self.assertRaises(ValueError, self.selected)

    def test_wrong_person(self):
        self.v2['id'] = 'judges/manoah/portraits/adult/primary/v002'
        self.row['images'] = [self.v2['id']]
        self.assertRaises(ValueError, self.selected)

    def test_missing_image(self):
        self.row['images'] = []
        self.assertRaises(ValueError, self.selected)

    def test_roster_mismatch(self):
        self.people['judges/manoah'] = {}
        self.assertRaises(ValueError, self.selected)


if __name__ == '__main__':
    unittest.main()
