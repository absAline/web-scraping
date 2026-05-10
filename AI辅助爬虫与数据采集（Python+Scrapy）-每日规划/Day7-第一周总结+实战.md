# Day 7：第一周总结 + 实战

## 今日目标
完成第一个完整爬虫项目，爬取电商全站商品，用AI优化性能，生成爬取报告。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 回顾第一周学习内容（Python/HTTP/BS4/Scrapy）
- [x] 完成第一个完整爬虫项目（电商商品）
- [x] 用AI优化爬虫性能（并发/延迟）
- [x] 生成爬取报告（数量/速度/状态）
- [x] 准备第二周学习内容
- [x] 整理第一周学习笔记

## 详细步骤

### 1. 回顾第一周内容（20分钟）
#### 创建 `day7/week1_review.md`：
```markdown
# 第一周学习回顾（Day 1-7）

## 学习成果
| 天数 | 主题 | 核心技能 | 交付物 | 掌握度 |
|------|------|----------|------------|--------|
| Day 1 | Python复习+HTTP基础 | Requests、HTTP协议 | first_request.py | ⭐⭐⭐⭐ (4/5) |
| Day 2 | 网页解析基础 | BeautifulSoup、CSS/XPath | douban_top250.py | ⭐⭐⭐ (3/5) |
| Day 3 | Scrapy入门 | Spider、Item、Selector | quotes_spider.py | ⭐⭐⭐ (3/5) |
| Day 4 | Scrapy核心组件 | Selector、Item定义 | electronics_spider.py | ⭐⭐⭐ (3/5) |
| Day 5 | 数据管道与存储 | Pipeline、JSON/CSV/SQLite | pipelines.py | ⭐⭐⭐ (3/5) |
| Day 6 | 翻页与多级爬取 | response.follow、meta传递 | product_detail_spider.py | ⭐⭐⭐ (3/5) |

## 核心概念掌握清单
✅ HTTP协议（请求/响应、状态码、Headers）
✅ BeautifulSoup解析（find/find_all、CSS选择器）
✅ Scrapy框架（Spider、Item、Pipeline）
✅ Selector（CSS/XPath、get/getall）
✅ Pipeline（清洗、验证、存储）
✅ 翻页逻辑（response.follow、下一页）
✅ 多级爬取（列表页→详情页、meta传递）

## 遇到的问题与解决
1. **问题**：BeautifulSoup找不到元素
   **解决**：用浏览器开发者工具检查选择器，或换XPath

2. **问题**：Scrapy爬虫无数据
   **解决**：检查allowed_domains，确保start_urls正确

3. **问题**：Pipeline不生效
   **解决**：检查settings.py中ITEM_PIPELINES配置

## AI工具使用统计
- 通义千问：约20次（解释概念、生成代码、生成规则）
- Cursor：约40次（生成爬虫、修复错误、优化逻辑）
- Claude API：约5次（生成爬取报告）
```

### 2. 完成第一个完整爬虫项目（40分钟）
#### 创建 `day7/full_ecommerce_spider.py`：
```python
import scrapy
import time

class FullEcommerceSpider(scrapy.Spider):
    name = "full_ecommerce"
    allowed_domains = ["example.com"]  # 替换为实际域名
    start_urls = ["http://example.com/products"]

    custom_settings = {
        'DOWNLOAD_DELAY': 1,  # 礼貌性延迟1秒
        'CONCURRENT_REQUESTS': 8,  # 并发数
        'LOG_LEVEL': 'INFO',
    }

    def parse(self, response):
        """解析商品列表页"""
        # 提取商品列表
        products = response.css('div.product-item')
        self.logger.info(f"在 {response.url} 找到 {len(products)} 个商品")

        for product in products:
            # 提取列表页信息
            item = {
                'title': product.css('h3 a::text').get(),
                'price': product.css('.price::text').get(),
                'link': product.css('h3 a::attr(href)').get(),
            }

            # 跟踪到详情页
            if item['link']:
                yield response.follow(
                    item['link'],
                    callback=self.parse_detail,
                    meta={'item': item}
                )

        # 翻页
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            self.logger.info(f"翻到下一页：{next_page}")
            yield response.follow(next_page, callback=self.parse)

    def parse_detail(self, response):
        """解析商品详情页"""
        item = response.meta['item']

        # 补充详情页信息
        item['description'] = response.css('.description::text').get()
        item['images'] = response.css('.gallery img::attr(src)').getall()
        item['shop'] = response.css('.shop-name::text').get()

        yield item
```

#### 用AI优化爬虫性能：
通义千问 Prompt：
```
请优化以下Scrapy爬虫，要求：
1. 添加异常处理（请求失败重试）
2. 添加日志打印（爬取进度）
3. 优化并发设置（CONCURRENT_REQUESTS）
4. 添加爬取统计（商品数、失败数）

请给出优化后的完整代码。
```

