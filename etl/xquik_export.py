import csv
import json
from pathlib import Path


TEXT_FIELDS = ("text", "tweet", "full_text", "content", "body")
TIME_FIELDS = ("created_at", "createdAt", "published_at", "timestamp", "time")
LIKE_FIELDS = ("like_count", "likeCount", "favorite_count", "favorites", "likes")
RETWEET_FIELDS = ("retweet_count", "retweetCount", "retweets", "reposts")
USER_FIELDS = ("user", "username", "authorUsername", "author", "screen_name")


def _first_value(record, fields, default=""):
    for field in fields:
        value = record.get(field)
        if value is not None and str(value).strip():
            return value
    return default


def _username(record, default_user):
    value = _first_value(record, USER_FIELDS, default_user)
    if isinstance(value, dict):
        return str(_first_value(value, ("username", "screen_name"), default_user))
    return str(value)


def _tweet_record(record):
    tweet = record.get("tweet")
    if not isinstance(tweet, dict):
        return record
    return {**record, **tweet}


def _load_json_records(raw_text, file_name):
    if file_name.endswith(".jsonl"):
        return [
            json.loads(line)
            for line in raw_text.splitlines()
            if line.strip()
        ]
    parsed = json.loads(raw_text)
    if isinstance(parsed, list):
        return parsed
    if isinstance(parsed, dict):
        for key in ("data", "tweets", "results", "items"):
            value = parsed.get(key)
            if isinstance(value, list):
                return value
        return [parsed]
    raise ValueError("Xquik export must be a JSON object or array.")


def _load_csv_records(raw_text):
    return list(csv.DictReader(raw_text.splitlines()))


def load_xquik_rows(export_path, default_user="xquik"):
    path = Path(export_path)
    raw_text = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.lower()

    if suffix == ".csv":
        records = _load_csv_records(raw_text)
    elif suffix in {".json", ".jsonl"}:
        try:
            records = _load_json_records(raw_text, path.name.lower())
        except json.JSONDecodeError as exc:
            raise ValueError("Xquik JSON export contains invalid JSON.") from exc
    else:
        raise ValueError("Xquik export must be a .json, .jsonl, or .csv file.")

    rows = []
    for record in records:
        if not isinstance(record, dict):
            continue
        normalized_record = _tweet_record(record)
        text = str(_first_value(normalized_record, TEXT_FIELDS)).strip()
        if not text:
            continue
        rows.append(
            {
                "user": _username(normalized_record, default_user),
                "text": text,
                "like_count": int(_first_value(normalized_record, LIKE_FIELDS, 0) or 0),
                "retweet_count": int(_first_value(normalized_record, RETWEET_FIELDS, 0) or 0),
                "created_at": _first_value(normalized_record, TIME_FIELDS),
            }
        )
    return rows
