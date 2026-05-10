# Day 1：Python复习 + HTTP基础

## 今日目标
复习Python基础（项目5内容），用AI理解HTTP协议，发送第一个HTTP请求，理解网页结构。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 复习Python基础（变量、循环、函数）
- [x] 用AI理解HTTP协议（请求/响应、方法、状态码）
- [x] 用AI理解网页结构（HTML/CSS/JS）
- [x] 安装Requests库
- [x] 发送第一个HTTP请求（GET）
- [x] 解析响应内容（状态码、Headers、Body）
- [x] 整理学习笔记

## 详细步骤

### 1. Python基础复习（20分钟）
#### 快速回顾项目5的Day1内容：
```python
# 变量与数据类型
name = "爬虫学习"
count = 10
prices = [100, 200, 300]
info = {"name": "商品", "price": 100}

# 循环
for i in range(5):
    print(f"第{i+1}次爬取")

# 函数
def fetch_url(url):
    print(f"正在爬取：{url}")
    return "内容"

print(fetch_url("https://example.com"))
```

#### 用AI快速复习：
通义千问 Prompt：
```
我是Python零基础，已经学完基础语法。请帮我快速复习：
1. 变量与数据类型（str/int/float/list/dict）
2. 条件判断（if/else）
3. 循环（for/while）
4. 函数定义（def）

每个给一个简单例子，适合爬虫场景。
```

### 2. 理解HTTP协议（25分钟）
#### 通义千问 Prompt：
```
我是爬虫零基础，请用生活化例子解释HTTP协议：
1. 请求（Request）：像寄信，包含地址（URL）、内容（Body）、邮票（Headers）
2. 响应（Response）：像回信，包含内容（HTML）、状态码（是否成功）
3. 请求方法：GET（查）、POST（提交）、PUT（改）、DELETE（删）
4. 状态码：200（成功）、404（未找到）、500（服务器错误）

请用小白能理解的语言，避免专业术语。
```

#### 创建 `day1/http_notes.md`：
```markdown
# HTTP协议学习笔记（Day 1）

## 核心概念
1. **URL**：统一资源定位符，如 https://example.com/path?query=1
2. **请求方法**：GET（获取）、POST（提交）、PUT（修改）、DELETE（删除）
3. **状态码**：200 OK、404 Not Found、500 Internal Server Error
4. **Headers**：请求头/响应头，包含User-Agent、Cookies等信息

## 爬虫常用状态码
| 状态码 | 含义 | 爬虫应对 |
|--------|------|----------|
| 200 | 成功 | 正常处理响应 |
| 403 | 禁止访问 | 添加Headers、使用代理 |
| 404 | 页面不存在 | 跳过或记录错误 |
| 500 | 服务器错误 | 重试或延迟爬取 |

## 网页结构
- **HTML**：网页骨架（标签、属性、内容）
- **CSS**：网页样式（颜色、布局）
- **JavaScript**：网页交互（动态加载、AJAX请求）
```

### 3. 理解网页结构（25分钟）
#### 通义千问 Prompt：
```
请解释网页的HTML结构，用生活化例子：
1. HTML标签：像盒子套盒子（div > p > span）
2. 常用标签：a（链接）、img（图片）、div（区块）、table（表格）
3. 属性：href（链接地址）、src（图片地址）、class（样式类）
4. 选择器：CSS选择器（.class、#id、tag）

请用小白能理解的语言，并给出HTML示例。
```

#### 示例HTML结构：
```html
<!DOCTYPE html>
<html>
<head>
    <title>商品列表</title>
</head>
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
```

### 4. 安装Requests库（10分钟）
#### 终端执行：
```bash
pip install requests
# 验证安装
python -c "import requests; print(requests.__version__)"
# 应显示 2.28.x 或更高
```

#### 解决安装慢（国内镜像）：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple requests
```

### 5. 发送第一个HTTP请求（30分钟）
#### 创建 `day1/first_request.py`：
```python
import requests

# 发送GET请求
url = "https://httpbin.org/get"  # 测试网站
print(f"正在请求：{url}")
response = requests.get(url)

