# Social Platform Export Tool

一个用于从社交媒体平台导出点赞和收藏内容的工具，支持导出为 Markdown、Obsidian 和 Notion 格式，并支持本地数据库存储和增量导出。

## 功能特性

- 支持多个社交平台：
  - 🐦 Twitter/X - 导出点赞和收藏的推文
  - 🐱 微博 - 导出点赞和收藏的微博
  - 🔵 知乎 - 导出赞同和收藏的回答/文章
- 多种导出格式：
  - 📝 Markdown - 标准 Markdown 格式
  - 💎 Obsidian - 支持 YAML frontmatter 和 Wikilinks
  - 📋 Notion - 支持表格和引用块格式
- 本地 SQLite 数据库存储
- 增量导出功能（只导出新内容）
- 导出历史记录
- 命令行界面，易于使用和自动化
- 支持限制导出数量
- 无认证时提供占位数据用于测试

## 安装

```bash
# 克隆或下载项目
cd my-new-project

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
# 导出 Twitter 点赞内容（使用数据库存储）
python -m src.main --platform twitter --type likes

# 导出微博收藏内容到 Obsidian 格式
python -m src.main --platform weibo --type bookmarks --format obsidian

# 导出知乎所有内容到 Notion 格式（限制 50 条）
python -m src.main --platform zhihu --type all --format notion --limit 50
```

### 详细使用示例

#### 示例 1: 配置 Twitter API 并导出点赞内容

首先配置环境变量：

```bash
# Linux/Mac
export TWITTER_API_KEY="your_api_key"
export TWITTER_API_SECRET="your_api_secret"
export TWITTER_ACCESS_TOKEN="your_access_token"
export TWITTER_ACCESS_TOKEN_SECRET="your_access_token_secret"
export TWITTER_BEARER_TOKEN="your_bearer_token"

# Windows
set TWITTER_API_KEY=your_api_key
set TWITTER_API_SECRET=your_api_secret
# ... 其他环境变量
```

然后导出 Twitter 点赞内容：

```bash
# 导出前 20 条点赞推文到 Markdown
python -m src.main --platform twitter --type likes --limit 20 --format markdown

# 导出到 Obsidian 格式（带元数据）
python -m src.main --platform twitter --type likes --limit 20 --format obsidian --output twitter_likes_obsidian.md
```

#### 示例 2: 使用增量导出避免重复

首次导出完整数据：

```bash
python -m src.main --platform twitter --type likes --limit 100
```

后续只导出新内容：

```bash
python -m src.main --platform twitter --type likes --incremental
```

#### 示例 3: 查看数据库统计信息

```bash
python -m src.main --db-stats
```

输出示例：
```
=== 数据库统计 ===
总帖子数: 523
Twitter: 280
  - 点赞: 145
  - 收藏: 135
微博: 150
  - 点赞: 80
  - 收藏: 70
知乎: 93
  - 赞同: 50
  - 收藏: 43

=== 最近导出记录 ===
导出时间: 2026-03-14 10:30:00
平台: Twitter
类型: likes
格式: obsidian
文件: exports/twitter_likes_obsidian.md
```

#### 示例 4: 微博 Cookie 配置和导出

获取微博 Cookie：

1. 登录微博网页版 (weibo.com)
2. 按 F12 打开开发者工具
3. 切换到 Network 标签
4. 刷新页面，找到任意请求
5. 复制 Request Headers 中的 Cookie

配置并导出：

```bash
# 使用 Cookie 直接导出（不推荐，Cookie 可能过期）
python -m src.main --platform weibo --type bookmarks --limit 30

# 推荐方式：将 Cookie 存储在环境变量中
export WEIBO_COOKIES="SUB=xxx; SUBP=xxx; ALF=xxx; ..."
python -m src.main --platform weibo --type likes --limit 30
```

#### 示例 5: 知乎多类型导出

```bash
# 仅导出赞同的回答和文章
python -m src.main --platform zhihu --type agrees --limit 20

# 仅导出收藏的内容
python -m src.main --platform zhihu --type bookmarks --limit 20

# 导出所有类型（赞同 + 收藏）
python -m src.main --platform zhihu --type all --limit 50
```

