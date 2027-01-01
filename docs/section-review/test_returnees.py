import unittest
from returnees import count


class RegisterNumbers(unittest.TestCase):
    def test_scores(self):
        self.assertEqual(count('an hundred fourscore and eight'), 188)
        self.assertEqual(count('six hundred threescore and seven'), 667)

    def test_large_total(self):
        self.assertEqual(count('[was] forty and two thousand three hundred [and] threescore'), 42360)

    def test_indefinite_articles(self):
        self.assertEqual(count('two thousand an hundred seventy and two'), 2172)
        self.assertEqual(count('a thousand two hundred fifty and four'), 1254)

    def test_reject_unparsed_words(self):
        with self.assertRaises(KeyError):
            count('six hundred unknown')


if __name__ == '__main__':
    unittest.main()
