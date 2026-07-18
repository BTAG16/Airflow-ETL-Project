import json
import tempfile
import unittest
from pathlib import Path

from etl.xquik_export import load_xquik_rows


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

    def test_load_json_lines(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_path = Path(tmp_dir) / "tweets.jsonl"
            export_path.write_text(
                '{"username":"alice","text":"first"}\n\n'
                '{"username":"bob","text":"second","retweets":4}\n',
                encoding="utf-8",
            )
            rows = load_xquik_rows(export_path)
            self.assertEqual([row["user"] for row in rows], ["alice", "bob"])
            self.assertEqual(rows[1]["retweet_count"], 4)

    def test_load_current_xquik_fields(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_path = Path(tmp_dir) / "tweet.json"
            export_path.write_text(
                json.dumps(
                    {
                        "tweet": {
                            "text": "current fields",
                            "likeCount": 8,
                            "retweetCount": 3,
                            "createdAt": "2026-07-18T00:00:00Z",
                        },
                        "author": {"username": "carol"},
                    }
                ),
                encoding="utf-8",
            )
            rows = load_xquik_rows(export_path)
            self.assertEqual(rows[0]["user"], "carol")
            self.assertEqual(rows[0]["like_count"], 8)
            self.assertEqual(rows[0]["retweet_count"], 3)
            self.assertEqual(rows[0]["created_at"], "2026-07-18T00:00:00Z")

    def test_reject_bad_suffix(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            export_path = Path(tmp_dir) / "tweets.txt"
            export_path.write_text("text", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, ".json"):
                load_xquik_rows(export_path)


if __name__ == "__main__":
    unittest.main()
