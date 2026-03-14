"""Database support for storing social media posts."""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from .models import SocialPost


class DatabaseManager:
    """Manage SQLite database for social media posts."""

    def __init__(self, db_path: str = "social_posts.db"):
        """Initialize database."""
        self.db_path = Path(db_path)
        self.connection = None
        self._initialize_database()

    def _initialize_database(self):
        """Create database tables if they don't exist."""
        self.connection = sqlite3.connect(self.db_path)
        self._create_tables()

    def _create_tables(self):
        """Create necessary database tables."""
        cursor = self.connection.cursor()

        # Main posts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                platform TEXT NOT NULL,
                author TEXT NOT NULL,
                author_url TEXT,
                content TEXT,
                created_at TEXT,
                url TEXT,
                likes_count INTEGER DEFAULT 0,
                reposts_count INTEGER DEFAULT 0,
                comments_count INTEGER DEFAULT 0,
                post_type TEXT,
                first_seen_at TEXT NOT NULL,
                last_updated_at TEXT NOT NULL,
                UNIQUE(platform, id)
            )
        """)

        # Posts to export relationship
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id TEXT NOT NULL,
                platform TEXT NOT NULL,
                export_type TEXT NOT NULL,
                export_time TEXT NOT NULL,
                output_file TEXT,
                FOREIGN KEY (post_id, platform) REFERENCES posts(id, platform)
            )
        """)

        # Indexes for better performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_platform
            ON posts(platform)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_created_at
            ON posts(created_at)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_exports_platform
            ON exports(platform)
        """)

        self.connection.commit()

    def save_posts(self, posts: List[SocialPost], post_type: str = "unknown") -> int:
        """
        Save posts to database, updating existing posts and adding new ones.
        Returns the number of new posts added.
        """
        cursor = self.connection.cursor()
        new_posts_count = 0
        updated_posts_count = 0
        current_time = datetime.now().isoformat()

        for post in posts:
            # Check if post already exists
            cursor.execute("""
                SELECT created_at FROM posts
                WHERE platform = ? AND id = ?
            """, (post.platform, post.id))

            existing = cursor.fetchone()

            if existing:
                # Update existing post
                cursor.execute("""
                    UPDATE posts SET
                        author = ?,
                        author_url = ?,
                        content = ?,
                        created_at = ?,
                        url = ?,
                        likes_count = ?,
                        reposts_count = ?,
                        comments_count = ?,
                        post_type = ?,
                        last_updated_at = ?
                    WHERE platform = ? AND id = ?
                """, (
                    post.author,
                    post.author_url,
                    post.content,
                    post.created_at.isoformat() if post.created_at else None,
                    post.url,
                    post.likes_count,
                    post.reposts_count,
                    post.comments_count,
                    post_type,
                    current_time,
                    post.platform,
                    post.id
                ))
                updated_posts_count += 1
            else:
                # Insert new post
                cursor.execute("""
                    INSERT INTO posts (
                        id, platform, author, author_url, content, created_at, url,
                        likes_count, reposts_count, comments_count, post_type,
                        first_seen_at, last_updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    post.id,
                    post.platform,
                    post.author,
                    post.author_url,
                    post.content,
                    post.created_at.isoformat() if post.created_at else None,
                    post.url,
                    post.likes_count,
                    post.reposts_count,
                    post.comments_count,
                    post_type,
                    current_time,
                    current_time
                ))
                new_posts_count += 1

        self.connection.commit()
        print(f"Database: Added {new_posts_count} new posts, updated {updated_posts_count} existing posts")
        return new_posts_count

    def get_new_posts(self, posts: List[SocialPost]) -> List[SocialPost]:
        """
        Filter out posts that already exist in the database.
        Returns only new posts.
        """
        if not posts:
            return []

        cursor = self.connection.cursor()
        new_posts = []

        for post in posts:
            cursor.execute("""
                SELECT id FROM posts
                WHERE platform = ? AND id = ?
            """, (post.platform, post.id))

            if not cursor.fetchone():
                new_posts.append(post)

        return new_posts

    def get_posts_since(self, platform: str, since_date: datetime) -> List[dict]:
        """Get all posts from a platform since a specific date."""
        cursor = self.connection.cursor()
        since_date_str = since_date.isoformat()

        cursor.execute("""
            SELECT * FROM posts
            WHERE platform = ? AND first_seen_at >= ?
            ORDER BY created_at DESC
        """, (platform, since_date_str))

        columns = [desc[0] for desc in cursor.description]
        results = []

        for row in cursor.fetchall():
            post_dict = dict(zip(columns, row))
            # Parse datetime strings
            if post_dict.get('created_at'):
                post_dict['created_at'] = datetime.fromisoformat(post_dict['created_at'])
            if post_dict.get('first_seen_at'):
                post_dict['first_seen_at'] = datetime.fromisoformat(post_dict['first_seen_at'])
            if post_dict.get('last_updated_at'):
                post_dict['last_updated_at'] = datetime.fromisoformat(post_dict['last_updated_at'])
            results.append(post_dict)

        return results

    def get_all_posts(self, platform: Optional[str] = None, limit: int = 100) -> List[dict]:
        """Get all posts from database, optionally filtered by platform."""
        cursor = self.connection.cursor()

        if platform:
            cursor.execute("""
                SELECT * FROM posts
                WHERE platform = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (platform, limit))
        else:
            cursor.execute("""
                SELECT * FROM posts
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))

        columns = [desc[0] for desc in cursor.description]
        results = []

        for row in cursor.fetchall():
            post_dict = dict(zip(columns, row))
            # Parse datetime strings
            if post_dict.get('created_at'):
                post_dict['created_at'] = datetime.fromisoformat(post_dict['created_at'])
            results.append(post_dict)

        return results

    def record_export(self, post_ids: List[str], platform: str, export_type: str, output_file: str):
        """Record an export operation."""
        cursor = self.connection.cursor()
        current_time = datetime.now().isoformat()

        for post_id in post_ids:
            cursor.execute("""
                INSERT INTO exports (post_id, platform, export_type, export_time, output_file)
                VALUES (?, ?, ?, ?, ?)
            """, (post_id, platform, export_type, current_time, output_file))

        self.connection.commit()

    def get_export_history(self, platform: Optional[str] = None, limit: int = 50) -> List[dict]:
        """Get export history."""
        cursor = self.connection.cursor()

        if platform:
            cursor.execute("""
                SELECT * FROM exports
                WHERE platform = ?
                ORDER BY export_time DESC
                LIMIT ?
            """, (platform, limit))
        else:
            cursor.execute("""
                SELECT * FROM exports
                ORDER BY export_time DESC
                LIMIT ?
            """, (limit,))

        columns = [desc[0] for desc in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]

        return results

    def get_statistics(self) -> dict:
        """Get database statistics."""
        cursor = self.connection.cursor()

        # Total posts
        cursor.execute("SELECT COUNT(*) FROM posts")
        total_posts = cursor.fetchone()[0]

        # Posts by platform
        cursor.execute("""
            SELECT platform, COUNT(*) as count
            FROM posts
            GROUP BY platform
        """)
        posts_by_platform = {row[0]: row[1] for row in cursor.fetchall()}

        # New posts in last 24 hours
        cursor.execute("""
            SELECT COUNT(*) FROM posts
            WHERE first_seen_at >= datetime('now', '-24 hours')
        """)
        new_posts_24h = cursor.fetchone()[0]

        return {
            'total_posts': total_posts,
            'posts_by_platform': posts_by_platform,
            'new_posts_24h': new_posts_24h
        }

    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
