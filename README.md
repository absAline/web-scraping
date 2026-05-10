# AI辅助爬虫与数据采集（Python+Scrapy）

零基础用 Python + Scrapy + AI 搭建数据采集系统，实现多网站数据抓取、清洗、存储、监控。

## 技术栈
- Python 3.10+ / Scrapy / Requests / BeautifulSoup4
- Selenium（动态网页处理）
- JSON / CSV / SQLite（数据存储）
- Scrapyd + Cron（部署与定时调度）

## 项目结构
```
AI辅助爬虫与数据采集（Python+Scrapy）/
├── scraper/              # Scrapy 项目目录
│   ├── spiders/          # 爬虫 Spider
│   ├── items.py          # 数据 Item 定义
│   ├── pipelines.py      # 数据管道与清洗
│   └── middlewares.py    # 反爬中间件
├── data/                 # 抓取数据存储
├── admin/                # 本地后台编辑器（Express.js, 端口 4329）
├── 项目记忆*.md          # 项目记忆文件
├── *-整体规划.md          # 整体规划
└── *-每日规划/            # 16 天每日学习计划
```

## 功能规划
- 静态网页爬取（Requests / BeautifulSoup）
- Scrapy 框架爬虫（Spider / Item / Pipeline）
- 多级页面爬取（列表 → 详情）
- 数据清洗与存储（JSON / CSV / SQLite）
- 反爬对抗（Headers / 代理 / Cookies / 验证码）
- 动态网页处理（Selenium）
- 部署与监控（Scrapyd / 定时任务）
- 实战项目：全网价格监控

## AI 工具使用
- **Claude API / Cursor**：生成爬虫代码、解析 HTML、优化爬取逻辑
- **通义千问 / ChatGPT**：解释 HTTP 协议、设计反爬策略、配置部署
- **AI Prompt 模板**：15 个模板覆盖爬虫开发全流程

## 本地后台编辑器
The project includes a local admin editor (Express.js):
- Port: 4329
- Start: `cd admin && npm start`
- Features: CRUD content management, Markdown editing, AI writing, Git publish

## 每日规划
See `AI辅助爬虫与数据采集（Python+Scrapy）-每日规划/` directory for the 16-day learning plan.

## 部署
Scrapyd 部署与定时任务（Cron）待实现。代码已开发完成：4 个 examples 脚本、Scrapy 项目（BooksSpider + QuotesSpider）、价格监控实战（scripts/price_monitor.py）、CLI 入口（main.py）。
