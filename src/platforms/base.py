"""Base class for social platforms."""

from abc import ABC, abstractmethod
from typing import List, Optional
from ..models import SocialPost


class BasePlatform(ABC):
    """Abstract base class for social platform integrations."""

    def __init__(self, config=None):
        """Initialize platform with configuration."""
        self.config = config
        self.platform_name: str = ""
        self.is_authenticated: bool = False

    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the platform."""
        pass

    @abstractmethod
    def get_liked_posts(self, limit: int = 100) -> List[SocialPost]:
        """Get posts that the user has liked."""
        pass

    @abstractmethod
    def get_bookmarked_posts(self, limit: int = 100) -> List[SocialPost]:
        """Get posts that the user has bookmarked/favorited."""
        pass

    def get_all_posts(self, limit: int = 100) -> List[SocialPost]:
        """Get all posts (both liked and bookmarked)."""
        posts = []
        posts.extend(self.get_liked_posts(limit))
        posts.extend(self.get_bookmarked_posts(limit))
        return posts

    def export_posts(self, posts: List[SocialPost], output_path: str):
        """Export posts to a file."""
        from ..exporters.markdown import MarkdownExporter
        exporter = MarkdownExporter()
        exporter.export(posts, output_path)
