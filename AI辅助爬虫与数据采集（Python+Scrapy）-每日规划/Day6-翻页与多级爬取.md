# Day 6：翻页与多级爬取

## 今日目标
用AI实现翻页逻辑，实现详情页爬取（二级页面），实战爬取商品详情，用AI处理请求参数。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 用AI实现翻页逻辑（下一页按钮）
- [x] 实现详情页爬取（从列表页到详情页）
- [x] 使用response.follow()跟踪链接
- [x] 实战：爬取商品详情（标题/价格/描述）
- [x] 用AI处理请求参数（POST/Headers）
- [x] 整理多级爬取笔记

## 详细步骤

### 1. 实现翻页逻辑（25分钟）
#### 修改 `electronics_spider.py` 添加翻页：
```python
import scrapy

class ElectronicsSpider(scrapy.Spider):
    name = "electronics"
    start_urls = ["http://example.com/electronics"]

    def parse(self, response):
        # 爬取当前页商品列表
        for product in response.css('div.product-item'):
            # 提取商品列表页信息
            yield {
                'title': product.css('h3 a::text').get(),
                'price': product.css('.price::text').get(),
                'link': product.css('h3 a::attr(href)').get(),
            }

        # 翻页逻辑（CSS选择器）
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            # 构造完整URL
            next_url = response.urljoin(next_page)
            yield scrapy.Request(url=next_url, callback=self.parse)

        # 方法2：使用response.follow（更简洁）
        # next_page = response.css('li.next a::attr(href)').get()
        # if next_page:
        #     yield response.follow(next_page, callback=self.parse)
```

#### 用AI优化翻页逻辑：
通义千问 Prompt：
```
请优化Scrapy翻页逻辑，要求：
1. 支持多种翻页方式（下一页按钮、页码链接）
2. 添加翻页限制（最多爬取5页）
3. 添加日志打印（正在爬取第几页）
4. 检测翻页失败并重试

给出完整优化代码。
```

### 2. 实现详情页爬取（35分钟）
#### 修改 `electronics_spider.py` 添加详情页爬取：
```python
import scrapy

class ElectronicsSpider(scrapy.Spider):
    name = "electronics_detail"
    start_urls = ["http://example.com/electronics"]

    def parse(self, response):
        # 爬取列表页，跟踪到详情页
        for product in response.css('div.product-item'):
            detail_link = product.css('h3 a::attr(href)').get()
            if detail_link:
                # 跟踪到详情页，使用meta传递列表页数据
                yield response.follow(
                    detail_link,
                    callback=self.parse_detail,
                    meta={'list_title': product.css('h3 a::text').get()}
                )

        # 翻页
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_detail(self, response):
        """解析商品详情页"""
        # 从meta获取列表页传递的数据
        list_title = response.meta.get('list_title', '')

        yield {
            'list_title': list_title,
            'detail_title': response.css('h1::text').get(),
            'price': response.css('.price::text').get(),
            'description': response.css('.description::text').get(),
            'images': response.css('.gallery img::attr(src)').getall(),
            'url': response.url
        }
```

#### 用Cursor优化详情页爬取：
选中代码，按`Cmd+K`，输入："添加异常处理，详情页解析失败时记录日志"

### 3. 使用response.follow()（20分钟）
#### 理解response.follow()优势：
```python
# 方法1：scrapy.Request（需要手动构造URL）
next_page = response.css('a.next::attr(href)').get()
if next_page:
    next_url = response.urljoin(next_page)  # 需要手动拼接URL
    yield scrapy.Request(url=next_url, callback=self.parse)

# 方法2：response.follow（自动处理相对URL）
next_page = response.css('a.next::attr(href)').get()
if next_page:
    yield response.follow(next_page, callback=self.parse)  # 自动处理URL

# 方法3：直接传选择器（更简洁）
yield response.follow(response.css('a.next'), callback=self.parse)
```

#### 创建 `day6/follow_demo.py` 练习：
```python
from scrapy.selector import Selector

html = """
<div>
    <a href="/page/2/" class="next">下一页</a>
    <a href="/product/1">商品1</a>
</div>
"""

selector = Selector(text=html)

# 模拟response.follow
next_link = selector.css('a.next')
print(f"下一页链接：{next_link.attrib.get('href', '')}")

product_link = selector.css('a[href*="product"]')
print(f"商品链接：{product_link.attrib.get('href', '')}")
```

