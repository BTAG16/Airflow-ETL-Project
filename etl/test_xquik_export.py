import json
import tempfile
import unittest
from pathlib import Path

from xquik_export import load_xquik_rows


class XquikExportTest(unittest.TestCase):
    def test_load_json_array(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_path = Path(tmp_dir) / "tweets.json"
            export_path.write_text(
                json.dumps(
                    [
                        {
                            "username": "alice",
                            "text": "hello",
                            "favorites": "5",
                            "retweets": "2",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            rows = load_xquik_rows(export_path)
            self.assertEqual(rows[0]["user"], "alice")
            self.assertEqual(rows[0]["text"], "hello")
            self.assertEqual(rows[0]["like_count"], 5)
            self.assertEqual(rows[0]["retweet_count"], 2)

    def test_load_csv(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_path = Path(tmp_dir) / "tweets.csv"
            export_path.write_text("author,full_text,like_count\nbob,csv row,3\n", encoding="utf-8")
            rows = load_xquik_rows(export_path)
            self.assertEqual(rows[0]["user"], "bob")
            self.assertEqual(rows[0]["text"], "csv row")
            self.assertEqual(rows[0]["like_count"], 3)

    def test_reject_bad_suffix(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_path = Path(tmp_dir) / "tweets.txt"
            export_path.write_text("text", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, ".json"):
                load_xquik_rows(export_path)


if __name__ == "__main__":
    unittest.main()
