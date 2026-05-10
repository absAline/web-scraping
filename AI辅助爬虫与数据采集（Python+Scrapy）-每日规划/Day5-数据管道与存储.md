# Day 5：数据管道与存储

## 今日目标
实现Pipeline数据处理，存储到JSON/CSV/SQLite，用AI生成数据清洗规则，实战完整爬取流程。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 理解Pipeline作用（数据清洗/验证/存储）
- [x] 实现自定义Pipeline（去重/清洗）
- [x] 存储到JSON文件（-o output.json）
- [x] 存储到CSV文件（自定义Pipeline）
- [x] 存储到SQLite数据库（SQLAlchemy）
- [x] 用AI生成数据清洗规则
- [x] 整理Pipeline学习笔记

## 详细步骤

### 1. 理解Pipeline作用（20分钟）
#### 通义千问 Prompt：
```
我是Scrapy零基础，请用生活化例子解释Pipeline：
1. Pipeline是什么？（像流水线，处理爬取的数据）
2. 常见操作：清洗（去空格）、验证（必填字段）、存储（到文件/数据库）
3. 执行顺序：按数字从小到大（1→2→3）
4. 如何启用：在settings.py中配置

请用小白能理解的语言，配一个简单例子。
```

#### 创建 `day5/pipeline_basics.md`：
```markdown
# Pipeline学习笔记（Day 5）

## 核心概念
- **Pipeline**：数据处理流水线，每个Pipeline是一个类
- **process_item()**：处理每个Item的方法
- **open_spider()**：爬虫启动时执行（如连接数据库）
- **close_spider()**：爬虫关闭时执行（如关闭数据库）

## 执行顺序
```python
# settings.py中配置
ITEM_PIPELINES = {
    'myproject.pipelines.CleanPipeline': 300,  # 先清洗
    'myproject.pipelines.ValidatePipeline': 400,  # 再验证
    'myproject.pipelines.SavePipeline': 500,  # 最后存储
}
# 数字越小，越早执行（300→400→500）
```

## 常见Pipeline类型
| Pipeline | 作用 | 生活例子 |
|----------|------|----------|
| 清洗Pipeline | 去空格、格式化 | 洗菜（去掉泥土） |
| 验证Pipeline | 检查必填字段 | 质检（检查是否合格） |
| 存储Pipeline | 保存到文件/数据库 | 装箱（送去仓库） |
```

### 2. 实现自定义Pipeline（30分钟）
#### 修改 `myfirst_spider/pipelines.py`：
```python
import json
import csv
import sqlite3
from itemadapter import ItemAdapter

class CleanPipeline:
    """清洗Pipeline：去除空格、格式化价格"""
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        # 清洗标题：去空格、换行
        if adapter.get('title'):
            adapter['title'] = adapter['title'].strip().replace('\n', '')

        # 清洗价格：去除¥符号，转为float
        if adapter.get('price'):
            price_str = adapter['price'].replace('¥', '').replace(',', '')
            try:
                adapter['price'] = float(price_str)
            except:
                adapter['price'] = 0.0

        return item

class ValidatePipeline:
    """验证Pipeline：检查必填字段"""
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        # 检查标题是否存在
        if not adapter.get('title'):
            # 丢弃该Item
            from scrapy.exceptions import DropItem
            raise DropItem("Missing title")
        return item

class JsonWriterPipeline:
    """存储到JSON文件"""
    def open_spider(self, spider):
        self.file = open('products.json', 'w', encoding='utf-8')

    def process_item(self, item, spider):
        line = json.dumps(ItemAdapter(item).asdict(), ensure_ascii=False) + "\n"
        self.file.write(line)
        return item

    def close_spider(self, spider):
        self.file.close()

class CsvWriterPipeline:
    """存储到CSV文件"""
    def open_spider(self, spider):
        self.file = open('products.csv', 'w', encoding='utf-8', newline='')
        self.writer = csv.writer(self.file)
        self.writer.writerow(['title', 'price', 'link'])  # 表头

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.writer.writerow([
            adapter.get('title', ''),
            adapter.get('price', ''),
            adapter.get('link', '')
        ])
        return item

    def close_spider(self, spider):
        self.file.close()

class SqlitePipeline:
    """存储到SQLite数据库"""
    def open_spider(self, spider):
        self.conn = sqlite3.connect('products.db')
        self.cursor = self.conn.cursor()
        # 创建表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                price REAL,
                link TEXT
            )
        ''')
        self.conn.commit()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.cursor.execute('''
            INSERT INTO products (title, price, link)
            VALUES (?, ?, ?)
        ''', (
            adapter.get('title', ''),
            adapter.get('price', 0.0),
            adapter.get('link', '')
        ))
        self.conn.commit()
        return item

    def close_spider(self, spider):
        self.conn.close()
```