#### 示例 6: 组合多个选项

```bash
# 完整示例：使用环境变量、增量导出、自定义输出
python -m src.main \
  --platform twitter \
  --type likes \
  --format obsidian \
  --limit 50 \
  --load-env \
  --incremental \
  --output my_twitter_likes.md
```

#### 示例 7: 自定义数据库路径

```bash
# 使用自定义数据库位置
python -m src.main --platform twitter --type likes --db-path /path/to/backup/social_posts.db
```

#### 示例 8: Python 代码调用

除了命令行，也可以在 Python 代码中直接使用：

```python
from src.config import Config
from src.database import DatabaseManager
from src.platforms.twitter import TwitterPlatform

# 创建配置
config = Config(
    platform="twitter",
    content_type="likes",
    limit=20,
    format_type="markdown"
)

# 创建数据库管理器
db_manager = DatabaseManager(config.db_path)

# 创建平台实例
twitter = TwitterPlatform(config)

# 导出内容
posts = twitter.export_content(config.content_type, config.limit)

# 写入文件
from src.exporters.markdown import MarkdownExporter
exporter = MarkdownExporter()
exporter.export(posts, "twitter_likes.md")

# 保存到数据库
db_manager.save_posts(posts)
```

### 数据库相关功能

```bash
# 查看数据库统计信息
python -m src.main --db-stats

# 使用增量导出（只导出新内容）
python -m src.main --platform twitter --type likes --incremental

# 禁用数据库存储
python -m src.main --platform twitter --type likes --no-db

# 使用自定义数据库路径
python -m src.main --platform twitter --type likes --db-path /path/to/custom.db
```

### 高级用法

```bash
# 加载环境变量中的认证凭证
python -m src.main --platform twitter --type likes --load-env

# 指定自定义输出路径
python -m src.main --platform twitter --type likes --output my_posts.md

# 结合所有选项
python -m src.main --platform twitter --type likes --format obsidian \
  --limit 50 --load-env --incremental --db-path custom.db
```

## 命令行参数

