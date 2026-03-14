"""Main entry point for social platform export tool."""

import argparse
import sys
from pathlib import Path

from .config import config
from .platforms import TwitterPlatform, WeiboPlatform, ZhihuPlatform
from .exporters import MarkdownExporter, ObsidianExporter, NotionExporter
from .database import DatabaseManager


def export_platform(platform_name: str, post_type: str, limit: int, output_file: str,
                    format: str = "markdown", use_db: bool = True,
                    incremental: bool = False, collection_id: str = None):
    """Export posts from a specific platform."""
    # Initialize platform
    platform = None
    if platform_name == "twitter":
        platform = TwitterPlatform(config)
    elif platform_name == "weibo":
        platform = WeiboPlatform(config)
    elif platform_name == "zhihu":
        platform = ZhihuPlatform(config)
    else:
        print(f"Unknown platform: {platform_name}")
        print("Supported platforms: twitter, weibo, zhihu")
        return False

    # Authenticate
    print(f"Authenticating with {platform_name}...")
    if not platform.authenticate():
        print(f"Warning: Authentication with {platform_name} failed. Using placeholder data.")

    # Fetch posts
    print(f"Fetching {post_type} posts from {platform_name} (limit: {limit})...")
    if post_type == "likes":
        posts = platform.get_liked_posts(limit)
    elif post_type == "bookmarks":
        # Support collection_id for Zhihu
        if platform_name == "zhihu" and collection_id:
            posts = platform.get_bookmarked_posts(limit, collection_id)
            print(f"  Using Zhihu collection ID: {collection_id}")
        else:
            posts = platform.get_bookmarked_posts(limit)
    elif post_type == "all":
        posts = platform.get_all_posts(limit)
    else:
        print(f"Unknown post type: {post_type}")
        print("Supported post types: likes, bookmarks, all")
        return False

    if not posts:
        print(f"No posts found or error fetching from {platform_name}")
        return False

    print(f"Successfully fetched {len(posts)} posts")

    # Database operations
    db = None
    posts_to_export = posts

    if use_db:
        try:
            db = DatabaseManager()

            # Get database statistics
            stats = db.get_statistics()
            print(f"Database stats: {stats['total_posts']} total posts")

            # Incremental export - only export new posts
            if incremental:
                new_posts = db.get_new_posts(posts)
                if new_posts:
                    print(f"Incremental mode: {len(new_posts)} new posts, {len(posts) - len(new_posts)} already in database")
                    posts_to_export = new_posts
                else:
                    print("Incremental mode: No new posts to export")
                    db.close()
                    return True

            # Save posts to database
            new_count = db.save_posts(posts, post_type)
            print(f"Database: {new_count} new posts added")

        except Exception as e:
            print(f"Warning: Database operation failed: {e}")
            use_db = False

    # Export to specified format
    if posts_to_export:
        print(f"Exporting {len(posts_to_export)} posts to {output_file} ({format} format)...")

        if format == "markdown":
            exporter = MarkdownExporter()
            exporter.export(posts_to_export, output_file)
        elif format == "obsidian":
            exporter = ObsidianExporter()
            exporter.export(posts_to_export, output_file)
        elif format == "notion":
            exporter = NotionExporter()
            exporter.export(posts_to_export, output_file)
        else:
            print(f"Unknown format: {format}")
            print("Supported formats: markdown, obsidian, notion")
            if db:
                db.close()
            return False

        # Record export history
        if db and use_db:
            post_ids = [post.id for post in posts_to_export]
            db.record_export(post_ids, platform_name, format, output_file)

        print(f"Export completed successfully: {output_file}")
    else:
        print("No posts to export")

    if db:
        db.close()

    return True


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Export likes and bookmarks from social media platforms to Markdown",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export Twitter likes to default Markdown output
  python -m src.main --platform twitter --type likes

  # Export Weibo bookmarks to Obsidian format
  python -m src.main --platform weibo --type bookmarks --format obsidian

  # Export Zhihu posts to Notion format
  python -m src.main --platform zhihu --type all --format notion --limit 50

  # Export to Obsidian with date organization
  python -m src.main --platform twitter --type likes --format obsidian --organize-by-date

  # Export Zhihu from specific collection
  python -m src.main --platform zhihu --type bookmarks --collection-id 30912982

