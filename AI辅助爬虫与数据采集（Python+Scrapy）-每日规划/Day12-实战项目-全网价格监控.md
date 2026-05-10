# Day 12：实战项目 - 全网价格监控

## 今日目标
爬取多平台商品价格，用AI实现比价逻辑，生成价格趋势报告，用AI生成监控告警。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 设计价格监控爬虫（多平台）
- [x] 用AI生成多平台爬虫代码
- [x] 实现价格比较逻辑
- [x] 生成价格趋势报告
- [x] 用AI生成监控告警（邮件/Webhook）
- [x] 整理价格监控笔记

## 详细步骤

### 1. 设计价格监控爬虫（25分钟）
#### 通义千问 Prompt：
```
我是价格监控零基础，请设计爬虫方案：
1. 爬取目标：京东、淘宝、拼多多（示例）
2. 爬取商品：同一商品在不同平台的价格
3. 定时爬取：每天8:00爬取一次
4. 数据存储：SQLite数据库（商品表、价格表）

请用小白能理解的语言，给出数据库设计（表结构）。
```

#### 创建 `day12/price_monitor_design.md`：
```markdown
# 价格监控爬虫设计（Day 12）

## 数据库设计
```sql
-- 商品表
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    url TEXT,
    platform TEXT,  -- 平台：jd/tb/pdd
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 价格表
CREATE TABLE prices (
    id INTEGER PRIMARY KEY,
    product_id INTEGER,
    price REAL NOT NULL,
    currency TEXT DEFAULT 'CNY',
    available BOOLEAN DEFAULT 1,  -- 是否有货
    crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(product_id) REFERENCES products(id)
);
```

## 爬取流程
```
定时任务（每天8:00）
  ↓
启动爬虫（Scrapy）
  ↓
爬取各平台价格
  ↓
解析价格（XPath/CSS）
  ↓
存入数据库（prices表）
  ↓
生成比价报告
  ↓
如有降价，发送告警
```

## 平台对比
| 平台 | 反爬程度 | 应对方法 |
|------|----------|----------|
| 京东 | 中等 | 需Headers、频率控制 |
| 淘宝 | 高 | 需登录、Cookies |
| 拼多多 | 中等 | 需Headers、代理 |
```

### 2. 用AI生成多平台爬虫（35分钟）
#### 创建 `day12/price_spider.py`（示例）：
```python
import scrapy
import sqlite3
from datetime import datetime

class PriceSpider(scrapy.Spider):
    name = "price_monitor"
    allowed_domains = ["example.com"]  # 替换为实际域名
    start_urls = [
        "http://example.com/product/1",  # 京东示例
        "http://example.com/product/2",  # 淘宝示例
        # 更多商品...
    ]

    custom_settings = {
        'DOWNLOAD_DELAY': 2,  # 礼貌延迟
        'CONCURRENT_REQUESTS': 4,
    }

    def parse(self, response):
        """解析商品页面，提取价格"""
        # 这里需要根据实际网站结构调整选择器
        price_text = response.css('.price::text').get()
        if not price_text:
            self.logger.warning(f"未找到价格：{response.url}")
            return

        # 清洗价格（去除¥/,）
        price = float(price_text.replace('¥', '').replace(',', ''))

        # 保存到数据库
        self.save_price(response.url, price)

        yield {
            'url': response.url,
            'price': price,
            'crawled_at': datetime.now().isoformat()
        }

    def save_price(self, url, price):
        """保存价格到数据库"""
        conn = sqlite3.connect('price_monitor.db')
        cursor = conn.cursor()

        # 查找或插入商品
        cursor.execute('SELECT id FROM products WHERE url = ?', (url,))
        row = cursor.fetchone()

        if row:
            product_id = row[0]
        else:
            # 提取平台（简单示例）
            platform = 'jd' if 'jd.com' in url else 'other'
            cursor.execute('INSERT INTO products (url, platform) VALUES (?, ?)',
                          (url, platform))
            product_id = cursor.lastrowid()

        # 插入价格
        cursor.execute('''
            INSERT INTO prices (product_id, price, crawled_at)
            VALUES (?, ?, ?)
        ''', (product_id, price, datetime.now()))

        conn.commit()
        conn.close()

    def open_spider(self, spider):
        """爬虫启动时，初始化数据库"""
        conn = sqlite3.connect('price_monitor.db')
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT,
                url TEXT UNIQUE,
                platform TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prices (
                id INTEGER PRIMARY KEY,
                product_id INTEGER,
                price REAL NOT NULL,
                currency TEXT DEFAULT 'CNY',
                available BOOLEAN DEFAULT 1,
                crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(product_id) REFERENCES products(id)
            )
        ''')
        conn.commit()
        conn.close()
        self.logger.info("✅ 数据库初始化完成")
```

