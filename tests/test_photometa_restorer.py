import unittest
import server

class TestPhotoMeta(unittest.TestCase):
    def test_locations(self):
        self.assertIn("vosges", server.KNOWN_LOCATIONS)
        self.assertIn("toul", server.KNOWN_LOCATIONS)

if __name__ == "__main__":
    unittest.main()
