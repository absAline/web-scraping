# Day 4：Scrapy核心组件

## 今日目标
用AI解释Selector/XPath/CSS，实战爬取电商商品列表，实现数据Item定义，用AI优化爬取逻辑。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 用AI深入理解Selector（CSS/XPath）
- [x] 实战：爬取电商商品列表（静态）
- [x] 实现数据Item定义（字段设计）
- [x] 用AI生成XPath选择器
- [x] 处理翻页逻辑（下一页）
- [x] 保存数据到JSON
- [x] 整理Scrapy组件笔记

## 详细步骤

### 1. 用AI学习Selector深入（25分钟）
#### 通义千问 Prompt：
```
我是Scrapy零基础，请深入解释Selector：
1. CSS选择器：.class、#id、tag（与BeautifulSoup对比）
2. XPath选择器：绝对路径、相对路径、谓语条件
3. 提取方法：get()（第一个）、getall()（所有）
4. 高级用法：contains()、starts-with()、text()

请用小白能理解的语言，每个配Scrapy示例。
```

#### 创建 `day4/selector_demo.py` 跟着练习：
```python
from scrapy.selector import Selector

html = """
<div class="products">
    <div class="product" data-id="1">
        <a href="/product/1" class="title">商品1</a>
        <span class="price">¥100</span>
        <span class="sales">销量：500</span>
    </div>
    <div class="product" data-id="2">
        <a href="/product/2" class="title">商品2</a>
        <span class="price">¥200</span>
        <span class="sales">销量：300</span>
    </div>
</div>
"""

selector = Selector(text=html)

# 1. CSS选择器
print("CSS选择器示例：")
titles_css = selector.css('.title::text').getall()
print(f"  商品标题（CSS）：{titles_css}")

# 2. XPath选择器
titles_xpath = selector.xpath('//a[@class="title"]/text()').getall()
print(f"  商品标题（XPath）：{titles_xpath}")

# 3. 提取属性
links = selector.css('.title::attr(href)').getall()
print(f"  商品链接：{links}")

# 4. 高级XPath
# 找data-id为1的商品
product1 = selector.xpath('//div[@data-id="1"]/a/text()').get()
print(f"  data-id=1的商品：{product1}")
```

### 2. 实战：爬取电商商品列表（35分钟）
#### 创建 `day4/electronics_spider.py`：
```python
import scrapy

class ElectronicsSpider(scrapy.Spider):
    name = "electronics"
    allowed_domains = ["example.com"]  # 替换为实际域名
    start_urls = ["http://example.com/electronics"]

    def parse(self, response):
        # 使用CSS选择器提取商品信息
        for product in response.css('div.product-item'):
            yield {
                'title': product.css('h3 a::text').get().strip(),
                'price': product.css('.price::text').get().strip(),
                'link': product.css('h3 a::attr(href)').get(),
                'image': product.css('img::attr(src)').get(),
            }

        # 翻页逻辑
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)
```

#### 用AI生成电商爬虫：
通义千问 Prompt：
```
请为电商网站生成完整Scrapy爬虫，要求：
1. 爬取商品列表页（标题、价格、链接、图片）
2. 翻页逻辑（下一页按钮）
3. 使用Item定义数据结构
4. 保存到JSON文件

假设网站结构：.product-item是每个商品，h3 a是标题，.price是价格。
请给出完整代码。
```

### 3. 定义Item（20分钟）
#### 修改 `myfirst_spider/items.py`：
```python
import scrapy

class ProductItem(scrapy.Item):
    # 定义商品字段
    title = scrapy.Field()
    price = scrapy.Field()
    link = scrapy.Field()
    image = scrapy.Field()
    category = scrapy.Field()
    shop = scrapy.Field()
```

