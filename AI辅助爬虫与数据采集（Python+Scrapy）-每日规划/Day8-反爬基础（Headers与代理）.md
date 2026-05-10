# Day 8：反爬基础（Headers与代理）

## 今日目标
用AI生成随机User-Agent，配置免费代理池，实战绕过简单反爬，用AI测试反爬策略。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 理解反爬基本概念（Headers/代理/Cookies）
- [x] 用AI生成随机User-Agent列表
- [x] 配置和使用免费代理池
- [x] 实战：绕过简单反爬（403错误）
- [x] 用AI测试反爬策略有效性
- [x] 整理反爬基础笔记

## 详细步骤

### 1. 理解反爬基本概念（20分钟）
#### 通义千问 Prompt：
```
我是反爬零基础，请用生活化例子解释：
1. Headers：像门卫检查通行证（User-Agent、Referer）
2. 代理IP：像换马甲，避免被认出
3. Cookies：像会员卡，证明登录过
4. 频率限制：像银行叫号，不能一直插队

请用小白能理解的语言，避免专业术语。
```

#### 创建 `day8/anti_scraping_basics.md`：
```markdown
# 反爬基础学习笔记（Day 8）

## 核心概念
1. **Headers**：HTTP请求头，包含User-Agent（浏览器标识）、Referer（来源页）
2. **代理IP**：中间服务器，隐藏真实IP地址
3. **Cookies**：服务器返回的标识，证明身份/登录状态
4. **频率限制**：网站限制单位时间请求数，防止爬虫

## 常见反爬手段
| 手段 | 应对方法 | 生活例子 |
|------|----------|----------|
| 检查User-Agent | 随机User-Agent | 换衣服，别被认出 |
| IP封禁 | 使用代理池 | 换地址，别被追踪 |
| 登录验证 | 携带Cookies | 出示会员卡 |
| 频率限制 | 添加延迟 | 排队，别插队 |

## 爬虫礼貌原则
1. 遵守robots.txt
2. 控制爬取频率（DOWNLOAD_DELAY）
3. 使用真实User-Agent
4. 不爬取敏感数据
```

### 2. 生成随机User-Agent（25分钟）
#### 创建 `day8/random_useragent.py`：
```python
import random

def get_random_user_agent():
    """生成随机User-Agent"""
    user_agents = [
        # Chrome
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        # Firefox
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0',
        # Safari
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    ]
    return random.choice(user_agents)

# 测试
if __name__ == '__main__':
    for i in range(5):
        ua = get_random_user_agent()
        print(f"{i+1}. {ua[:50]}...")
```

#### 用AI生成更多User-Agent：
通义千问 Prompt：
```
请生成20个真实User-Agent字符串，包含：
1. Chrome（Windows/Mac/Linux）
2. Firefox（各平台）
3. Safari（Mac/iOS）
4. Edge（Windows）

请给出完整的Python列表代码。
```

### 3. 配置免费代理池（30分钟）
#### 创建 `day8/proxy_pool.py`：
```python
import random

def get_free_proxy():
    """获取免费代理（示例使用，实际需从代理网站获取）"""
    # 免费代理列表（示例，可能已失效）
    proxies = [
        None,  # 不用代理
        'http://103.152.220.123:80',
        'http://45.76.149.133:8080',
        # 更多代理...
    ]
    return random.choice(proxies)

def test_proxy(proxy):
    """测试代理是否可用"""
    import requests
    try:
        resp = requests.get('http://httpbin.org/ip',
                         proxies={'http': proxy, 'https': proxy},
                         timeout=5)
        print(f"代理 {proxy} 可用：{resp.json()}")
        return True
    except Exception as e:
        print(f"代理 {proxy} 不可用：{e}")
        return False

if __name__ == '__main__':
    proxy = get_free_proxy()
    print(f"使用代理：{proxy}")
    test_proxy(proxy)
```

#### 用AI优化代理池：
通义千问 Prompt：
```
请优化代理池代码，要求：
1. 从免费代理API获取（如：https://free-proxy-list.net/）
2. 自动测试代理可用性
3. 保存可用代理到文件
4. 随机获取可用代理

请给出完整代码。
```