### 3. 生成爬取报告（25分钟）
#### 创建 `day7/crawl_report.py`：
```python
import json
import os

def generate_crawl_report(json_file):
    """生成爬取报告"""
    if not os.path.exists(json_file):
        print(f"文件不存在：{json_file}")
        return

    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    total = len(data)
    print("=" * 50)
    print("爬取报告")
    print("=" * 50)
    print(f"总商品数：{total}")

    # 统计有价格的商品
    with_price = sum(1 for item in data if item.get('price'))
    print(f"有价格的商品：{with_price}（{with_price/total*100:.1f}%）")

    # 统计有描述的商品
    with_desc = sum(1 for item in data if item.get('description'))
    print(f"有描述的商品：{with_desc}（{with_desc/total*100:.1f}%）")

    # 统计有图片的商品
    with_images = sum(1 for item in data if item.get('images'))
    print(f"有图片的商品：{with_images}（{with_images/total*100:.1f}%）")

    print("=" * 50)

if __name__ == '__main__':
    generate_crawl_report('products.json')
```

### 4. 用AI生成爬取报告（20分钟）
#### 通义千问 Prompt：
```
基于以下爬取数据，生成500字爬取报告，包含：
1. 爬取概况（数量、时间、速度）
2. 数据质量（完整度、缺失率）
3. 优化建议（性能、反爬）
4. 后续分析方向

数据信息：
- 总商品数：XXX
- 有价格：XXX（XX%）
- 有描述：XXX（XX%）
- 有图片：XXX（XX%）

请用专业但易懂的语言。
```

保存为 `day7/爬取报告.md`

### 5. 准备第二周内容（15分钟）
#### 创建 `day7/week2_plan.md`：
```markdown
# 第二周学习计划（Day 8-14）

## 主题：反爬对抗 + 部署上线

### Day 8：反爬基础（Headers与代理）
- 用AI生成随机User-Agent
- 配置免费代理池
- 实战：绕过简单反爬

### Day 9：反爬进阶（Cookies与验证码）
- 用AI处理Cookies/Session
- 简单验证码识别（Tesseract）
- 实战：模拟登录网站

### Day 10：动态网页爬取
- 用Selenium处理JS渲染
- 用AI解析动态内容
- 实战：爬取AJAX加载数据

### Day 11：爬虫部署与调度
- 用Scrapyd部署爬虫
- 配置定时爬取（Cron）
- 实战：每日自动爬取

### Day 12：实战项目（全网价格监控）
- 爬取多平台商品价格
- 用AI实现比价逻辑
- 生成价格趋势报告

### Day 13：项目总结与打包
- 整理14天学习笔记
- 打包所有爬虫脚本
- 撰写项目总结

### Day 14：专栏发布准备
- 扩展为14篇图文教程
- 录制配套视频
- 多平台发布
```

## 今日交付物清单
1. **第一周回顾** - week1_review.md
2. **完整爬虫项目** - full_ecommerce_spider.py（可运行）
3. **爬取报告脚本** - crawl_report.py
4. **爬取报告** - 爬取报告.md（AI生成）
5. **第二周计划** - week2_plan.md
6. **优化代码** - 含性能优化和日志
7. **第一周笔记** - 整合所有学习笔记

## AI工具使用技巧
- **Cursor**：选中完整爬虫，按`Cmd+K`输入"添加爬取统计，输出最终报告"
- **通义千问**："生成爬虫性能优化建议，包含：并发、延迟、重试"
- **Claude API**："基于以下爬取数据，生成专业爬取报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| 爬虫速度慢 | 调整`DOWNLOAD_DELAY`和`CONCURRENT_REQUESTS` |
| 数据不完整 | 检查是否所有页面都爬取了，添加日志 |
| 详情页无数据 | 检查详情页选择器，用response.css()测试 |
| 第二周迷茫 | 按照week2_plan.md执行，每天一个主题 |

## 明日预告
明天将学习反爬基础，用AI生成随机Headers，配置免费代理池。

---
**今日总结**：（完成后填写）
- 完整爬虫跑通了吗？
- 爬取报告满意吗？
- 准备好第二周了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `full_ecommerce_spider.py` | `main.py` (CLI 入口) + `scripts/price_monitor.py` | CLI: `python main.py monitor --query "xxx"` + price_monitor 完整流程 |
| `crawl_report.py` | `scripts/price_monitor.py` (print_comparison) | 价格对比表格输出 + 最低价推荐 |
| `week2_plan.md` | 本文件 | 第二周计划（内嵌） |
| 爬取数据 | `data/price_report_*.json` / `*.csv` | 实际运行输出示例 |
