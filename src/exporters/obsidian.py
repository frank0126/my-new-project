"""Obsidian format exporter for social media posts."""

from typing import List
from pathlib import Path
from datetime import datetime
import re
from ..models import SocialPost


class ObsidianExporter:
    """Export social media posts to Obsidian-compatible Markdown format."""

    def __init__(self):
        """Initialize Obsidian exporter."""
        self.platform_emoji = {
            "twitter": "🐦",
            "weibo": "🐱",
            "zhihu": "🔵"
        }

    def export(self, posts: List[SocialPost], output_path: str, organize_by_date: bool = False):
        """Export posts to Obsidian format."""
        output_file = Path(output_path)

        if organize_by_date:
            # Organize by date folders
            base_dir = output_file.parent
            for post in posts:
                if post.created_at:
                    date_folder = post.created_at.strftime("%Y/%m/%d")
                    date_dir = base_dir / date_folder
                    date_dir.mkdir(parents=True, exist_ok=True)
                    post_file = date_dir / f"{post.platform}_{post.id}.md"
                    self._export_single_post(post, str(post_file))
            print(f"Exported {len(posts)} posts to {output_path} (organized by date)")
        else:
            # Single file export
            output_file.parent.mkdir(parents=True, exist_ok=True)
            content = self._generate_markdown(posts)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Exported {len(posts)} posts to {output_path}")

    def _export_single_post(self, post: SocialPost, output_path: str):
        """Export single post to separate file."""
        content = self._generate_single_post_markdown(post)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def _generate_markdown(self, posts: List[SocialPost]) -> str:
        """Generate Markdown content from posts."""
        sorted_posts = sorted(posts, key=lambda p: p.created_at or datetime.min, reverse=True)

        lines = []
        lines.append("---\n")
        lines.append("title: 社交媒体内容导出\n")
        lines.append(f"export_date: {datetime.now().strftime('%Y-%m-%d')}\n")
        lines.append(f"total_posts: {len(sorted_posts)}\n")
        lines.append("tags: [social-media/export]\n")
        lines.append("---\n\n")

        lines.append("# 社交媒体内容导出\n\n")

        for i, post in enumerate(sorted_posts, 1):
            lines.append(f"## {i}. [{self.platform_emoji.get(post.platform, '📱')} {post.platform.title()}]\n\n")
            lines.extend(self._format_post_content(post))
            lines.append("\n---\n\n")

        return "".join(lines)

    def _generate_single_post_markdown(self, post: SocialPost) -> str:
        """Generate Markdown for a single post."""
        lines = []

        # YAML Frontmatter
        lines.append("---\n")
        lines.append(f"title: {post.platform.title()} Post\n")
        lines.append(f"platform: {post.platform}\n")
        lines.append(f"post_id: {post.id}\n")
        lines.append(f"author: {post.author}\n")

        if post.created_at:
            lines.append(f"date: {post.created_at.strftime('%Y-%m-%d')}\n")
            lines.append(f"time: {post.created_at.strftime('%H:%M:%S')}\n")

        lines.append(f"original_url: {post.url}\n")
        lines.append(f"likes: {post.likes_count}\n")
        lines.append(f"comments: {post.comments_count}\n")
        lines.append(f"shares: {post.reposts_count}\n")

        # Generate tags
        tags = self._generate_tags(post)
        lines.append(f"tags: {self._format_tags(tags)}\n")
        lines.append("---\n\n")

        # Content
        lines.extend(self._format_post_content(post))

        return "".join(lines)

    def _format_post_content(self, post: SocialPost) -> List[str]:
        """Format post content."""
        lines = []

        # Metadata section
        lines.append("### 📋 元数据\n\n")
        lines.append(f"- **平台:** {self.platform_emoji.get(post.platform, '📱')} [[{post.platform.title()}]]\n")
        lines.append(f"- **作者:** [[{post.author}]]\n")

        if post.author_url:
            lines.append(f"- **作者链接:** [{post.author_url}]({post.author_url})\n")

        if post.created_at:
            lines.append(f"- **时间:** {post.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n")
            lines.append(f"- **日期链接:** [[{post.created_at.strftime('%Y-%m-%d')}]]\n")

        lines.append(f"- **互动:** 👍 {post.likes_count} | 💬 {post.comments_count} | 🔄 {post.reposts_count}\n")
        lines.append(f"- **原始链接:** [{post.url}]({post.url})\n\n")

        # Content section
        lines.append("### 📝 内容\n\n")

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
        """Format Twitter post for Obsidian."""
        lines = []
        content = self._clean_text(post.content)
        lines.append(f"{content}\n\n")

        # Convert hashtags to Obsidian tags
        hashtags = re.findall(r'#(\w+)', post.content)
        if hashtags:
            lines.append("**标签:** ")
            tag_links = [f"[[#{tag}]]" for tag in hashtags]
            lines.append(" ".join(tag_links) + "\n\n")

        # Media
        if post.media_urls:
            lines.append("### 🖼️ 媒体\n\n")
            for i, media_url in enumerate(post.media_urls):
                lines.append(f"![{i+1}]({media_url})\n")
            lines.append("\n")

        return lines

    def _format_weibo_post(self, post: SocialPost) -> List[str]:
        """Format Weibo post for Obsidian."""
        lines = []
        content = self._clean_html(post.content)
        lines.append(f"{content}\n\n")

        # Extract topics
        topics = re.findall(r'#([^#]+)#', post.content)
        if topics:
            lines.append("**话题:** ")
            topic_links = [f"[[#{topic}]]" for topic in topics]
            lines.append(" ".join(topic_links) + "\n\n")

        # Media
        if post.media_urls:
            lines.append("### 🖼️ 图片\n\n")
            for i, media_url in enumerate(post.media_urls):
                lines.append(f"![图片{i+1}]({media_url})\n")
            lines.append("\n")

        return lines

    def _format_zhihu_post(self, post: SocialPost) -> List[str]:
        """Format Zhihu post for Obsidian."""
        lines = []

        from ..models import ZhihuPost
        if isinstance(post, ZhihuPost):
            if post.question_title:
                lines.append(f"### 📚 问题: [[{post.question_title}]]\n\n")
                if post.question_url:
                    lines.append(f"**问题链接:** [{post.question_url}]({post.question_url})\n\n")

            post_type_text = "回答" if post.post_type == "answer" else "文章"
            lines.append(f"### {post_type_text}\n\n")

            content = self._clean_html(post.content)
            if len(content) > 2000:
                content = content[:2000] + "\n\n... (内容已截断，请[[访问原文|{post.url}]]查看完整内容) ..."
            lines.append(f"{content}\n\n")

            # Related topics
            lines.append("**相关链接:**\n")
            lines.append(f"- [[知乎]]\n")
            if post.question_title:
                lines.append(f"- [[{post.question_title}]]\n")
            lines.append("\n")

        return lines

    def _format_generic_post(self, post: SocialPost) -> List[str]:
        """Format generic post."""
        lines = []
        content = self._clean_text(post.content)
        lines.append(f"{content}\n\n")

        if post.media_urls:
            lines.append("### 🖼️ 媒体\n\n")
            for i, media_url in enumerate(post.media_urls):
                lines.append(f"![{i+1}]({media_url})\n")
            lines.append("\n")

        return lines

    def _generate_tags(self, post: SocialPost) -> List[str]:
        """Generate tags for the post."""
        tags = [
            f"social-media/{post.platform}",
            f"export/{post.platform}",
            post.platform
        ]

        if post.platform == "twitter":
            tags.extend(["twitter/likes", "social-media"])
        elif post.platform == "weibo":
            tags.extend(["weibo/favorites", "social-media"])
        elif post.platform == "zhihu":
            tags.extend(["zhihu/likes", "social-media"])

        # Date tag
        if post.created_at:
            tags.append(post.created_at.strftime("%Y/%m"))

        return tags

    def _format_tags(self, tags: List[str]) -> str:
        """Format tags for YAML frontmatter."""
        return "[" + ", ".join([f'"{tag}"' for tag in tags]) + "]"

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