Output Formats:
  - markdown:  Standard Markdown format
  - obsidian:  Obsidian-compatible format with YAML frontmatter and wiki-links
  - notion:    Notion-compatible format with tables and callouts

Environment Variables:
  Twitter:
    TWITTER_API_KEY
    TWITTER_API_SECRET
    TWITTER_ACCESS_TOKEN
    TWITTER_ACCESS_TOKEN_SECRET
    TWITTER_BEARER_TOKEN

  Weibo:
    WEIBO_COOKIES  (format: "key1=value1; key2=value2")

  Zhihu:
    ZHIHU_COOKIES  (format: "key1=value1; key2=value2")
        """
    )

    parser.add_argument(
        '--platform', '-p',
        choices=['twitter', 'weibo', 'zhihu'],
        help='Social media platform'
    )

    parser.add_argument(
        '--type', '-t',
        choices=['likes', 'bookmarks', 'all'],
        help='Type of posts to export'
    )

    parser.add_argument(
        '--collection-id',
        help='Specific collection ID for Zhihu (e.g., 30912982 for https://www.zhihu.com/collection/30912982)'
    )

    parser.add_argument(
        '--limit', '-l',
        type=int,
        default=100,
        help='Maximum number of posts to export (default: 100)'
    )

    parser.add_argument(
        '--output', '-o',
        help='Output file path (default: ./exports/{platform}_{type}_{format}.md)'
    )

    parser.add_argument(
        '--format', '-f',
        default='markdown',
        choices=['markdown', 'obsidian', 'notion'],
        help='Output format (default: markdown)'
    )

    parser.add_argument(
        '--organize-by-date',
        action='store_true',
        help='Organize Obsidian exports by date folders (only works with obsidian format)'
    )

    parser.add_argument(
        '--load-env',
        action='store_true',
        help='Load credentials from environment variables'
    )

    parser.add_argument(
        '--no-db',
        action='store_true',
        help='Disable database storage'
    )

    parser.add_argument(
        '--incremental',
        action='store_true',
        help='Export only new posts (incremental export)'
    )

    parser.add_argument(
        '--db-stats',
        action='store_true',
        help='Show database statistics and exit'
    )

    parser.add_argument(
        '--db-path',
        default='social_posts.db',
        help='Database file path (default: social_posts.db)'
    )

    args = parser.parse_args()

    # Show database stats and exit
    if args.db_stats:
        try:
            with DatabaseManager(args.db_path) as db:
                stats = db.get_statistics()
                print("Database Statistics:")
                print(f"  Total posts: {stats['total_posts']}")
                print(f"  Posts by platform: {stats['posts_by_platform']}")
                print(f"  New posts (24h): {stats['new_posts_24h']}")
            sys.exit(0)
        except Exception as e:
            print(f"Error accessing database: {e}")
            sys.exit(1)

    # Validate required arguments
    if not args.platform:
        parser.error("--platform is required (unless using --db-stats)")
    if not args.type:
        parser.error("--type is required (unless using --db-stats)")
    if args.db_stats:
        try:
            with DatabaseManager(args.db_path) as db:
                stats = db.get_statistics()
                print("Database Statistics:")
                print(f"  Total posts: {stats['total_posts']}")
                print(f"  Posts by platform: {stats['posts_by_platform']}")
                print(f"  New posts (24h): {stats['new_posts_24h']}")
            sys.exit(0)
        except Exception as e:
            print(f"Error accessing database: {e}")
            sys.exit(1)

    # Load environment if requested
    if args.load_env:
        config.load_from_env()

    # Set default output path
    if not args.output:
        output_dir = config.output_dir
        args.output = str(output_dir / f"{args.platform}_{args.type}_{args.format}.md")

    # Create output directory if needed
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    # Export
    success = export_platform(
        platform_name=args.platform,
        post_type=args.type,
        limit=args.limit,
        output_file=args.output,
        format=args.format,
        use_db=not args.no_db,
        incremental=args.incremental,
        collection_id=args.collection_id
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
