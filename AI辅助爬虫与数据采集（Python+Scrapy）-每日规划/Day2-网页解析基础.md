# Day 2：网页解析基础

## 今日目标
安装BeautifulSoup4，用AI解析HTML结构，实战爬取静态网页，用AI提取目标数据。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 安装BeautifulSoup4和lxml解析器
- [x] 用AI理解HTML解析原理
- [x] 使用BeautifulSoup解析HTML
- [x] 用CSS选择器和XPath提取数据
- [x] 实战：爬取静态网页（测试站点）
- [x] 用AI优化解析逻辑
- [x] 整理解析学习笔记

## 详细步骤

### 1. 安装BeautifulSoup4（10分钟）
#### 终端执行：
```bash
pip install beautifulsoup4 lxml
# 验证安装
python -c "from bs4 import BeautifulSoup; print('BeautifulSoup4 安装成功')"
```

#### 解决安装慢（国内镜像）：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple beautifulsoup4 lxml
```

### 2. 用AI理解HTML解析（25分钟）
#### 通义千问 Prompt：
```
我是网页解析零基础，请用生活化例子解释：
1. BeautifulSoup是什么？（像剪刀，能剪下网页的特定部分）
2. 解析器：lxml（快）、html.parser（内置）
3. 查找元素：find()（找第一个）、find_all()（找所有）
4. CSS选择器：.class、#id、tag（像GPS定位元素）

请用小白能理解的语言，每个概念配一个代码示例。
```

#### 创建 `day2/parse_basics.py` 跟着练习：
```python
from bs4 import BeautifulSoup

# 示例HTML
html_doc = """
<html>
<head><title>商品列表</title></head>
<body>
    <div class="products">
        <div class="product">
            <a href="/product/1" class="title">商品1</a>
            <span class="price">¥100</span>
        </div>
        <div class="product">
            <a href="/product/2" class="title">商品2</a>
            <span class="price">¥200</span>
        </div>
    </div>
</body>
</html>
"""

# 创建BeautifulSoup对象
soup = BeautifulSoup(html_doc, 'lxml')

# 1. 查找标题
title = soup.find('title').text
print(f"网页标题：{title}")

# 2. 查找所有商品
products = soup.find_all('div', class_='product')
print(f"\n找到 {len(products)} 个商品：")

for product in products:
    # 使用CSS选择器
    title = product.select_one('.title').text
    price = product.select_one('.price').text
    link = product.select_one('.title')['href']
    print(f"  - {title}：{price}（链接：{link}）")
```

### 3. 实战：爬取静态网页（30分钟）
#### 使用测试网站 httpbin.org/html：
```python
import requests
from bs4 import BeautifulSoup

# 获取网页内容
url = "https://httpbin.org/html"
print(f"正在爬取：{url}")
response = requests.get(url)
print(f"状态码：{response.status_code}")

# 解析HTML
soup = BeautifulSoup(response.text, 'lxml')

# 提取H1标题
h1 = soup.find('h1')
print(f"\nH1标题：{h1.text if h1 else '未找到'}")

# 提取所有链接
links = soup.find_all('a')
print(f"\n找到 {len(links)} 个链接：")
for link in links[:5]:  # 只显示前5个
    href = link.get('href', '')
    text = link.text.strip()
    print(f"  - {text}：{href}")
```

#### 用Cursor生成更多解析代码：
选中代码，按`Cmd+K`，输入："添加异常处理，提取所有图片链接（img标签的src属性）"

### 4. 使用CSS选择器和XPath（25分钟）
#### 创建 `day2/selectors_demo.py`：
```python
from bs4 import BeautifulSoup

html = """
<div class="container">
    <ul id="product-list">
        <li class="item"><span class="name">商品A</span><span class="price">¥100</span></li>
        <li class="item"><span class="name">商品B</span><span class="price">¥200</span></li>
        <li class="item"><span class="name">商品C</span><span class="price">¥300</span></li>
    </ul>
</div>
"""

soup = BeautifulSoup(html, 'lxml')

# 1. CSS选择器
print("CSS选择器示例：")
print("1. 所有商品名：")
names = soup.select('.name')
for name in names:
    print(f"  - {name.text}")

print("\n2. 商品列表中所有价格：")
prices = soup.select('#product-list .price')
for price in prices:
    print(f"  - {price.text}")

# 2. 组合选择器
print("\n3. 第一个商品：")
first_item = soup.select_one('.item')
if first_item:
    name = first_item.select_one('.name').text
    price = first_item.select_one('.price').text
    print(f"  - {name}：{price}")

