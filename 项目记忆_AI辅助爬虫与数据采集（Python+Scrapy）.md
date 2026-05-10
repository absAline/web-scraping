# 项目记忆：AI辅助爬虫与数据采集（Python+Scrapy）
## 项目信息
- 技术栈：Python + Scrapy + Selenium
- GitHub：待创建
- 本地路径：/Users/jinsq/notepad/python/自媒体_py/项目专栏/AI辅助项目集合/AI辅助爬虫与数据采集（Python+Scrapy）
- 虚拟环境：.venv/ (Python 3.x)
- 后台编辑器：admin/ (Express.js, port 4329)

## 已完成
- [x] Python 虚拟环境 + 依赖 (requests/bs4/scrapy/selenium)
- [x] HTTP 基础与 Requests 示例 (01_requests_basics.py)
- [x] BeautifulSoup 网页解析 (02_beautifulsoup_parse.py)
- [x] Scrapy 爬虫项目 (spiders/items/pipelines/settings)
- [x] 反爬策略工具 (随机UA/代理/重试/safe_request装饰器)
- [x] Selenium 动态页面爬取示例
- [x] 价格监控实战 (多平台比价/JSON+CSV报告)
- [x] 通用爬虫工具库 (utils.py)
- [x] 主入口 CLI (main.py: monitor + scrape)
- [x] 本地后台编辑器（admin/，端口4329）

## 项目结构
```
scrapy_project/        ← Scrapy 爬虫项目
  scrapy_project/
    __init__.py        ← 包初始化
    spiders/           ← Spider (BooksSpider + QuotesSpider)
      __init__.py
    items.py           ← Item 定义 (ProductItem / ArticleItem / PriceItem)
    pipelines.py       ← 去重/JSON/SQLite 管线
    settings.py        ← 爬虫配置 (中间件/管线/并发)
examples/              ← 学习示例
  01_requests_basics.py     ← Day 1: HTTP 基础
  02_beautifulsoup_parse.py ← Day 2: 网页解析
  03_anti_scrape.py         ← Day 8: 反爬策略
  04_selenium_dynamic.py    ← Day 10: 动态页面
scripts/
  price_monitor.py     ← Day 12: 价格监控实战
  utils.py             ← 工具函数库 (清洗/导出/限速)
data/                  ← 爬取数据输出 (price_report_*.json/csv)
outputs/               ← 空 (预留)
main.py                ← CLI 入口 (monitor + scrape)
admin/ (port 4329)     ← 后台编辑器 (含 AI 写作/Git 发布)
```

## 实际交付物索引
### examples/ — 脚本示例
| Day | 实际文件 | 说明 |
|-----|----------|------|
| Day 1 | `examples/01_requests_basics.py` | HTTP 基础 + Requests 五种 demo |
| Day 2 | `examples/02_beautifulsoup_parse.py` | BeautifulSoup 网页解析 |
| Day 8 | `examples/03_anti_scrape.py` | 反爬策略工具集（随机UA/重试/代理装饰器） |
| Day 10 | `examples/04_selenium_dynamic.py` | Selenium 动态页面爬取 |

### scrapy_project/ — Scrapy 项目
| Day | 实际文件 | 说明 |
|-----|----------|------|
| Day 3/6 | `spiders/__init__.py` | BooksSpider（翻页）+ QuotesSpider |
| Day 4 | `items.py` | ProductItem / ArticleItem / PriceItem |
| Day 5 | `pipelines.py` | 去重 / JSON / SQLite 三条管线 |
| Day 4 | `settings.py` | 爬虫配置（中间件/管线/并发） |

### scripts/ — 工具与实战
| Day | 实际文件 | 说明 |
|-----|----------|------|
| Day 12 | `scripts/price_monitor.py` | 价格监控（HttpBinScraper + QuotesScraper） |
| Day 8/9 | `scripts/utils.py` | 工具库（清洗/导出/限速/解析） |

### admin/ — 后台编辑器
| Day | 实际文件 | 说明 |
|-----|----------|------|
| Day 14/15 | `admin/server.js` (port 4329) | Express 服务，CRUD + AI 写作 + Git 发布 |

### 入口
| 文件 | 说明 |
|------|------|
| `main.py` | CLI: `python main.py monitor --query "xxx"` / `scrape <url>` |

## 未完成
- [ ] 真实网站爬取测试
- [ ] Scrapyd 部署
- [ ] 定时任务 (Cron)
- [ ] 专栏发布素材准备
- [ ] admin/ API 引用 `content/` 目录（本项目中不存在，系跨项目代码残留）
- [ ] scrapy_project 缺少 scrapy.cfg

## 开发
```bash
source .venv/bin/activate

# 运行示例
python examples/01_requests_basics.py
python examples/02_beautifulsoup_parse.py
python examples/04_selenium_dynamic.py  # 需要 ChromeDriver

# 价格监控
python main.py monitor --query "智能手表"

# Scrapy 爬虫
cd scrapy_project && scrapy crawl books

# 后台编辑器
node admin/server.js
```
