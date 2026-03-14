# 项目截图说明

本文档说明了需要为项目 README 添加的截图。

## 截图清单

### 1. 命令行帮助 (cli_help.png)
**内容**: `python -m src.main --help` 的输出结果
**大小**: 约 800x600
**说明**: 展示命令行工具的帮助信息，包括所有可用参数

### 2. 数据库统计 (db_stats.png)
**内容**: `python -m src.main --db-stats` 的输出结果
**大小**: 约 800x600
**说明**: 展示数据库中的统计信息，包括各平台帖子数量、最近导出记录等

### 3. Markdown 导出示例 (export_markdown.png)
**内容**: Markdown 格式导出的文件内容
**大小**: 约 900x700
**说明**: 展示标准的 Markdown 格式输出

### 4. Obsidian 导出示例 (export_obsidian.png)
**内容**: Obsidian 格式导出的文件内容，包含 YAML frontmatter
**大小**: 约 900x700
**说明**: 展示带有元数据和 Wikilinks 的 Obsidian 格式输出

### 5. Notion 导出示例 (export_notion.png)
**内容**: Notion 格式导出的文件内容，使用表格和引用块
**大小**: 约 900x700
**说明**: 展示适合导入 Notion 的格式输出

## 截图指南

### Windows 系统
1. 按 `Win + Shift + S` 打开截图工具
2. 选择区域截图或窗口截图
3. 保存为 PNG 格式

### Mac 系统
1. 按 `Cmd + Shift + 4` 进行区域截图
2. 或按 `Cmd + Shift + 5` 打开截图工具
3. 截图会自动保存到桌面

### Linux 系统
1. 使用 `gnome-screenshot` 或 `scrot` 工具
2. 或使用快捷键 `Print Screen` 或 `Alt + Print Screen`

## 文件命名规范

所有截图文件命名如下：

```
assets/
├── cli_help.png          # 命令行帮助截图
├── db_stats.png          # 数据库统计截图
├── export_markdown.png   # Markdown 导出示例
├── export_obsidian.png   # Obsidian 导出示例
└── export_notion.png     # Notion 导出示例
```

## 截图建议

1. **保持清晰度**: 使用高分辨率截图，确保文字清晰可读
2. **统一风格**: 保持所有截图的尺寸比例一致
3. **去除敏感信息**: 确保截图不包含 API 密钥、个人隐私等敏感信息
4. **适度裁剪**: 只截取必要的内容区域
5. **压缩优化**: 使用 PNG 格式，适当压缩以减少文件大小

## 添加截图到 README

截图准备好后，确保文件放在 `assets/` 目录下，README.md 会自动引用这些图片。
