import unittest
from buddy import STATUS, answer

class RouteChecks(unittest.TestCase):
    def test_track_caffeine_is_not_an_order(self):
        self.assertIsNone(STATUS.search("Can I track how much caffeine I drink?"))

    def test_broken_delivery(self):
        reply=answer("My order arrived broken.")
        self.assertEqual(reply["sources"], ["kb-013"])
        self.assertIn("photo",reply["answer"])

    def test_missing_parcel(self):
        for q in ["My parcel never arrived.", "Where is my order?", "My order still hasn't arrived!"]:
            with self.subTest(q=q):
                reply=answer(q)
                self.assertEqual(reply["route"],"Order handoff")
                self.assertEqual(reply["input_tokens"],0)

if __name__ == "__main__":
    unittest.main()
