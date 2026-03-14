"""Markdown exporter for social media posts."""

from typing import List
from pathlib import Path
from datetime import datetime
import re
from ..models import SocialPost


class MarkdownExporter:
    """Export social media posts to Markdown format."""

    def __init__(self):
        """Initialize exporter."""
        self.platfom_emoji = {
            "twitter": "🐦",
            "weibo": "🐱",
            "zhihu": "🔵"
        }

    def export(self, posts: List[SocialPost], output_path: str):
        """Export posts to Markdown file."""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        content = self._generate_markdown(posts)

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"Exported {len(posts)} posts to {output_path}")

    def _generate_markdown(self, posts: List[SocialPost]) -> str:
        """Generate Markdown content from posts."""
        # Sort by date (newest first)
        sorted_posts = sorted(posts, key=lambda p: p.created_at or datetime.min, reverse=True)

        lines = []
        lines.append("# 社交媒体内容导出\n")
        lines.append(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        lines.append(f"总条数: {len(sorted_posts)}\n")
        lines.append("---\n\n")

        for i, post in enumerate(sorted_posts, 1):
            lines.append(f"## {i}. [{self.platfom_emoji.get(post.platform, '📱')} {post.platform.title()}]\n")
            lines.append(f"**作者:** {post.author}\n")
            if post.author_url:
                lines.append(f"**链接:** [{post.url}]({post.url})\n")
            if post.created_at:
                lines.append(f"**时间:** {post.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n")
            lines.append(f"**互动:** 👍 {post.likes_count} | 💬 {post.comments_count} | 🔄 {post.reposts_count}\n")
            lines.append("\n")

            # Platform-specific formatting
            if post.platform == "twitter":
                lines.extend(self._format_twitter_post(post))
            elif post.platform == "weibo":
                lines.extend(self._format_weibo_post(post))
            elif post.platform == "zhihu":
                lines.extend(self._format_zhihu_post(post))
            else:
                lines.extend(self._format_generic_post(post))

            lines.append("\n---\n\n")

        return "".join(lines)

    def _format_twitter_post(self, post: SocialPost) -> List[str]:
        """Format Twitter post."""
        lines = []
        lines.append("### 内容\n")

        # Clean up Twitter content (remove t.co links, etc.)
        content = self._clean_text(post.content)
        lines.append(f"{content}\n")

        # Add media
        if post.media_urls:
            lines.append("\n### 媒体\n")
            for media_url in post.media_urls:
                lines.append(f"![媒体]({media_url})\n")

        return lines

    def _format_weibo_post(self, post: SocialPost) -> List[str]:
        """Format Weibo post."""
        lines = []
        lines.append("### 内容\n")

        # Weibo uses HTML-like formatting
        content = self._clean_html(post.content)
        lines.append(f"{content}\n")

        # Add media
        if post.media_urls:
            lines.append("\n### 图片\n")
            for media_url in post.media_urls:
                lines.append(f"![图片]({media_url})\n")

        return lines

    def _format_zhihu_post(self, post: SocialPost) -> List[str]:
        """Format Zhihu post."""
        lines = []

        from ..models import ZhihuPost
        if isinstance(post, ZhihuPost):
            if post.question_title:
                lines.append(f"### 问题: {post.question_title}\n")
                if post.question_url:
                    lines.append(f"**问题链接:** [{post.question_url}]({post.question_url})\n")
                lines.append("\n")

            post_type_text = "回答" if post.post_type == "answer" else "文章"
            lines.append(f"### {post_type_text}\n")

            # Clean HTML content
            content = self._clean_html(post.content)
            # Limit content length for readability
            if len(content) > 1000:
                content = content[:1000] + "\n\n... (内容已截断，请访问原文查看完整内容) ..."
            lines.append(f"{content}\n")

        return lines

    def _format_generic_post(self, post: SocialPost) -> List[str]:
        """Format generic post."""
        lines = []
        lines.append("### 内容\n")

        content = self._clean_text(post.content)
        lines.append(f"{content}\n")

        # Add media
        if post.media_urls:
            lines.append("\n### 媒体\n")
            for media_url in post.media_urls:
                lines.append(f"![媒体]({media_url})\n")

        return lines

    def _clean_text(self, text: str) -> str:
        """Clean plain text."""
        if not text:
            return ""
        return text.strip()

    def _clean_html(self, html_content: str) -> str:
        """Clean HTML content to Markdown-friendly text."""
        if not html_content:
            return ""

        # Remove HTML tags and convert to plain text
        # This is a simple implementation; for production use a proper HTML parser
        import re

        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', html_content)

        # Replace HTML entities
        html_entities = {
            '&nbsp;': ' ',
            '&lt;': '<',
            '&gt;': '>',
            '&amp;': '&',
            '&quot;': '"',
            '&#39;': "'"
        }
        for entity, replacement in html_entities.items():
            text = text.replace(entity, replacement)

        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        return text
