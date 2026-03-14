"""Notion format exporter for social media posts."""

from typing import List
from pathlib import Path
from datetime import datetime
import re
from ..models import SocialPost


class NotionExporter:
    """Export social media posts to Notion-compatible Markdown format."""

    def __init__(self):
        """Initialize Notion exporter."""
        self.platform_emoji = {
            "twitter": "🐦",
            "weibo": "🐱",
            "zhihu": "🔵"
        }

    def export(self, posts: List[SocialPost], output_path: str):
        """Export posts to Notion format."""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        content = self._generate_markdown(posts)

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"Exported {len(posts)} posts to {output_path} (Notion format)")

    def _generate_markdown(self, posts: List[SocialPost]) -> str:
        """Generate Markdown content from posts."""
        sorted_posts = sorted(posts, key=lambda p: p.created_at or datetime.min, reverse=True)

        lines = []

        # Title
        lines.append("# 社交媒体内容导出\n\n")

        # Table of contents style header
        lines.append("| | | |\n")
        lines.append("|---|---|---|\n")
        lines.append(f"| **导出时间** | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | |\n")
        lines.append(f"| **总条数** | {len(sorted_posts)} | |\n")
        lines.append(f"| **平台** | {', '.join(set([p.platform for p in posts]))} | |\n\n")

        # Separator
        lines.append("---\n\n")

        for i, post in enumerate(sorted_posts, 1):
            lines.append(f"## {i}. {self.platform_emoji.get(post.platform, '📱')} {post.platform.title()}\n\n")
            lines.extend(self._format_post_content(post))
            lines.append("\n---\n\n")

        return "".join(lines)

    def _format_post_content(self, post: SocialPost) -> List[str]:
        """Format post content for Notion."""
        lines = []

        # Properties table (Notion database style)
        lines.append("| 属性 | 值 |\n")
        lines.append("|------|-----|\n")
        lines.append(f"| **平台** | {self.platform_emoji.get(post.platform, '📱')} {post.platform.title()} |\n")
        lines.append(f"| **作者** | {post.author} |\n")

        if post.author_url:
            lines.append(f"| **作者链接** | [{post.author_url}]({post.author_url}) |\n")

        if post.created_at:
            lines.append(f"| **时间** | {post.created_at.strftime('%Y-%m-%d %H:%M:%S')} |\n")

        lines.append(f"| **互动** | 👍 {post.likes_count} | 💬 {post.comments_count} | 🔄 {post.reposts_count} |\n")
        lines.append(f"| **原始链接** | [{post.url}]({post.url}) |\n\n")

        # Content section
        lines.append("### 内容\n\n")

        if post.platform == "twitter":
            lines.extend(self._format_twitter_post(post))
        elif post.platform == "weibo":
            lines.extend(self._format_weibo_post(post))
        elif post.platform == "zhihu":
            lines.extend(self._format_zhihu_post(post))
        else:
            lines.extend(self._format_generic_post(post))

        return lines

    def _format_twitter_post(self, post: SocialPost) -> List[str]:
        """Format Twitter post for Notion."""
        lines = []

        # Quote block for content
        content = self._clean_text(post.content)
        lines.append(f"> {content}\n\n")

        # Hashtags
        hashtags = re.findall(r'#(\w+)', post.content)
        if hashtags:
            lines.append("**标签:** ")
            tags = [f"`#{tag}`" for tag in hashtags]
            lines.append(" " + " ".join(tags) + "\n\n")

        # Media
        if post.media_urls:
            lines.append("**媒体附件:**\n\n")
            for i, media_url in enumerate(post.media_urls):
                lines.append(f"- ![{i+1}]({media_url})\n")
            lines.append("\n")

        # Callout for additional info
        lines.append(f"> ℹ️ **来源:** Twitter | **作者:** @{post.author}\n\n")

        return lines

    def _format_weibo_post(self, post: SocialPost) -> List[str]:
        """Format Weibo post for Notion."""
        lines = []

        content = self._clean_html(post.content)
        lines.append(f"{content}\n\n")

        # Topics
        topics = re.findall(r'#([^#]+)#', post.content)
        if topics:
            lines.append("**话题:** ")
            topic_tags = [f"`#{topic}`" for topic in topics]
            lines.append(" " + " ".join(topic_tags) + "\n\n")

        # Media
        if post.media_urls:
            lines.append("**图片附件:**\n\n")
            for i, media_url in enumerate(post.media_urls):
                lines.append(f"- ![{i+1}]({media_url})\n")
            lines.append("\n")

        # Info callout
        lines.append(f"> ℹ️ **来源:** 微博 | **作者:** {post.author}\n\n")

        return lines

    def _format_zhihu_post(self, post: SocialPost) -> List[str]:
        """Format Zhihu post for Notion."""
        lines = []

        from ..models import ZhihuPost
        if isinstance(post, ZhihuPost):
            if post.question_title:
                lines.append(f"### 📚 问题\n\n")
                lines.append(f"**{post.question_title}**\n\n")
                if post.question_url:
                    lines.append(f"> 🔗 [查看原问题]({post.question_url})\n\n")

            post_type_text = "回答" if post.post_type == "answer" else "文章"
            lines.append(f"### {post_type_text}内容\n\n")

            content = self._clean_html(post.content)

            # Use callout for content
            lines.append(f"> 💡 {post_type_text}\n")
            lines.append(f">\n")
            lines.append(f"> {content}\n")
            lines.append(f">\n\n")

            # Content limit notice
            if len(content) > 1500:
                lines.append(f"> ℹ️ 内容已截断，[点击查看完整内容]({post.url})\n\n")

            # Footer
            lines.append(f"---\n")
            lines.append(f"*来源: 知乎 | 类型: {post_type_text} | 作者: {post.author}*\n\n")

        return lines

    def _format_generic_post(self, post: SocialPost) -> List[str]:
        """Format generic post."""
        lines = []

        content = self._clean_text(post.content)
        lines.append(f"> {content}\n\n")

        if post.media_urls:
            lines.append("**媒体附件:**\n\n")
            for i, media_url in enumerate(post.media_urls):
                lines.append(f"- ![{i+1}]({media_url})\n")
            lines.append("\n")

        lines.append(f"> ℹ️ **来源:** {post.platform}\n\n")

        return lines

    def _clean_text(self, text: str) -> str:
        """Clean plain text."""
        if not text:
            return ""
        return text.strip()

    def _clean_html(self, html_content: str) -> str:
        """Clean HTML content."""
        if not html_content:
            return ""

        import re
        text = re.sub(r'<[^>]+>', '', html_content)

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

        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        return text