# 3. XPath（需要lxml库）
print("\nXPath示例（使用lxml）：")
from lxml import etree
tree = etree.HTML(html)
names_xpath = tree.xpath('//span[@class="name"]/text()')
print(f"  商品名：{names_xpath}")
```

#### 用AI生成选择器练习：
通义千问 Prompt：
```
请生成HTML代码示例，包含：
1. 嵌套div结构
2. 带class和id的元素
3. 列表和表格

然后给出对应的CSS选择器和XPath，提取特定内容。
```

### 5. 实战：爬取豆瓣电影Top250（30分钟）
#### 创建 `day2/douban_top250.py`：
```python
import requests
from bs4 import BeautifulSoup
import time

def fetch_douban_top250():
    """爬取豆瓣电影Top250（示例，请遵守robots.txt）"""
    base_url = "https://movie.douban.com/top250"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    movies = []
    for page in range(0, 2):  # 只爬取前2页示例
        url = f"{base_url}?start={page*25}"
        print(f"正在爬取：{url}")

        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"  请求失败，状态码：{response.status_code}")
                continue

            soup = BeautifulSoup(response.text, 'lxml')
            items = soup.select('.item')

            for item in items:
                title = item.select_one('.title').text.strip()
                rating = item.select_one('.rating_num').text.strip()
                movies.append({'title': title, 'rating': rating})
                print(f"  - {title}：{rating}")

            # 礼貌性延迟
            time.sleep(2)

        except Exception as e:
            print(f"  爬取失败：{e}")

    return movies

if __name__ == '__main__':
    print("开始爬取豆瓣电影Top250...")
    movies = fetch_douban_top250()
    print(f"\n共爬取 {len(movies)} 部电影")
```

#### 用AI优化爬虫：
通义千问 Prompt：
```
请优化豆瓣电影爬虫代码，要求：
1. 添加robots.txt检查
2. 添加更多异常处理
3. 使用代理IP（可选）
4. 保存结果为JSON文件

请给出完整优化代码。
```

### 6. 整理学习笔记（15分钟）
#### 创建 `day2/解析学习笔记.md`：
```markdown
# 网页解析学习笔记（Day 2）

## BeautifulSoup核心概念
1. **BeautifulSoup对象**：包装HTML文档，提供解析方法
2. **解析器**：lxml（快）、html.parser（内置）、html5lib（最严格）
3. **查找方法**：find()、find_all()、select()（CSS选择器）

## CSS选择器速查
| 选择器 | 含义 | 示例 |
|--------|------|------|
| .class | 类选择器 | `.price` 选择所有class="price"的元素 |
| #id | ID选择器 | `#product-list` 选择id="product-list"的元素 |
| tag | 标签选择器 | `div` 选择所有div标签 |
| parent > child | 子元素 | `.product > .title` |

## 常用提取方法
- `element.text`：获取文本内容
- `element['attribute']`：获取属性值
- `element.get('attribute', '')`：安全获取属性值

## 今日代码
- parse_basics.py：基础解析示例
- selectors_demo.py：CSS选择器与XPath
- douban_top250.py：实战爬取示例

## AI工具使用记录
- 通义千问：解释解析原理，生成选择器练习
- Cursor：优化爬虫代码，添加异常处理
```

## 今日交付物清单
1. **BeautifulSoup安装截图** - 终端显示成功信息
2. **基础解析脚本** - parse_basics.py
3. **选择器示例** - selectors_demo.py
4. **豆瓣爬虫** - douban_top250.py（示例）
5. **解析学习笔记** - 解析学习笔记.md
6. **爬取结果** - movies.json（如果成功）
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中解析代码，按`Cmd+K`输入"添加更多提取字段，如导演、年份"
- **通义千问**："生成BeautifulSoup练习题5道，含答案，适合零基础"
- **Claude API**："基于以下HTML，生成完整解析代码，提取所有商品信息"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| BeautifulSoup安装失败 | 用国内镜像：`pip install -i https://pypi.tuna.tsinghua.edu.cn/simple beautifulsoup4` |
| 解析器报错 | 安装lxml：`pip install lxml`，或使用内置`html.parser` |
| 找不到元素 | 检查选择器是否正确，用浏览器开发者工具查看 |
| 豆瓣访问403 | 添加User-Agent，遵守robots.txt，控制爬取频率 |

## 明日预告
明天将学习Scrapy入门，安装Scrapy框架，创建第一个Scrapy项目。

---
**今日总结**：（完成后填写）
- BeautifulSoup安装成功了吗？
- 能解析简单HTML了吗？
- 实战爬取成功了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `parse_basics.py` / `selectors_demo.py` | `examples/02_beautifulsoup_parse.py` | BeautifulSoup 解析 + CSS选择器 + meta 提取 + 纯文本清洗 |
| `douban_top250.py` | `examples/02_beautifulsoup_parse.py` (概念原型) | 使用 httpbin.org/html 替代豆瓣做静态解析演示 |
