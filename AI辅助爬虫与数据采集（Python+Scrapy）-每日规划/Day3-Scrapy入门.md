# Day 3：Scrapy入门

## 今日目标
安装Scrapy框架，用AI创建第一个Scrapy项目，理解Spider/Item/Pipeline，运行第一个爬虫。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 安装Scrapy框架（pip install scrapy）
- [x] 用AI解释Scrapy核心组件（Spider/Item/Pipeline）
- [x] 创建第一个Scrapy项目（scrapy startproject）
- [x] 理解项目结构（settings、spiders、items）
- [x] 编写第一个Spider（爬取简单网站）
- [x] 运行爬虫并查看结果
- [x] 整理Scrapy学习笔记

## 详细步骤

### 1. 安装Scrapy（15分钟）
#### 终端执行：
```bash
pip install scrapy
# 验证安装
scrapy version
# 应显示 Scrapy 2.11.x 或更高
```

#### 解决安装慢（国内镜像）：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple scrapy
```

### 2. 用AI理解Scrapy核心组件（25分钟）
#### 通义千问 Prompt：
```
我是Scrapy零基础，请用生活化例子解释核心组件：
1. Spider：像蜘蛛，定义怎么爬、爬什么
2. Item：像购物清单，定义要收集哪些数据
3. Pipeline：像流水线，清洗、验证、存储数据
4. Middleware：像门卫，处理请求和响应
5. Selector：像剪刀，从网页剪下目标数据

请用小白能理解的语言，每个配一个简单代码示例。
```

#### 创建 `day3/scrapy_basics.md`：
```markdown
# Scrapy核心概念学习笔记（Day 3）

## 核心组件
| 组件 | 作用 | 生活例子 |
|------|------|----------|
| Spider | 定义爬取逻辑 | 蜘蛛，织网爬取 |
| Item | 定义数据结构 | 购物清单，要买什么 |
| Pipeline | 处理爬取的数据 | 流水线，清洗/存储 |
| Settings | 配置文件 | 项目设置，如延迟、并发 |
| Middleware | 处理请求/响应 | 门卫，检查进出 |

## 工作流程
```
Spider发起请求 → Middleware处理请求 → 下载器下载网页
→ Middleware处理响应 → Spider解析响应 → Item收集数据
→ Pipeline处理数据 → 存储到文件/数据库
```

## 项目结构
```
scrapy_project/
├── scrapy.cfg          # 配置文件
└── scrapy_project/
    ├── __init__.py
    ├── items.py       # 定义Item（数据结构）
    ├── middlewares.py  # 中间件
    ├── pipelines.py    # 数据管道
    ├── settings.py     # 设置
    └── spiders/       # Spider文件夹
        └── example.py  # 自定义Spider
```

### 3. 创建第一个Scrapy项目（20分钟）
#### 终端执行：
```bash
# 创建项目
scrapy startproject myfirst_spider
cd myfirst_spider

# 查看项目结构
tree  # Windows用：dir /s
```

#### 用Cursor生成项目结构说明：
在 `myfirst_spider/` 目录下创建 `项目说明.md`，输入注释：
```markdown
# 我的第一个Scrapy项目
## 项目结构说明
## 各文件作用
## 如何运行爬虫
```

然后按 `Cmd+K`，输入："生成Scrapy项目结构说明，每个文件的作用，如何运行第一个爬虫"

### 4. 编写第一个Spider（30分钟）
#### 创建 `myfirst_spider/spiders/quotes_spider.py`：
```python
import scrapy

class QuotesSpider(scrapy.Spider):
    name = "quotes"  # 爬虫名称，运行用：scrapy crawl quotes
    start_urls = [
        'http://quotes.toscrape.com/page/1/',
        'http://quotes.toscrape.com/page/2/',
    ]

    def parse(self, response):
        # 提取所有引言
        for quote in response.css('div.quote'):
            yield {
                'text': quote.css('span.text::text').get(),
                'author': quote.css('small.author::text').get(),
                'tags': quote.css('div.tags a.tag::text').getall(),
            }

        # 翻页逻辑
        next_page = response.css('li.next a::attr(href)').get()
        if next_page is not None:
            yield response.follow(next_page, callback=self.parse)
```