#### 用Cursor优化爬虫：
选中代码，按`Cmd+K`，输入："添加异常处理，如果价格解析失败记录日志"

### 3. 实现价格比较逻辑（25分钟）
#### 创建 `day12/price_comparison.py`：
```python
import sqlite3
from datetime import datetime, timedelta

def compare_prices(days=7):
    """比较最近N天的价格，找出最低价"""
    conn = sqlite3.connect('price_monitor.db')
    cursor = conn.cursor()

    # 查找最近N天有价格记录的商品
    since = (datetime.now() - timedelta(days=days)).isoformat()
    cursor.execute('''
        SELECT p.name, p.platform, pr.price, pr.crawled_at
        FROM products p
        JOIN prices pr ON p.id = pr.product_id
        WHERE pr.crawled_at >= ?
        ORDER BY p.id, pr.crawled_at DESC
    ''', (since,))

    rows = cursor.fetchall()
    conn.close()

    # 整理数据
    product_prices = {}
    for name, platform, price, crawled_at in rows:
        key = f"{name}-{platform}"
        if key not in product_prices:
            product_prices[key] = {'name': name, 'platform': platform, 'prices': []}
        product_prices[key]['prices'].append({'price': price, 'time': crawled_at})

    # 比较价格
    print(f"最近 {days} 天价格比较：")
    print("=" * 50)
    for key, data in product_prices.items():
        prices = [p['price'] for p in data['prices']]
        if not prices:
            continue
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        print(f"商品：{data['name']}（{data['platform']}）")
        print(f"  最低价：¥{min_price:.2f}")
        print(f"  最高价：¥{max_price:.2f}")
        print(f"  平均价：¥{avg_price:.2f}")
        print()
```

#### 用AI生成比价逻辑：
通义千问 Prompt：
```
请优化价格比较逻辑，要求：
1. 找出每个商品的最低价平台
2. 计算价格趋势（上涨/下跌）
3. 生成比价报告（Markdown格式）
4. 如有降价超过10%，触发告警

给出完整代码。
```

### 4. 生成价格趋势报告（25分钟）
#### 创建 `day12/price_report.py`：
```python
import sqlite3
import json
from datetime import datetime, timedelta

def generate_price_report(product_name=None):
    """生成价格趋势报告"""
    conn = sqlite3.connect('price_monitor.db')
    cursor = conn.cursor()

    if product_name:
        cursor.execute('''
            SELECT p.name, p.platform, pr.price, pr.crawled_at
            FROM products p
            JOIN prices pr ON p.id = pr.product_id
            WHERE p.name LIKE ?
            ORDER BY pr.crawled_at
        ''', (f'%{product_name}%',))
    else:
        cursor.execute('''
            SELECT p.name, p.platform, pr.price, pr.crawled_at
            FROM products p
            JOIN prices pr ON p.id = pr.product_id
            ORDER BY p.name, pr.crawled_at
        ''')

    rows = cursor.fetchall()
    conn.close()

    # 按商品分组
    report = {}
    for name, platform, price, crawled_at in rows:
        if name not in report:
            report[name] = {}
        if platform not in report[name]:
            report[name][platform] = []
        report[name][platform].append({'price': price, 'time': crawled_at})

    # 生成报告
    print("=" * 50)
    print("价格趋势报告")
    print("=" * 50)
    for name, platforms in report.items():
        print(f"\n商品：{name}")
        for platform, prices in platforms.items():
            print(f"  平台：{platform}")
            if prices:
                latest = prices[-1]
                print(f"    最新价格：¥{latest['price']:.2f}（{latest['time']}）")
                if len(prices) > 1:
                    trend = '上涨' if prices[-1]['price'] > prices[0]['price'] else '下跌'
                    print(f"    趋势：{trend}")
    print("=" * 50)

if __name__ == '__main__':
    generate_price_report()  # 所有商品
    # generate_price_report('手机')  # 特定商品
```

### 5. 用AI生成监控告警（20分钟）
#### 通义千问 Prompt：
```
请为价格监控系统生成告警逻辑，要求：
1. 价格下降超过10%：发送邮件告警
2. 价格上升超过20%：记录日志
3. 商品缺货：发送Webhook通知
4. 每日发送价格汇总报告

给出完整代码，包含邮件发送和Webhook调用。
```