### 4. 实战：爬取商品详情（30分钟）
#### 创建完整爬虫 `day6/product_detail_spider.py`：
```python
import scrapy

class ProductDetailSpider(scrapy.Spider):
    name = "product_detail"
    start_urls = ["http://quotes.toscrape.com/"]  # 示例网站

    def parse(self, response):
        # 从列表页提取所有详情页链接
        for quote in response.css('div.quote'):
            # 这里只爬取列表页信息作为示例
            yield {
                'text': quote.css('span.text::text').get(),
                'author': quote.css('small.author::text').get(),
                'tags': quote.css('div.tags a.tag::text').getall(),
            }

        # 翻页
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    # 如果有详情页，可以这样处理
    # def parse_detail(self, response):
    #     yield {
    #         'title': response.css('h1::text').get(),
    #         'content': response.css('.content::text').get(),
    #     }
```

#### 用AI生成多级爬取示例：
通义千问 Prompt：
```
请生成一个完整的Scrapy多级爬取示例：
1. 列表页爬取文章标题和链接
2. 跟踪到详情页爬取完整内容
3. 使用meta传递列表页数据
4. 添加翻页逻辑

假设网站结构：列表页.article-item，详情页.article-content。
给出完整代码。
```

### 5. 处理请求参数（20分钟）
#### 处理POST请求：
```python
import scrapy
import json

class PostSpider(scrapy.Spider):
    name = "post_demo"

    def start_requests(self):
        # 发送POST请求
        url = "http://httpbin.org/post"
        payload = {'key1': 'value1', 'key2': 'value2'}
        headers = {'Content-Type': 'application/json'}

        yield scrapy.Request(
            url=url,
            method='POST',
            body=json.dumps(payload),
            headers=headers,
            callback=self.parse_post
        )

    def parse_post(self, response):
        yield json.loads(response.text)
```

#### 用AI生成请求参数处理：
通义千问 Prompt：
```
请生成Scrapy处理不同请求类型的代码：
1. GET请求带查询参数（?key=value）
2. POST请求发送JSON数据
3. PUT请求更新数据
4. 添加自定义Headers（User-Agent/Cookie）

给出完整示例代码。
```

### 6. 整理多级爬取笔记（15分钟）
#### 创建 `day6/多级爬取笔记.md`：
```markdown
# 翻页与多级爬取学习笔记（Day 6）

## 翻页逻辑
1. **CSS选择器**：`response.css('li.next a::attr(href)').get()`
2. **response.follow()**：自动处理相对URL，更简洁
3. **scrapy.Request()**：手动构造请求，更灵活

## 多级爬取流程
```
列表页（parse）
  ↓ 提取详情页链接
  ↓ response.follow(callback=parse_detail)
详情页（parse_detail）
  ↓ 提取详情数据
  ↓ 返回Item
```

## meta传递数据
- **作用**：在请求间传递数据（如列表页标题→详情页）
- **使用**：`meta={'key': value}`
- **读取**：`response.meta.get('key')`

## 今日代码
- electronics_detail.py：列表+详情页爬取
- follow_demo.py：response.follow练习
- product_detail_spider.py：完整示例
- post_demo.py：POST请求示例

## AI工具使用记录
- 通义千问：生成翻页逻辑、多级爬取示例
- Cursor：优化详情页爬取，添加异常处理
```

## 今日交付物清单
1. **翻页爬虫** - electronics_detail.py（含翻页逻辑）
2. **详情页爬虫** - product_detail_spider.py（多级爬取）
3. **follow示例** - follow_demo.py（response.follow练习）
4. **POST请求示例** - post_demo.py（处理请求参数）
5. **多级爬取笔记** - 多级爬取笔记.md
6. **爬取数据** - products_with_detail.json（如果成功）
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中爬虫代码，按`Cmd+K`输入"添加翻页限制，最多5页"
- **通义千问**："生成多级爬取练习题2道，含答案"
- **Claude API**："基于以下爬取需求，生成完整Scrapy爬虫代码"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| 翻页不生效 | 检查next_page是否为None，URL是否完整 |
| 详情页无数据 | 检查详情页选择器，用浏览器开发者工具验证 |
| meta数据丢失 | 确保meta是字典格式，使用`response.meta.get()`安全读取 |
| response.follow报错 | 确保传入的是选择器或URL字符串，不是列表 |

## 明日预告
明天将进行第一周总结，完成第一个完整爬虫项目，生成爬取报告。

---
**今日总结**：（完成后填写）
- 翻页逻辑理解了吗？
- 多级爬取成功了吗？
- response.follow()会用吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `electronics_detail.py` (翻页) | `scrapy_project/scrapy_project/spiders/__init__.py` (BooksSpider) | `response.follow(next_page, self.parse)` 翻页逻辑 |
| `product_detail_spider.py` | `scrapy_project/scrapy_project/spiders/__init__.py` (BooksSpider) | 列表→详情：`response.follow(detail_link, callback=self.parse_detail)` |
| `follow_demo.py` | `scrapy_project/scrapy_project/spiders/__init__.py` (内联) | response.follow 实际使用示例 |
| `post_demo.py` | 无直接文件 | POST 请求风格由 `main.py` 中 requests.get 覆盖 |
