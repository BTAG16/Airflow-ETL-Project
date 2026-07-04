import os
import tweepy
import pandas as pd
import json
from datetime import datetime
import s3fs
from xquik_export import load_xquik_rows

try:
    from config.config import S3_BUCKET, TWITTER_BEARER_TOKEN
except ModuleNotFoundError:
    S3_BUCKET = os.getenv("S3_BUCKET", "")
    TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")


def output_path_for(file_name):
    configured_path = os.getenv("OUTPUT_PATH")
    if configured_path:
        return configured_path
    if S3_BUCKET:
        return f"{S3_BUCKET}/{file_name}"
    return file_name

def run_twitter_etl():
    xquik_export_path = os.getenv("XQUIK_EXPORT_PATH")
    if xquik_export_path:
        df = pd.DataFrame(load_xquik_rows(xquik_export_path, default_user="JeffBezos"))
        df.to_csv(output_path_for("jeffbezos_twitter_data.csv"), index=False)
        print("CSV saved successfully")
        return df

    bearer_token = TWITTER_BEARER_TOKEN

    # Client
    client = tweepy.Client(bearer_token=bearer_token)

    # Create API object
    user =client.get_user(username="JeffBezos")
    user_id = user.data.id

    tweets = client.get_users_tweets(user_id,
                                max_results=50,
                                exclude=["retweets"],
                                tweet_fields=["created_at", "public_metrics"])

    tweet_list = []
    for tweet in tweets.data:
        refined_tweet = {
            "user" : "JeffBezos",
            'text' : tweet.text,
            'like_count' : tweet.public_metrics["like_count"],
            'retweet_count' : tweet.public_metrics["retweet_count"],
            'created_at' : tweet.created_at
        }
        tweet_list.append(refined_tweet)


    df = pd.DataFrame(tweet_list)
    # df.to_csv("jeffbezos_twitter_data.csv", index=False)
    df.to_csv(output_path_for("jeffbezos_twitter_data.csv"), index=False)
    print("CSV saved successfully")
    return df