### 3. 配置settings.py启用Pipeline（15分钟）
#### 修改 `myfirst_spider/settings.py`：
```python
# 启用Pipeline（数字越小越先执行）
ITEM_PIPELINES = {
    'myfirst_spider.pipelines.CleanPipeline': 300,
    'myfirst_spider.pipelines.ValidatePipeline': 400,
    'myfirst_spider.pipelines.JsonWriterPipeline': 500,
    # 'myfirst_spider.pipelines.CsvWriterPipeline': 600,
    # 'myfirst_spider.pipelines.SqlitePipeline': 700,
}
```

#### 用Cursor优化配置：
选中配置，按`Cmd+K`，输入："添加注释，说明每个Pipeline的作用和执行顺序"

### 4. 存储到不同格式（25分钟）
#### 运行爬虫测试JSON存储：
```bash
cd myfirst_spider
scrapy crawl electronics -o products.json
```

#### 用AI生成存储对比：
通义千问 Prompt：
```
请对比Scrapy数据存储方式，要求：
1. JSON vs CSV vs SQLite：适用场景、优缺点
2. 何时用文件存储（-o参数），何时用Pipeline
3. SQLite vs MySQL：零基础选哪个？

请用表格对比，小白能理解。
```

### 5. 用AI生成数据清洗规则（20分钟）
#### 通义千问 Prompt：
```
请为电商商品数据生成清洗规则文档，包含：
1. 标题清洗：去空格、换行、HTML标签
2. 价格清洗：去除¥/,，转为float
3. 链接清洗：补全为完整URL
4. 去重规则：基于标题+价格

请用Markdown格式，适合放在项目文档中。
```

保存为 `day5/清洗规则.md`

### 6. 实战：完整爬取流程（20分钟）
#### 创建完整的 `day5/full_pipeline_demo.py`（模拟）：
```python
# 这是一个模拟完整流程的示例
# 1. Spider爬取数据 → 2. CleanPipeline清洗 → 3. ValidatePipeline验证 → 4. JsonWriterPipeline存储

print("完整爬取流程：")
print("1. Spider爬取商品列表页")
print("   → 提取：标题、价格、链接")
print("2. CleanPipeline清洗数据")
print("   → 标题去空格、价格转数字")
print("3. ValidatePipeline验证")
print("   → 检查标题是否存在，否则丢弃")
print("4. JsonWriterPipeline存储")
print("   → 保存到products.json")
print("\n✅ 流程完成！")
```

## 今日交付物清单
1. **Pipeline学习笔记** - pipeline_basics.md
2. **Pipeline实现** - pipelines.py（5个Pipeline）
3. **settings配置** - settings.py（启用Pipeline）
4. **清洗规则文档** - 清洗规则.md（AI生成）
5. **完整流程示例** - full_pipeline_demo.py
6. **存储数据** - products.json/products.csv/products.db
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中Pipeline代码，按`Cmd+K`输入"添加错误处理，记录日志"
- **通义千问**："生成Pipeline练习题3道，含答案，适合零基础"
- **Claude API**："基于以下数据，生成数据质量报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| Pipeline不生效 | 检查settings.py中的ITEM_PIPELINES配置，数字越小越先执行 |
| 数据未存储 | 检查文件权限，或查看close_spider是否正确关闭文件 |
| 中文乱码 | CSV/JSON文件使用`encoding='utf-8'` |
| SQLite表不存在 | 检查create table语句，或删除.db文件重新运行 |

## 明日预告
明天将学习翻页与多级爬取，实现列表页→详情页的爬取逻辑。

---
**今日总结**：（完成后填写）
- Pipeline理解了吗？
- 能实现自定义Pipeline了吗？
- 数据存储成功了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `pipelines.py` (5个Pipeline) | `scrapy_project/scrapy_project/pipelines.py` | 去重管线 / JSON写入器 / SQLite写入器（3 条实际管线） |
| `settings.py` 管线配置 | `scrapy_project/scrapy_project/settings.py` | `ITEM_PIPELINES` 激活 DuplicatesPipeline(100) → JsonWriterPipeline(200) → SqlitePipeline(300) |
| `data/` 输出 | `data/*.json` / `data/*.csv` | 价格监控输出示例（price_report_*.json/csv） |
