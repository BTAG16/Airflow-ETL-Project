import tweepy
import pandas as pd
import json
from datetime import datetime
import s3fs
from config.config import TWITTER_BEARER_TOKEN, S3_BUCKET

def run_twitter_etl():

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
    df.to_csv(f"{S3_BUCKET}/jeffbezos_twitter_data.csv", index=False)
    print("CSV saved successfully")