import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from packet_history import authorize, replay, batch


def event(folder, *slots):
    return folder+str(slots), sorted(
        f"A\t{batch.BASE}/{folder}/{batch.PEOPLE[i]}.json" for i in slots)


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.history = [event(f, i) for i in range(2) for f in ("charges","receipts")]
        self.pair = event("charges",2,3)
        self.open = self.history + [self.pair]

    def test_overlap(self):
        for i in (2,3):
            self.assertEqual(authorize(self.open,i,self.pair[0]),2)
        first = self.open + [event("receipts",2)]
        self.assertEqual(authorize(first,3,self.pair[0]),2)
        with self.assertRaises(ValueError):
            authorize(first,2,self.pair[0])
        with self.assertRaises(ValueError):
            authorize(self.open,3,"unrelated")

    def test_stop(self):
        for extra in (self.pair, event("receipts",3), event("charges",4,5),
                      event("receipts",2,3), ("delete",["D\t"+self.pair[1][0][2:]])):
            with self.assertRaises(ValueError):
                replay(self.open+[extra])
        for slots in ((2,4),(1,2),(2,3,4)):
            with self.assertRaises(ValueError):
                replay(self.history+[event("charges",*slots)])

    def test_barrier(self):
        history = self.history[:]
        for i in (2,4,6):
            history.extend([event("charges",i,i+1),event("receipts",i)])
            with self.assertRaises(ValueError):
                authorize(history,8,"plan")
            history.append(event("receipts",i+1))
        self.assertEqual(authorize(history,8,"plan"),8)
        with self.assertRaises(ValueError):
            replay(history+[self.pair])
