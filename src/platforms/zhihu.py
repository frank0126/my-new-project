"""Zhihu platform integration."""

import requests
from typing import List
from datetime import datetime
from ..models import ZhihuPost
from .base import BasePlatform


class ZhihuPlatform(BasePlatform):
    """Zhihu platform implementation."""

    def __init__(self, config=None):
        """Initialize Zhihu platform."""
        super().__init__(config)
        self.platform_name = "zhihu"
        self.base_url = "https://www.zhihu.com"
        self.api_url = "https://www.zhihu.com/api/v4"
        self.session = requests.Session()

    def authenticate(self) -> bool:
        """Authenticate with Zhihu using cookies."""
        if not self.config or not self.config.zhihu_cookies:
            print("Warning: Zhihu cookies not configured. Using placeholder mode.")
            return False

        try:
            # Set cookies from string
            cookies = {}
            if self.config.zhihu_cookies:
                for item in self.config.zhihu_cookies.split(";"):
                    key, value = item.strip().split("=", 1)
                    cookies[key] = value

            self.session.cookies.update(cookies)

            # Test authentication
            response = self.session.get(f"{self.base_url}/")
            self.is_authenticated = response.status_code == 200
            return self.is_authenticated
        except Exception as e:
            print(f"Zhihu authentication failed: {e}")
            return False

    def get_liked_posts(self, limit: int = 100) -> List[ZhihuPost]:
        """Get liked (upvoted) posts from Zhihu."""
        if not self.is_authenticated:
            print("Not authenticated. Returning placeholder data.")
            return self._get_placeholder_posts(limit, "liked")

        try:
            posts = []
            offset = 0
            per_page = 20

            while len(posts) < limit:
                response = self.session.get(
                    f"{self.api_url}/me/likes",
                    params={"offset": offset, "limit": per_page}
                )

                if response.status_code != 200:
                    break

                data = response.json()
                if not data.get("data"):
                    break

                posts.extend(self._parse_zhihu_posts(data["data"]))
                offset += per_page

                if len(data["data"]) < per_page:
                    break

            return posts[:limit]
        except Exception as e:
            print(f"Error fetching Zhihu liked posts: {e}")
            return []

    def get_bookmarked_posts(self, limit: int = 100, collection_id: str = None) -> List[ZhihuPost]:
        """Get bookmarked (collected) posts from Zhihu.

        Args:
            limit: Maximum number of posts to fetch
            collection_id: Specific collection ID to fetch. If None, fetches all collections.
                          Example: "30912982" for https://www.zhihu.com/collection/30912982
        """
        if not self.is_authenticated:
            print("Not authenticated. Returning placeholder data.")
            return self._get_placeholder_posts(limit, "bookmarked")

        try:
            posts = []
            offset = 0
            per_page = 20

            # If collection_id is provided, fetch from specific collection
            if collection_id:
                return self._get_collection_posts(collection_id, limit)

            # Otherwise, fetch from all collections (legacy behavior)
            while len(posts) < limit:
                response = self.session.get(
                    f"{self.api_url}/me/collections",
                    params={"offset": offset, "limit": per_page}
                )

                if response.status_code != 200:
                    break

                data = response.json()
                if not data.get("data"):
                    break

                posts.extend(self._parse_zhihu_posts(data["data"]))
                offset += per_page

                if len(data["data"]) < per_page:
                    break

            return posts[:limit]
        except Exception as e:
            print(f"Error fetching Zhihu bookmarked posts: {e}")
            return []

    def _get_collection_posts(self, collection_id: str, limit: int = 100) -> List[ZhihuPost]:
        """Get posts from a specific collection.

        Args:
            collection_id: Collection ID (e.g., "30912982")
            limit: Maximum number of posts to fetch

        API: https://www.zhihu.com/api/v4/collections/{id}/items
        """
        posts = []
        offset = 0
        per_page = 20

        while len(posts) < limit:
            response = self.session.get(
                f"{self.base_url}/api/v4/collections/{collection_id}/items",
                params={"limit": per_page, "offset": offset}
            )

            if response.status_code != 200:
                print(f"API Error: {response.status_code} - {response.text[:200]}")
                break

            data = response.json()
            if not data.get("data"):
                break

            posts.extend(self._parse_collection_contents(data["data"]))
            offset += per_page

            if len(data["data"]) < per_page:
                break

        return posts[:limit]

    def _parse_collection_contents(self, contents: List[dict]) -> List[ZhihuPost]:
        """Parse collection content data to ZhihuPost objects.

        Response format from /api/v4/collections/{id}/items:
        {
            "data": [
                {
                    "type": "answer" | "article" | ...,
                    "created": 1234567890,
                    "content": {
                        "id": "...",
                        "type": "answer" | "article",
                        ...
                    }
                },
                ...
            ]
        }
        """
        posts = []
        for item in contents:
            try:
                content_type = item.get("type", "")
                content = item.get("content", {})

                # Extract based on content type
                if content_type == "answer":
                    answer = content
                    question = answer.get("question", {})
                    text_content = answer.get("content", "")
                    question_title = question.get("title", "")
                    url = f"https://www.zhihu.com/question/{question.get('id')}/answer/{answer.get('id')}"
                    created_at = self._parse_zhihu_time(item.get("created"))
                    post_id = str(answer.get("id", ""))
                    likes_count = answer.get("voteup_count", 0)
                    comments_count = answer.get("comment_count", 0)
                elif content_type == "article":
                    text_content = content.get("content", "")
                    question_title = content.get("title", "")
                    url = f"https://www.zhihu.com/p/{content.get('id')}"
                    created_at = self._parse_zhihu_time(item.get("created"))
                    post_id = str(content.get("id", ""))
                    likes_count = content.get("voteup_count", 0)
                    comments_count = content.get("comment_count", 0)
                else:
                    print(f"Unknown content type: {content_type}")
                    continue

                author = content.get("author", {})
                author_name = author.get("name", "Unknown")
                author_url = f"https://www.zhihu.com/people/{author.get('id', '')}"

                post = ZhihuPost(
                    id=post_id,
                    platform="zhihu",
                    author=author_name,
                    author_url=author_url,
                    content=text_content,
                    created_at=created_at,
                    url=url,
                    media_urls=[],
                    likes_count=likes_count,
                    reposts_count=0,
                    comments_count=comments_count,
                    post_type=content_type,
                    question_title=question_title,
                    question_url=url,
                    author_id=author.get("id")
                )
                posts.append(post)
            except Exception as e:
                print(f"Error parsing collection content: {e}")
                continue
        return posts

    def _parse_zhihu_posts(self, posts_data: List[dict]) -> List[ZhihuPost]:
        """Parse Zhihu API data to ZhihuPost objects."""
        posts = []
        for post_data in posts_data:
            try:
                # Determine post type and extract data
                post_type = post_data.get("type", "answer")
                content = ""
                question_title = ""
                question_url = ""
                url = ""
                created_at = None

                if post_type == "answer":
                    answer = post_data
                    question = answer.get("question", {})
                    content = answer.get("content", "")
                    question_title = question.get("title", "")
                    question_url = question.get("url", "")
                    url = f"https://www.zhihu.com/question/{question.get('id')}/answer/{answer.get('id')}"
                    created_at = self._parse_zhihu_time(answer.get("created_time"))
                elif post_type == "article":
                    content = post_data.get("content", "")
                    url = f"https://www.zhihu.com/p/{post_data.get('id')}"
                    created_at = self._parse_zhihu_time(post_data.get("created"))
                else:
                    continue

                author = post_data.get("author", {}).get("name", "Unknown")
                author_url = f"https://www.zhihu.com/people/{post_data.get('author', {}).get('id', '')}"

                post = ZhihuPost(
                    id=str(post_data.get("id", "")),
                    platform="zhihu",
                    author=author,
                    author_url=author_url,
                    content=content,
                    created_at=created_at,
                    url=url,
                    media_urls=[],
                    likes_count=post_data.get("voteup_count", 0),
                    reposts_count=0,
                    comments_count=post_data.get("comment_count", 0),
                    post_type=post_type,
                    question_title=question_title,
                    question_url=question_url,
                    author_id=post_data.get("author", {}).get("id")
                )
                posts.append(post)
            except Exception as e:
                print(f"Error parsing Zhihu post: {e}")
                continue
        return posts

    def _parse_zhihu_time(self, timestamp: int) -> datetime:
        """Parse Zhihu timestamp to datetime."""
        if timestamp:
            return datetime.fromtimestamp(timestamp)
        return None

    def _get_placeholder_posts(self, count: int, post_type: str) -> List[ZhihuPost]:
        """Generate placeholder posts for testing."""
        posts = []
        for i in range(min(count, 3)):
            post = ZhihuPost(
                id=f"placeholder_{post_type}_{i}",
                platform="zhihu",
                author="知乎用户",
                author_url=f"https://www.zhihu.com/people/placeholder",
                content=f"这是一条占位{post_type}内容 #{i+1}。\n\n"
                       f"详细内容...请配置您的知乎凭证以获取真实数据。",
                created_at=datetime.now(),
                url=f"https://www.zhihu.com/question/{1000+i}/answer/{i}",
                media_urls=[],
                likes_count=10 * (i + 1),
                reposts_count=0,
                comments_count=2 * (i + 1),
                post_type="answer" if i % 2 == 0 else "article",
                question_title=f"占位问题 {i+1}",
                question_url=f"https://www.zhihu.com/question/{1000+i}"
            )
            posts.append(post)
        return posts
