import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from series_policy import Packet
from packet_history import replay, authorize
from series_protocol import target


class Series(unittest.TestCase):
    def setUp(self):
        self.scope = "20261222-deuteronomy-fixture"
        self.members = [[f"person-{i}", "adult", 1] for i in range(8)]
        self.manifest = dict(schema=1, purpose="read-verified-originals", decision="approved",
            packets=[dict(scope=self.scope, members=self.members, release_sha256="a"*64)])
        self.packet = Packet(self.scope, self.manifest)

    def test_opening_pair_and_receipt_barrier(self):
        p=self.packet
        def change(kind, i):
            return f"A\t{p.BASE}/{kind}/{p.PEOPLE[i]}.json"
        history=[]
        for i in range(0,8,2):
            rev=str(i)
            history.append((rev,sorted([change("charges",i),change("charges",i+1)])))
            for j in (i,i+1):
                self.assertEqual(authorize(history,j,rev,p),i)
                with self.assertRaises(ValueError):
                    authorize(history,8,rev,p)
                history.append((rev+"r"+str(j),[change("receipts",j)]))
                with self.assertRaises(ValueError):
                    authorize(history,j,rev,p)
        self.assertEqual(authorize(history,8,"plan",p),8)
        with self.assertRaises(ValueError):
            replay(history+history,p)

    def test_duplicate_rejected(self):
        self.members[0]=self.members[1]
        with self.assertRaises(ValueError):
            Packet(self.scope,self.manifest)

    def test_book_route(self):
        p=self.packet
        req=dict(schema=1, purpose="production-asset-upload",request_id="01234567-1234-4321-8123-123456789abc",
            source_commit="c"*40,source_sha256="d"*64,nonce="b"*64,sha256="a"*64,size=200,
            content_type="image/jpeg",asset=dict(kind="comparison",book="deuteronomy",
            packet_id=self.scope,creative_version=1,asset_id="comparison"))
        self.assertEqual(p.ordinal(req),16)
        self.assertIn("/deuteronomy/",target(req)[0])
        req["asset"]["book"]="numbers"
        with self.assertRaises(ValueError):
            p.ordinal(req)
