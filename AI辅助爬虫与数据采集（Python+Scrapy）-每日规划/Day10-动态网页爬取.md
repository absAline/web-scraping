# Day 10：动态网页爬取

## 今日目标
用Selenium处理JS渲染，用AI解析动态内容，实战爬取AJAX加载数据，用AI优化渲染效率。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 安装Selenium和WebDriver
- [x] 用AI理解动态网页原理（JS渲染/AJAX）
- [x] 使用Selenium获取动态内容
- [x] 实战：爬取AJAX加载数据
- [x] 用AI优化渲染效率（等待策略）
- [x] 整理动态爬取笔记

## 详细步骤

### 1. 安装Selenium（15分钟）
#### 终端执行：
```bash
pip install selenium
# 验证安装
python -c "from selenium import webdriver; print('Selenium安装成功')"
```

#### 下载WebDriver（以Chrome为例）：
1. 查看Chrome版本：`chrome://version/`
2. 下载对应版本：https://chromedriver.chromium.org/downloads
3. 将chromedriver放到PATH目录（如：`/usr/local/bin/`）

#### 解决安装慢（国内镜像）：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple selenium
```

### 2. 用AI理解动态网页（25分钟）
#### 通义千问 Prompt：
```
我是动态网页爬取零基础，请用生活化例子解释：
1. 静态网页 vs 动态网页（像打印好的报纸 vs 可更新的电子屏）
2. JS渲染：浏览器执行JS后生成内容
3. AJAX：后台加载数据，不刷新页面
4. Selenium：像真实浏览器，能执行JS

请用小白能理解的语言，配代码示例。
```

#### 创建 `day10/dynamic_basics.md`：
```markdown
# 动态网页爬取学习笔记（Day 10）

## 核心概念
1. **静态网页**：服务器返回完整HTML，直接解析（如：豆瓣电影）
2. **动态网页**：JS执行后才生成内容（如：Vue/React单页应用）
3. **AJAX**：异步加载数据，不刷新页面（如：滚动加载更多）
4. **Selenium**：自动化测试工具，能执行JS，模拟浏览器

## 生活比喻
- **静态网页**：像打印好的报纸，拿到手就是完整的
- **动态网页**：像电子屏，内容会动态更新
- **Selenium**：像请了个助手，帮你翻页、点击、等待加载

## 何时用Selenium
| 场景 | 工具选择 |
|------|----------|
| 静态网页（HTML源码有数据） | Requests + BeautifulSoup |
| 动态网页（JS渲染） | Selenium / Playwright |
| AJAX加载（XHR请求） | 直接请求API（更优） |
```

### 3. 使用Selenium获取动态内容（35分钟）
#### 创建 `day10/selenium_demo.py`：
```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# 设置选项（无头模式，可选）
options = webdriver.ChromeOptions()
# options.add_argument('--headless')  # 无头模式（不显示浏览器）

try:
    # 初始化浏览器
    driver = webdriver.Chrome(options=options)
    print("浏览器启动成功")
    
    # 访问网页
    url = "https://quotes.toscrape.com/js/"
    print(f"正在访问：{url}")
    driver.get(url)
    
    # 等待内容加载（最多10秒）
    wait = WebDriverWait(driver, 10)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "quote")))
    print("✅ 页面加载完成")
    
    # 获取页面源码
    html = driver.page_source
    print(f"页面源码长度：{len(html)} 字符")
    
    # 用BeautifulSoup解析
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'lxml')
    quotes = soup.select('.quote')
    print(f"找到 {len(quotes)} 条引言")
    
    for i, quote in enumerate(quotes[:3], 1):
        text = quote.select_one('.text').text.strip()
        author = quote.select_one('.author').text.strip()
        print(f"{i}. {text[:30]}... —— {author}")
    
except Exception as e:
    print(f"❌ 错误：{e}")
finally:
    # 关闭浏览器
    try:
        driver.quit()
        print("浏览器已关闭")
    except:
        pass
```

#### 用Cursor优化代码：
选中代码，按`Cmd+K`，输入："添加异常处理，确保浏览器一定关闭"

### 4. 实战：爬取AJAX加载数据（30分钟）
#### 通义千问 Prompt：
```
请生成一个Selenium爬虫，爬取AJAX加载的数据，要求：
1. 滚动页面触发加载更多
2. 等待新内容出现
3. 提取数据（标题、时间、内容）
4. 保存到JSON文件

假设网页结构：.item是每个条目，.load-more是加载更多按钮。
给出完整代码。
```

#### 创建 `day10/ajax_crawler.py`：
```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json

# 示例：爬取滚动加载的网页
url = "https://quotes.toscrape.com/scroll"
print(f"开始爬取：{url}")

options = webdriver.ChromeOptions()
# options.add_argument('--headless')
driver = webdriver.Chrome(options=options)