| 参数 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--platform` | `-p` | 平台选择 | (必需) |
| `--type` | `-t` | 内容类型 | (必需) |
| `--limit` | `-l` | 导出数量限制 | 100 |
| `--output` | `-o` | 输出文件路径 | `./exports/{platform}_{type}_{format}.md` |
| `--format` | `-f` | 输出格式 | `markdown` |
| `--load-env` | - | 从环境变量加载认证凭证 | - |
| `--no-db` | - | 禁用数据库存储 | - |
| `--incremental` | - | 仅导出新内容（增量模式） | - |
| `--db-stats` | - | 显示数据库统计信息 | - |
| `--db-path` | - | 数据库文件路径 | `social_posts.db` |

## 配置认证凭证

### Twitter/X

需要申请 Twitter API v2 的访问权限：

```bash
export TWITTER_API_KEY="your_api_key"
export TWITTER_API_SECRET="your_api_secret"
export TWITTER_ACCESS_TOKEN="your_access_token"
export TWITTER_ACCESS_TOKEN_SECRET="your_access_token_secret"
export TWITTER_BEARER_TOKEN="your_bearer_token"
```

### 微博

微博没有公开的 API，需要使用 Cookie：

```bash
export WEIBO_COOKIES="SUB=xxx; SUBP=xxx; ALF=xxx; ..."
```

获取方法：
1. 登录微博网页版
2. 打开浏览器开发者工具 (F12)
3. 切换到 Network 标签
4. 刷新页面，找到任意请求
5. 复制 Request Headers 中的 Cookie

### 知乎

知乎 API 需要登录 Cookie：

```bash
export ZHIHU_COOKIES="d_c0=xxx; _zap=xxx; ..."
```

获取方法类似微博。

## 输出格式说明

### Markdown 格式
标准 Markdown 格式，便于在任何支持 Markdown 的应用中查看。

### Obsidian 格式
- 包含 YAML frontmatter 元数据
- 使用 Wikilinks 格式 `[[link]]` 链接作者和标签
- 适合在 Obsidian 笔记软件中使用

### Notion 格式
- 使用表格结构展示元数据
- 使用引用块格式显示内容
- 适合导入 Notion

## 项目截图

### 命令行界面

```bash
# 查看帮助信息
python -m src.main --help
```

![命令行帮助](assets/cli_help.png)

### 数据库统计界面

```bash
# 查看数据库统计
python -m src.main --db-stats
```

![数据库统计](assets/db_stats.png)

### 导出结果示例

#### Markdown 格式

![Markdown 导出](assets/export_markdown.png)

#### Obsidian 格式

![Obsidian 导出](assets/export_obsidian.png)

#### Notion 格式

![Notion 导出](assets/export_notion.png)

### 导出文件目录

```
exports/
├── twitter_likes_markdown.md
├── twitter_likes_obsidian.md
├── twitter_bookmarks_notion.md
├── weibo_likes_markdown.md
├── weibo_bookmarks_obsidian.md
├── zhihu_agrees_markdown.md
└── zhihu_bookmarks_notion.md
```

## 项目结构

```
my-new-project/
├── src/
│   ├── __init__.py
│   ├── main.py              # 命令行入口
│   ├── config.py            # 配置管理
│   ├── models.py            # 数据模型
│   ├── database.py          # 数据库管理
│   ├── logger.py            # 日志记录
│   ├── platforms/           # 平台集成
│   │   ├── __init__.py
│   │   ├── base.py          # 基础类
│   │   ├── twitter.py       # Twitter 实现
│   │   ├── weibo.py         # 微博实现
│   │   └── zhihu.py         # 知乎实现
│   └── exporters/           # 导出模块
│       ├── __init__.py
│       ├── markdown.py      # Markdown 导出器
│       ├── obsidian.py      # Obsidian 导出器
│       └── notion.py        # Notion 导出器
├── exports/                 # 导出文件目录
├── requirements.txt
├── README.md
└── .gitignore
```

## 数据库结构

工具使用 SQLite 本地数据库存储数据，包含以下表：

### posts 表
存储所有导出的帖子信息

| 字段 | 类型 | 描述 |
|------|------|------|
| id | TEXT | 帖子唯一 ID |
| platform | TEXT | 平台名称 |
| author | TEXT | 作者 |
| author_url | TEXT | 作者链接 |
| content | TEXT | 帖子内容 |
| created_at | TEXT | 创建时间 |
| url | TEXT | 原始链接 |
| likes_count | INTEGER | 点赞数 |
| reposts_count | INTEGER | 转发数 |
| comments_count | INTEGER | 评论数 |
| post_type | TEXT | 帖子类型 |
| first_seen_at | TEXT | 首次发现时间 |
| last_updated_at | TEXT | 最后更新时间 |

### exports 表
记录导出历史

| 字段 | 类型 | 描述 |
|------|------|------|
| id | INTEGER | 导出记录 ID |
| post_id | TEXT | 帖子 ID |
| platform | TEXT | 平台名称 |
| export_type | TEXT | 导出格式 |
| export_time | TEXT | 导出时间 |
| output_file | TEXT | 输出文件路径 |

## 注意事项

1. **API 限制**：Twitter API 有请求频率限制，请合理设置导出数量
2. **Cookie 有效期**：微博和知乎的 Cookie 可能会过期，需要定期更新
3. **占位数据**：未配置认证时会使用占位数据，仅供测试功能
4. **隐私保护**：请妥善保管你的 API 密钥和 Cookie
5. **数据库位置**：默认在项目根目录创建 `social_posts.db`，可使用 `--db-path` 指定其他位置

## 开发计划

- [ ] 支持更多平台（Instagram、Reddit 等）
- [ ] Web 界面
- [ ] 自动化认证刷新
- [ ] 内容搜索和过滤
- [ ] 导出内容同步到云存储
- [ ] 定时任务支持

## 许可证

MIT License
