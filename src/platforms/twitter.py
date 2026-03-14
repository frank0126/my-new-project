"""Twitter/X platform integration."""

import requests
from typing import List
from datetime import datetime
from ..models import TwitterPost
from .base import BasePlatform


class TwitterPlatform(BasePlatform):
    """Twitter/X platform implementation."""

    def __init__(self, config=None):
        """Initialize Twitter platform."""
        super().__init__(config)
        self.platform_name = "twitter"
        self.api_base = "https://api.twitter.com/2"

    def authenticate(self) -> bool:
        """Authenticate with Twitter API."""
        if not self.config or not self.config.twitter_bearer_token:
            print("Warning: Twitter Bearer Token not configured. Using placeholder mode.")
            return False

        # Test authentication
        try:
            headers = {"Authorization": f"Bearer {self.config.twitter_bearer_token}"}
            response = requests.get(f"{self.api_base}/users/me", headers=headers)
            self.is_authenticated = response.status_code == 200
            return self.is_authenticated
        except Exception as e:
            print(f"Twitter authentication failed: {e}")
            return False

    def get_liked_tweets(self, user_id: str = None, limit: int = 100) -> List[dict]:
        """Get liked tweets from Twitter API v2."""
        if not self.is_authenticated:
            print("Not authenticated. Returning placeholder data.")
            return self._get_placeholder_tweets(limit, "liked")

        try:
            headers = {"Authorization": f"Bearer {self.config.twitter_bearer_token}"}
            params = {
                "max_results": min(limit, 100),
                "tweet.fields": "created_at,author_id,public_metrics,text,entities",
                "expansions": "author_id",
                "user.fields": "username,name"
            }

            if user_id:
                url = f"{self.api_base}/users/{user_id}/liked_tweets"
            else:
                # First get user ID
                me_response = requests.get(f"{self.api_base}/users/me", headers=headers)
                if me_response.status_code != 200:
                    raise Exception("Failed to get user ID")
                user_id = me_response.json()["data"]["id"]
                url = f"{self.api_base}/users/{user_id}/liked_tweets"

            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                return response.json().get("data", [])
            else:
                print(f"API Error: {response.status_code}")
                return []
        except Exception as e:
            print(f"Error fetching liked tweets: {e}")
            return []

    def get_bookmarked_tweets(self, limit: int = 100) -> List[dict]:
        """Get bookmarked tweets from Twitter API v2."""
        if not self.is_authenticated:
            print("Not authenticated. Returning placeholder data.")
            return self._get_placeholder_tweets(limit, "bookmarked")

        try:
            headers = {"Authorization": f"Bearer {self.config.twitter_bearer_token}"}
            params = {
                "max_results": min(limit, 100),
                "tweet.fields": "created_at,author_id,public_metrics,text,entities",
                "expansions": "author_id",
                "user.fields": "username,name"
            }

            response = requests.get(f"{self.api_base}/users/me/bookmarks", headers=headers, params=params)
            if response.status_code == 200:
                return response.json().get("data", [])
            else:
                print(f"API Error: {response.status_code}")
                return []
        except Exception as e:
            print(f"Error fetching bookmarked tweets: {e}")
            return []

    def get_liked_posts(self, limit: int = 100) -> List[TwitterPost]:
        """Get liked posts converted to TwitterPost objects."""
        tweets = self.get_liked_tweets(limit=limit)
        return self._convert_tweets_to_posts(tweets)

    def get_bookmarked_posts(self, limit: int = 100) -> List[TwitterPost]:
        """Get bookmarked posts converted to TwitterPost objects."""
        tweets = self.get_bookmarked_tweets(limit=limit)
        return self._convert_tweets_to_posts(tweets)

    def _convert_tweets_to_posts(self, tweets: List[dict]) -> List[TwitterPost]:
        """Convert API tweet data to TwitterPost objects."""
        posts = []
        for tweet in tweets:
            try:
                created_at = None
                if tweet.get("created_at"):
                    created_at = datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00"))

                media_urls = []
                if tweet.get("entities") and tweet["entities"].get("media"):
                    media_urls = [m["media_url_https"] for m in tweet["entities"]["media"]]

                public_metrics = tweet.get("public_metrics", {})
                post = TwitterPost(
                    id=tweet["id"],
                    platform="twitter",
                    author=tweet.get("author_id", "Unknown"),
                    author_url=f"https://twitter.com/i/user/{tweet.get('author_id')}",
                    content=tweet.get("text", ""),
                    created_at=created_at,
                    url=f"https://twitter.com/i/web/status/{tweet['id']}",
                    media_urls=media_urls,
                    likes_count=public_metrics.get("like_count", 0),
                    reposts_count=public_metrics.get("retweet_count", 0),
                    comments_count=public_metrics.get("reply_count", 0)
                )
                posts.append(post)
            except Exception as e:
                print(f"Error converting tweet: {e}")
                continue
        return posts

    def _get_placeholder_tweets(self, count: int, post_type: str) -> List[dict]:
        """Generate placeholder tweets for testing without API access."""
        placeholders = []
        for i in range(min(count, 3)):
            placeholders.append({
                "id": f"placeholder_{post_type}_{i}",
                "text": f"This is a placeholder {post_type} tweet #{i+1}. "
                       f"Please configure your Twitter API credentials to fetch real data.",
                "created_at": datetime.now().isoformat(),
                "author_id": "placeholder_user",
                "public_metrics": {
                    "like_count": 10 * (i + 1),
                    "retweet_count": 5 * (i + 1),
                    "reply_count": 2 * (i + 1)
                },
                "entities": {}
            })
        return placeholders