### 4. 在Scrapy中使用Headers和代理（25分钟）
#### 修改 `myfirst_spider/middlewares.py`：
```python
import random

class RandomUserAgentMiddleware:
    """随机User-Agent中间件"""
    def __init__(self):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Chrome/120.0.0.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Firefox/121.0',
        ]

    def process_request(self, request, spider):
        ua = random.choice(self.user_agents)
        request.headers['User-Agent'] = ua
        spider.logger.info(f"使用User-Agent：{ua[:30]}...")

class ProxyMiddleware:
    """代理中间件"""
    def process_request(self, request, spider):
        # 这里可以接入代理池
        # proxy = get_free_proxy()
        # if proxy:
        #     request.meta['proxy'] = proxy
        pass
```

#### 在 `settings.py` 中启用：
```python
DOWNLOADER_MIDDLEWARES = {
    'myfirst_spider.middlewares.RandomUserAgentMiddleware': 543,
    'myfirst_spider.middlewares.ProxyMiddleware': 544,
}
```

### 5. 实战：绕过简单反爬（30分钟）
#### 创建 `day8/test_anti_scraping.py`：
```python
import requests
import time

def test_without_headers():
    """不带Headers请求"""
    url = "https://httpbin.org/headers"
    try:
        resp = requests.get(url, timeout=5)
        print("不带Headers：")
        print(resp.json())
    except Exception as e:
        print(f"失败：{e}")

def test_with_headers():
    """带Headers请求"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
        'Referer': 'https://www.google.com/',
    }
    url = "https://httpbin.org/headers"
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        print("\n带Headers：")
        print(resp.json())
    except Exception as e:
        print(f"失败：{e}")

def test_with_delay():
    """带延迟请求（礼貌爬取）"""
    urls = ["https://httpbin.org/delay/1"] * 3
    for i, url in enumerate(urls):
        print(f"\n第{i+1}次请求...")
        resp = requests.get(url, timeout=10)
        print(f"状态码：{resp.status_code}")
        time.sleep(2)  # 延迟2秒

if __name__ == '__main__':
    print("测试反爬策略...")
    test_without_headers()
    test_with_headers()
    # test_with_delay()
```

### 6. 用AI测试反爬策略（20分钟）
#### 通义千问 Prompt：
```
请为Scrapy爬虫生成反爬测试代码，要求：
1. 测试不同User-Agent的响应
2. 测试带代理和不带代理
3. 测试请求频率限制（连续请求10次）
4. 生成测试报告

请给出完整测试脚本。
```

#### 创建 `day8/anti_scraping_test.py`：
```python
import scrapy

class AntiTestSpider(scrapy.Spider):
    name = "anti_test"
    start_urls = ["https://httpbin.org/headers"]

    def parse(self, response):
        self.logger.info(f"收到响应：{response.text}")
        yield {'response': response.text}
```

运行：`scrapy crawl anti_test -o test_result.json`

## 今日交付物清单
1. **反爬学习笔记** - anti_scraping_basics.md
2. **随机User-Agent** - random_useragent.py
3. **代理池脚本** - proxy_pool.py
4. **中间件** - middlewares.py（含User-Agent和代理）
5. **实战测试** - test_anti_scraping.py
6. **测试爬虫** - anti_test_spider.py
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中中间件代码，按`Cmd+K`输入"添加代理池，自动切换"
- **通义千问**："生成20个真实User-Agent，包含各浏览器"
- **Claude API**："基于以下反爬测试，生成分析报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| User-Agent无效 | 使用真实浏览器UA，不要被识别为爬虫 |
| 代理连接失败 | 免费代理不稳定，多测试几个或付费代理 |
| 仍然被封 | 增加DOWNLOAD_DELAY，降低CONCURRENT_REQUESTS |
| 测试无响应 | 检查URL是否正确，网站是否有反爬 |

## 明日预告
明天将学习反爬进阶：Cookies与验证码处理。

---
**今日总结**：（完成后填写）
- 反爬概念理解了吗？
- 随机User-Agent生成了吗？
- 代理池配置成功了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `random_useragent.py` / `proxy_pool.py` | `examples/03_anti_scrape.py` | 随机 UA 列表（5 种浏览器）+ 重试 Session + 代理配置 + `@safe_request` 装饰器 |
| `middlewares.py` (User-Agent/代理) | `scrapy_project/scrapy_project/settings.py` (配置) | `RandomUserAgentMiddleware` 引用 + `scrapy_user_agents` 中间件 |
| `test_anti_scraping.py` | `examples/03_anti_scrape.py` (内置 demo) | 3 个 URL 测试 + 延迟 + 错误处理 |
| `anti_test_spider.py` | 无直接文件 | 反爬测试由 `safe_request` 装饰器覆盖 |
