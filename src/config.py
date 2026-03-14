"""Configuration for social platform export tool."""

from pathlib import Path
from typing import Optional
import os

def load_env_file(env_path: str = ".env"):
    """Load environment variables from .env file."""
    env_file = Path(env_path)
    if not env_file.exists():
        return

    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue

            # Split only on first '=' to handle values with '='
            parts = line.split('=', 1)
            key = parts[0].strip()
            value = parts[1].strip() if len(parts) > 1 else ""

            # Remove quotes if present
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]

            os.environ[key] = value

# Load .env file on import
load_env_file()


class Config:
    """Configuration class for the application."""

    def __init__(self):
        """Initialize configuration."""
        self.output_dir: Path = Path("./exports")
        self.output_dir.mkdir(exist_ok=True)

        # Twitter/X API credentials
        self.twitter_api_key: Optional[str] = None
        self.twitter_api_secret: Optional[str] = None
        self.twitter_access_token: Optional[str] = None
        self.twitter_access_token_secret: Optional[str] = None
        self.twitter_bearer_token: Optional[str] = None

        # Weibo credentials (cookies or token)
        self.weibo_cookies: Optional[str] = None

        # Zhihu credentials
        self.zhihu_cookies: Optional[str] = None

    def load_from_env(self):
        """Load configuration from environment variables."""
        import os

        self.twitter_api_key = os.getenv("TWITTER_API_KEY")
        self.twitter_api_secret = os.getenv("TWITTER_API_SECRET")
        self.twitter_access_token = os.getenv("TWITTER_ACCESS_TOKEN")
        self.twitter_access_token_secret = os.getenv("TWITTER_ACCESS_TOKEN_SECRET")
        self.twitter_bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
        self.weibo_cookies = os.getenv("WEIBO_COOKIES")
        self.zhihu_cookies = os.getenv("ZHIHU_COOKIES")

# Global config instance
config = Config()
