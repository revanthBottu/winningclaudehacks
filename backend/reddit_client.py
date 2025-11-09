import os
import praw

def get_reddit_client():
    client_id = os.environ.get("REDDIT_CLIENT_ID")
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
    username = os.environ.get("REDDIT_USERNAME")
    password = os.environ.get("REDDIT_PASSWORD")
    user_agent = os.environ.get("REDDIT_USER_AGENT")

    if not all([client_id, client_secret, username, password, user_agent]):
        raise ValueError("Missing required Reddit credentials in environment variables")

    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        username=username,
        password=password,
        user_agent=user_agent
    )

    return reddit

def search_reddit(query: str, limit: int = 10):
    reddit = get_reddit_client()

    posts_data = []

    for submission in reddit.subreddit("all").search(query, limit=limit * 2):
        if submission.over_18 or submission.removed_by_category or submission.author is None:
            continue

        submission.comments.replace_more(limit=0)
        top_comments = []

        for comment in submission.comments[:5]:
            if hasattr(comment, 'body') and comment.body and comment.body != "[deleted]" and comment.body != "[removed]":
                top_comments.append(comment.body)

        post_data = {
            "title": submission.title,
            "subreddit": submission.subreddit.display_name,
            "score": submission.score,
            "url": submission.url,
            "created_utc": submission.created_utc,
            "comments": top_comments
        }

        posts_data.append(post_data)

        if len(posts_data) >= limit:
            break

    return {"posts": posts_data}