#### 创建 `day12/alert.py`（示例）：
```python
import smtplib
from email.mime.text import MIMEText
import requests

def send_email_alert(subject, body, to_addr):
    """发送邮件告警"""
    # 配置（实际需要填写）
    from_addr = 'your_email@example.com'
    password = 'your_password'
    smtp_server = 'smtp.example.com'

    msg = MIMEText(body, 'plain', 'utf-8')
    msg['From'] = from_addr
    msg['To'] = to_addr
    msg['Subject'] = subject

    try:
        server = smtplib.SMTP(smtp_server, 587)
        server.starttls()
        server.login(from_addr, password)
        server.send_message(msg)
        server.quit()
        print(f"✅ 邮件告警已发送到 {to_addr}")
    except Exception as e:
        print(f"❌ 邮件发送失败：{e}")

def send_webhook_alert(message, webhook_url):
    """发送Webhook通知（如钉钉、企业微信）"""
    data = {'msgtype': 'text', 'text': {'content': message}}
    try:
        resp = requests.post(webhook_url, json=data, timeout=10)
        if resp.status_code == 200:
            print("✅ Webhook通知已发送")
        else:
            print(f"❌ Webhook通知失败，状态码：{resp.status_code}")
    except Exception as e:
        print(f"❌ Webhook通知异常：{e}")

def check_price_alerts(product_name, current_price, threshold_pct=10):
    """检查价格是否触发告警"""
    # 这里简化，实际需要查询历史价格
    print(f"检查 {product_name} 价格告警：¥{current_price:.2f}")
    # TODO: 实现价格比较和告警逻辑

if __name__ == '__main__':
    # 测试邮件告警
    # send_email_alert('价格告警测试', '测试邮件', 'test@example.com')

    # 测试Webhook告警
    # send_webhook_alert('价格告警：手机降价了！', 'https://oapi.dingtalk.com/robot/send?access_token=xxx')
```

### 6. 整理价格监控笔记（15分钟）
#### 创建 `day12/价格监控笔记.md`：
```markdown
# 价格监控学习笔记（Day 12）

## 核心概念
1. **多平台爬取**：同一商品在不同平台的价格
2. **定时爬取**：每天固定时间爬取（Cron/Task Scheduler）
3. **价格比较**：找出最低价、价格趋势
4. **告警通知**：降价时发送邮件/Webhook

## 数据库设计
- **products表**：商品信息（id, name, url, platform）
- **prices表**：价格历史（id, product_id, price, crawled_at）

## 告警逻辑
| 场景 | 动作 |
|------|------|
| 降价 >10% | 发送邮件告警 |
| 涨价 >20% | 记录日志 |
| 商品缺货 | 发送Webhook通知 |

## 今日代码
- price_spider.py：多平台价格爬虫
- price_comparison.py：价格比较逻辑
- price_report.py：生成趋势报告
- alert.py：告警通知（邮件/Webhook）

## AI工具使用记录
- 通义千问：设计数据库、生成告警逻辑
- Cursor：优化爬虫代码，添加异常处理
```

## 今日交付物清单
1. **价格监控设计** - price_monitor_design.md
2. **多平台爬虫** - price_spider.py（可运行）
3. **价格比较** - price_comparison.py
4. **价格报告** - price_report.py
5. **告警通知** - alert.py（邮件/Webhook）
6. **监控笔记** - 价格监控笔记.md
7. **数据库** - price_monitor.db（如果运行成功）

## AI工具使用技巧
- **Cursor**：选中爬虫代码，按`Cmd+K`输入"添加价格解析失败处理"
- **通义千问**："生成多平台价格爬虫，包含京东、淘宝、拼多多"
- **Claude API**："基于以下价格数据，生成比价报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| 价格解析失败 | 检查选择器，用浏览器开发者工具验证 |
| 数据库连接失败 | 检查路径，确保有写入权限 |
| 邮件发送失败 | 检查SMTP配置，使用应用专用密码 |
| Webhook无响应 | 检查URL是否正确，网络是否可达 |

## 明日预告
明天将进行项目总结，整理14天学习笔记，打包所有脚本和数据集。

---
**今日总结**：（完成后填写）
- 价格爬虫写了吗？
- 价格比较逻辑实现了吗？
- 告警功能测试了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `price_spider.py` (多平台) | `scripts/price_monitor.py` (HttpBinScraper + QuotesScraper) | 双平台模拟爬虫，演示价格采集 + 比价 |
| `price_comparison.py` | `scripts/price_monitor.py` (print_comparison) | 价格对比表格 + 最低价推荐 |
| `price_report.py` | `scripts/price_monitor.py` (save_report) | JSON + CSV 双格式报告输出到 `data/` |
| `alert.py` | ❌ 未创建 | 邮件/Webhook 告警未实现 |
| 运行命令 | `python main.py monitor --query "智能手表"` | CLI 入口：monitor 子命令 |
| 数据输出 | `data/price_report_*.json` / `*.csv` | 实际运行生成 |