try:
    driver.get(url)
    wait = WebDriverWait(driver, 10)
    
    all_quotes = []
    
    # 滚动3次，模拟加载更多
    for scroll in range(3):
        print(f"\n第 {scroll+1} 次滚动加载...")
        
        # 等待新内容加载
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "quote")))
        
        # 解析当前页面
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(driver.page_source, 'lxml')
        quotes = soup.select('.quote')
        
        for quote in quotes:
            text = quote.select_one('.text').text.strip()
            author = quote.select_one('.author').text.strip()
            all_quotes.append({'text': text, 'author': author})
        
        print(f"  当前共 {len(all_quotes)} 条引言")
        
        # 滚动到底部
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)  # 等待加载
        
        # 或者点击"加载更多"按钮（如果有的话）
        # try:
        #     load_more = driver.find_element(By.CLASS_NAME, "load-more")
        #     load_more.click()
        #     time.sleep(2)
        # except:
        #     print("  没有更多内容了")
        #     break
    
    # 保存结果
    with open('day10/ajax_quotes.json', 'w', encoding='utf-8') as f:
        json.dump(all_quotes, f, ensure_ascii=False, indent=2)
    print(f"\n✅ 共爬取 {len(all_quotes)} 条引言，已保存到 ajax_quotes.json")
    
finally:
    driver.quit()
```

### 5. 用AI优化渲染效率（20分钟）
#### 通义千问 Prompt：
```
请优化Selenium爬虫效率，要求：
1. 使用显式等待（WebDriverWait）而非time.sleep
2. 无头模式（--headless）加快速度
3. 禁用图片加载（加快加载）
4. 添加超时设置

请给出优化后的完整代码。
```

#### 优化选项：
```python
# 优化Chrome选项
options = webdriver.ChromeOptions()
options.add_argument('--headless')  # 无头模式
options.add_argument('--disable-gpu')  # 禁用GPU加速
options.add_argument('--no-sandbox')  # 禁用沙箱

# 禁用图片加载（加快速度）
prefs = {"profile.managed_default_content_settings.images": 2}
options.add_experimental_option("prefs", prefs)

driver = webdriver.Chrome(options=options)
driver.set_page_load_timeout(30)  # 设置页面加载超时
```

### 6. 整理动态爬取笔记（15分钟）
#### 创建 `day10/动态爬取笔记.md`：
```markdown
# Selenium动态爬取学习笔记（Day 10）

## 核心步骤
1. **启动浏览器**：`webdriver.Chrome(options=options)`
2. **访问网页**：`driver.get(url)`
3. **等待加载**：`WebDriverWait(driver, 10).until(...)`
4. **获取源码**：`driver.page_source`
5. **解析内容**：BeautifulSoup + 选择器
6. **关闭浏览器**：`driver.quit()`

## 等待策略
| 方法 | 作用 | 示例 |
|------|------|----------|
| `presence_of_element_located` | 元素出现在DOM中 | 等待内容加载 |
| `visibility_of_element_located` | 元素可见 | 等待按钮可点击 |
| `element_to_be_clickable` | 元素可点击 | 等待点击加载更多 |

## 今日代码
- selenium_demo.py：基础Selenium使用
- ajax_crawler.py：AJAX加载爬取实战

## AI工具记录
- 通义千问：解释动态网页原理，生成AJAX爬虫
- Cursor：优化Selenium代码，添加异常处理
```

## 今日交付物清单
1. **Selenium安装截图** - 终端显示成功信息
2. **基础演示** - selenium_demo.py（可运行）
3. **AJAX爬虫** - ajax_crawler.py（滚动加载）
4. **爬取数据** - ajax_quotes.json（如果成功）
5. **学习笔记** - 动态爬取笔记.md + dynamic_basics.md
6. **优化代码** - 含无头模式、禁用图片
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中Selenium代码，按`Cmd+K`输入"添加显式等待，替换time.sleep"
- **通义千问**："生成Selenium常见等待策略表格，含示例"
- **Claude API**："基于以下动态网页，生成完整爬取方案"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| WebDriver版本不匹配 | 确保chromedriver版本与Chrome一致 |
| 元素找不到 | 增加等待时间，或用`visibility_of_element_located` |
| 页面加载超时 | 设置`driver.set_page_load_timeout(30)` |
| 无头模式无输出 | 暂时去掉`--headless`，看浏览器实际状态 |

## 明日预告
明天将学习爬虫部署与调度，用Scrapyd部署爬虫，配置定时任务。

---
**今日总结**：（完成后填写）
- Selenium安装成功了吗？
- 动态网页能爬取了吗？
- AJAX加载处理了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `selenium_demo.py` | `examples/04_selenium_dynamic.py` (scrape_dynamic_content) | Selenium 无头浏览器 + 显式等待 + 页面信息提取 |
| `ajax_crawler.py` | `examples/04_selenium_dynamic.py` (scrape_quotes_js) | JS 渲染名言爬取 + 翻页点击 + 3 页限制 |
| `ajax_quotes.json` | `examples/04_selenium_dynamic.py` (输出) | 爬取结果以 dict/list 返回 |
| 优化选项 | `examples/04_selenium_dynamic.py` (create_driver) | `--headless=new`, `--no-sandbox`, `--disable-dev-shm-usage` |