# 查看响应信息
print("\n响应状态码：", response.status_code)
print("响应Headers：")
for key, value in response.headers.items():
    print(f"  {key}: {value}")

print("\n响应内容（前200字符）：")
print(response.text[:200])

# 检查请求是否成功
if response.status_code == 200:
    print("\n✅ 请求成功！")
else:
    print(f"\n❌ 请求失败，状态码：{response.status_code}")
```

#### 用Cursor优化代码：
选中代码，按`Cmd+K`，输入："添加异常处理（try-except），添加超时设置"

### 6. 解析响应内容（20分钟）
#### 创建 `day1/parse_response.py`：
```python
import requests
import json

# 请求测试网站
response = requests.get("https://httpbin.org/get")

# 1. 查看响应内容（字符串）
print("响应内容类型：", type(response.text))
print("前100字符：", response.text[:100])

# 2. 如果响应是JSON，可以直接解析
if 'application/json' in response.headers.get('Content-Type', ''):
    data = response.json()  # 自动解析为字典
    print("\nJSON解析结果：")
    print(json.dumps(data, indent=2, ensure_ascii=False))

# 3. 查看响应编码
print("\n响应编码：", response.encoding)

# 4. 查看请求信息
print("\n请求的URL：", response.url)
print("请求方法：", response.request.method)
print("请求Headers：")
for key, value in response.request.headers.items():
    print(f"  {key}: {value}")
```

### 7. 整理学习笔记（15分钟）
#### 创建 `day1/学习笔记.md`：
```markdown
# Day 1 学习笔记：Python复习 + HTTP基础

## Python复习
- 复习了变量、循环、函数
- 巩固了字典和列表操作
- 复习了文件读写（项目5内容）

## HTTP协议
- **请求**：客户端发给服务器的消息
- **响应**：服务器返回的结果
- **方法**：GET（查）、POST（增）、PUT（改）、DELETE（删）
- **状态码**：200成功、404未找到、500服务器错误

## 网页结构
- **HTML**：网页内容（标签、属性）
- **CSS**：样式（颜色、布局）
- **JavaScript**：交互（动态加载）

## Requests库
- `requests.get(url)`：发送GET请求
- `response.status_code`：状态码
- `response.text`：响应内容（字符串）
- `response.json()`：解析JSON响应

## 今日代码
- first_request.py：第一个HTTP请求
- parse_response.py：解析响应内容

## AI工具使用记录
- 通义千问：解释HTTP协议、网页结构
- Cursor：优化请求代码，添加异常处理
```

## 今日交付物清单
1. **Python复习笔记** - Python复习笔记.md
2. **HTTP学习笔记** - http_notes.md
3. **第一个请求脚本** - first_request.py
4. **解析响应脚本** - parse_response.py
5. **学习笔记** - 学习笔记.md
6. **Requests安装截图** - 终端显示版本号
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **通义千问**："用生活化例子解释HTTP协议，适合零基础"
- **Cursor**：选中请求代码，按`Cmd+K`输入"添加异常处理和超时"
- **ChatGPT**："HTTP状态码大全，爬虫常用场景"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| Requests安装失败 | 用国内镜像：`pip install -i https://pypi.tuna.tsinghua.edu.cn/simple requests` |
| 请求超时 | 添加`timeout`参数：`requests.get(url, timeout=10)` |
| SSL证书错误 | 添加`verify=False`参数（不推荐，仅测试用） |
| 编码问题 | 设置`response.encoding = 'utf-8'` |

## 明日预告
明天将学习网页解析基础，安装BeautifulSoup4，用AI解析HTML结构，实战爬取静态网页。

---
**今日总结**：（完成后填写）
- Python复习顺利吗？
- HTTP协议理解了吗？
- 第一个请求成功了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `first_request.py` | `examples/01_requests_basics.py` | HTTP 基础 + Requests 五种 demo（GET/Params/Headers/Status/Timeout） |
| `parse_response.py` | `examples/01_requests_basics.py` (内置) | 响应状态码、Headers、URL 解析均在 demo 中演示 |
| `http_notes.md` | 本文件 | HTTP 协议学习笔记（已内嵌在每日规划中） |
