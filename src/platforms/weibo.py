"""Weibo platform integration."""

import requests
from typing import List
from datetime import datetime
from ..models import WeiboPost
from .base import BasePlatform


class WeiboPlatform(BasePlatform):
    """Weibo platform implementation."""

    def __init__(self, config=None):
        """Initialize Weibo platform."""
        super().__init__(config)
        self.platform_name = "weibo"
        self.base_url = "https://weibo.com"
        self.api_url = "https://weibo.com/ajax"
        self.session = requests.Session()

    def authenticate(self) -> bool:
        """Authenticate with Weibo using cookies."""
        if not self.config or not self.config.weibo_cookies:
            print("Warning: Weibo cookies not configured. Using placeholder mode.")
            return False

        try:
            # Set cookies from string (format: "key1=value1; key2=value2")
            cookies = {}
            if self.config.weibo_cookies:
                for item in self.config.weibo_cookies.split(";"):
                    key, value = item.strip().split("=", 1)
                    cookies[key] = value

            self.session.cookies.update(cookies)

            # Test authentication
            response = self.session.get(f"{self.base_url}/")
            self.is_authenticated = response.status_code == 200
            return self.is_authenticated
        except Exception as e:
            print(f"Weibo authentication failed: {e}")
            return False

    def get_liked_posts(self, limit: int = 100) -> List[WeiboPost]:
        """Get liked posts from Weibo."""
        if not self.is_authenticated:
            print("Not authenticated. Returning placeholder data.")
            return self._get_placeholder_posts(limit, "liked")

        try:
            posts = []
            page = 1

            while len(posts) < limit:
                response = self.session.get(
                    f"{self.api_url}/likes/all",
                    params={"page": page}
                )

                if response.status_code != 200:
                    break

                data = response.json()
                if not data.get("data"):
                    break

                posts.extend(self._parse_weibo_posts(data["data"]))
                page += 1

                if len(data["data"]) < 20:  # Assume 20 per page
                    break

            return posts[:limit]
        except Exception as e:
            print(f"Error fetching Weibo liked posts: {e}")
            return []

    def get_bookmarked_posts(self, limit: int = 100) -> List[WeiboPost]:
        """Get bookmarked (favorited) posts from Weibo."""
        if not self.is_authenticated:
            print("Not authenticated. Returning placeholder data.")
            return self._get_placeholder_posts(limit, "bookmarked")

        try:
            posts = []
            page = 1

            while len(posts) < limit:
                response = self.session.get(
                    f"{self.api_url}/favorites/all",
                    params={"page": page}
                )

                if response.status_code != 200:
                    break

                data = response.json()
                if not data.get("data"):
                    break

                posts.extend(self._parse_weibo_posts(data["data"]))
                page += 1

                if len(data["data"]) < 20:
                    break

            return posts[:limit]
        except Exception as e:
            print(f"Error fetching Weibo bookmarked posts: {e}")
            return []

    def _parse_weibo_posts(self, posts_data: List[dict]) -> List[WeiboPost]:
        """Parse Weibo API data to WeiboPost objects."""
        posts = []
        for post_data in posts_data:
            try:
                if post_data.get("retweeted_status"):
                    # Skip retweets for now, or handle them differently
                    continue

                created_at = None
                if post_data.get("created_at"):
                    try:
                        created_at = datetime.fromisoformat(post_data["created_at"])
                    except:
                        pass

                media_urls = []
                if post_data.get("pics"):
                    media_urls = [pic["large"]["url"] for pic in post_data["pics"]]

                post = WeiboPost(
                    id=str(post_data["id"]),
                    platform="weibo",
                    author=post_data.get("user", {}).get("screen_name", "Unknown"),
                    author_url=f"https://weibo.com/u/{post_data.get('user', {}).get('id', '')}",
                    content=post_data.get("text_raw", ""),
                    created_at=created_at,
                    url=f"https://weibo.com/{post_data.get('user', {}).get('id')}/{post_data['id']}",
                    media_urls=media_urls,
                    likes_count=post_data.get("attitudes_count", 0),
                    reposts_count=post_data.get("reposts_count", 0),
                    comments_count=post_data.get("comments_count", 0),
                    user_id=post_data.get("user", {}).get("id")
                )
                posts.append(post)
            except Exception as e:
                print(f"Error parsing Weibo post: {e}")
                continue
        return posts

    def _get_placeholder_posts(self, count: int, post_type: str) -> List[WeiboPost]:
        """Generate placeholder posts for testing."""
        posts = []
        for i in range(min(count, 3)):
            post = WeiboPost(
                id=f"placeholder_{post_type}_{i}",
                platform="weibo",
                author="Placeholder User",
                author_url=f"https://weibo.com/u/placeholder",
                content=f"这是一条占位{post_type}微博 #{i+1}。\n请配置您的微博凭证以获取真实数据。",
                created_at=datetime.now(),
                url=f"https://weibo.com/u/placeholder/{i}",
                media_urls=[],
                likes_count=10 * (i + 1),
                reposts_count=5 * (i + 1),
                comments_count=2 * (i + 1)
            )
            posts.append(post)
        return posts