#### 修改Spider使用Item：
```python
import scrapy
from myfirst_spider.items import ProductItem

class ElectronicsSpider(scrapy.Spider):
    name = "electronics"
    start_urls = ["http://example.com/electronics"]

    def parse(self, response):
        for product in response.css('div.product-item'):
            item = ProductItem()
            item['title'] = product.css('h3 a::text').get()
            item['price'] = product.css('.price::text').get()
            item['link'] = product.css('h3 a::attr(href)').get()
            item['image'] = product.css('img::attr(src)').get()
            yield item
```

### 4. 使用XPath优化选择器（25分钟）
#### 通义千问 Prompt：
```
请将以下CSS选择器转换为XPath，并解释差异：
1. .product-item → ?
2. h3 a::text → ?
3. .price::attr(href) → ?

并给出Scrapy中使用XPath的示例代码。
```

#### 修改爬虫使用XPath：
```python
def parse(self, response):
    # 使用XPath
    for product in response.xpath('//div[@class="product-item"]'):
        yield {
            'title': product.xpath('.//h3/a/text()').get(),
            'price': product.xpath('.//span[@class="price"]/text()').get(),
            'link': product.xpath('.//h3/a/@href').get(),
        }
```

### 5. 保存数据到JSON（15分钟）
#### 终端运行：
```bash
cd myfirst_spider
scrapy crawl electronics -o products.json
```

#### 查看结果：
```bash
cat products.json  # Windows: type products.json
```

### 6. 整理组件笔记（15分钟）
#### 创建 `day4/scrapy_组件笔记.md`：
```markdown
# Scrapy核心组件学习笔记（Day 4）

## Selector选择器
| 类型 | 语法 | Scrapy示例 |
|------|------|------------|
| CSS | .class, #id | response.css('.title::text').get() |
| XPath | //tag[@attr="val"] | response.xpath('//a/@href').getall() |

## Item数据定义
- 作用：定义要收集的数据结构（类似字典，但更规范）
- 位置：items.py
- 字段类型：scrapy.Field()

## Spider爬虫
- 作用：定义爬取逻辑（请求哪些URL、如何解析）
- 核心方法：parse()（解析响应）
- 翻页：yield response.follow(next_page, callback=self.parse)

## 今日代码
- selector_demo.py：Selector练习
- electronics_spider.py：电商商品爬虫

## AI工具使用记录
- 通义千问：解释Selector，生成电商爬虫
- Cursor：优化选择器，添加Item定义
```

## 今日交付物清单
1. **Selector练习** - selector_demo.py
2. **电商爬虫** - electronics_spider.py（可运行）
3. **Item定义** - items.py（ProductItem）
4. **爬取数据** - products.json（如果成功）
5. **组件笔记** - scrapy_组件笔记.md
6. **XPath示例** - XPath选择器代码
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中选择器，按`Cmd+K`输入"优化为XPath，解释差异"
- **通义千问**："生成电商爬虫代码，包含翻页和Item定义"
- **Claude API**："基于以下HTML，生成XPath选择器提取商品信息"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| 选择器提取为空 | 用浏览器开发者工具检查，或换用XPath |
| Item字段为None | 检查选择器是否正确，网页结构可能变化 |
| 翻页不生效 | 检查next_page是否为None，URL是否完整 |
| JSON文件乱码 | 添加参数：`-o products.json -s FEED_EXPORT_ENCODING=utf-8` |

## 明日预告
明天将学习数据管道与存储，实现Pipeline处理数据，存储到JSON/CSV/SQLite。

---
**今日总结**：（完成后填写）
- Selector理解了吗？
- 电商爬虫运行成功了吗？
- Item定义清晰吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `selector_demo.py` | `scrapy_project/scrapy_project/spiders/__init__.py` (内联) | CSS / XPath 选择器实际用于 BooksSpider & QuotesSpider |
| `electronics_spider.py` | `scrapy_project/scrapy_project/spiders/__init__.py` (BooksSpider) | 书籍爬虫，含翻页、商品提取 |
| `items.py` (ProductItem) | `scrapy_project/scrapy_project/items.py` | 完整 Item 定义（3 种类型） |
| `settings.py` | `scrapy_project/scrapy_project/settings.py` | 爬虫配置（中间件/管线/并发） |
