"""Data models for social platform content."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass(kw_only=True)
class SocialPost:
    """Base class for social media posts."""
    id: str
    platform: str
    author: str
    author_url: Optional[str] = None
    content: str = ""
    created_at: Optional[datetime] = None
    url: Optional[str] = None
    media_urls: List[str] = field(default_factory=list)
    likes_count: int = 0
    reposts_count: int = 0
    comments_count: int = 0


@dataclass(kw_only=True)
class TwitterPost(SocialPost):
    """Twitter post model."""
    platform: str = "twitter"
    retweeted_post: Optional['TwitterPost'] = None
    quoted_post: Optional['TwitterPost'] = None


@dataclass(kw_only=True)
class WeiboPost(SocialPost):
    """Weibo post model."""
    platform: str = "weibo"
    reposted_post: Optional['WeiboPost'] = None
    user_id: Optional[str] = None


@dataclass(kw_only=True)
class ZhihuPost(SocialPost):
    """Zhihu post model."""
    platform: str = "zhihu"
    post_type: str = "answer"  # answer, article, question
    question_title: Optional[str] = None
    question_url: Optional[str] = None
    author_id: Optional[str] = None