#### 用AI优化Spider：
通义千问 Prompt：
```
请优化以下Scrapy Spider，要求：
1. 添加异常处理（请求失败重试）
2. 添加日志打印（正在爬取哪个页面）
3. 添加延迟（防止被封）
4. 使用Item类定义数据结构

给出完整优化代码。
```

### 5. 定义Item（15分钟）
#### 修改 `myfirst_spider/items.py`：
```python
import scrapy

class QuoteItem(scrapy.Item):
    # 定义要收集的字段
    text = scrapy.Field()
    author = scrapy.Field()
    tags = scrapy.Field()
```

#### 修改Spider使用Item：
```python
import scrapy
from myfirst_spider.items import QuoteItem

class QuotesSpider(scrapy.Spider):
    name = "quotes"
    start_urls = ['http://quotes.toscrape.com/']

    def parse(self, response):
        for quote in response.css('div.quote'):
            item = QuoteItem()
            item['text'] = quote.css('span.text::text').get()
            item['author'] = quote.css('small.author::text').get()
            item['tags'] = quote.css('div.tags a.tag::text').getall()
            yield item

        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)
```

### 6. 运行爬虫并查看结果（20分钟）
#### 终端执行：
```bash
cd myfirst_spider
# 运行爬虫，输出到JSON文件
scrapy crawl quotes -o quotes.json

# 查看结果
cat quotes.json  # Windows用：type quotes.json
```

#### 用AI分析运行结果：
通义千问 Prompt：
```
我运行了Scrapy爬虫，得到了quotes.json文件，内容如下：
（粘贴前5条数据）

请分析：
1. 数据结构是否合理？
2. 如何优化字段提取？
3. 如何避免重复数据？
```

### 7. 理解Selector（CSS/XPath）（20分钟）
#### 创建 `day3/selector_demo.py` 练习：
```python
from scrapy.selector import Selector

html = """
<div class="quote">
    <span class="text">“生活就像一盒巧克力”</span>
    <small class="author">阿甘</small>
    <div class="tags">
        <a class="tag">人生</a>
        <a class="tag">励志</a>
    </div>
</div>
"""

selector = Selector(text=html)

# CSS选择器
text = selector.css('span.text::text').get()
author = selector.css('small.author::text').get()
tags = selector.css('div.tags a.tag::text').getall()

print(f"引言：{text}")
print(f"作者：{author}")
print(f"标签：{tags}")

# XPath选择器
text_xpath = selector.xpath('//span[@class="text"]/text()').get()
print(f"\nXPath提取引言：{text_xpath}")
```

## 今日交付物清单
1. **Scrapy安装截图** - 终端显示版本号
2. **Scrapy项目** - myfirst_spider/（完整结构）
3. **第一个Spider** - quotes_spider.py（可运行）
4. **Item定义** - items.py（QuoteItem）
5. **爬取结果** - quotes.json（爬取的数据）
6. **学习笔记** - scrapy_basics.md + selector_demo.py
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中Spider代码，按`Cmd+K`输入"添加异常处理，优化翻页逻辑"
- **通义千问**："生成Scrapy练习题3道，含答案，适合零基础"
- **Claude API**："基于以下爬取数据，生成数据分析报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| Scrapy安装失败 | 用国内镜像：`pip install -i https://pypi.tuna.tsinghua.edu.cn/simple scrapy` |
| 项目创建失败 | 检查目录权限，不要在已有项目中创建 |
| 爬虫无法运行 | 确保在项目根目录运行：`scrapy crawl quotes` |
| 选择器提取为空 | 用浏览器开发者工具检查选择器，或换XPath试试 |

## 明日预告
明天将深入学习Scrapy核心组件，实战爬取电商商品列表。

---
**今日总结**：（完成后填写）
- Scrapy安装成功了吗？
- 第一个Spider运行了吗？
- 理解Item和Selector了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `quotes_spider.py` | `scrapy_project/scrapy_project/spiders/__init__.py` (QuotesSpider) | 名言爬虫，含翻页逻辑 |
| `items.py` | `scrapy_project/scrapy_project/items.py` | ProductItem / ArticleItem / PriceItem 定义 |
| `scrapy_basics.md` | 本文件 | Scrapy 核心概念学习笔记 |
| `myfirst_spider/` 项目 | `scrapy_project/` | 实际 Scrapy 项目结构（已整合） |
