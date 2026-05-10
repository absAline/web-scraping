# Day 9：反爬进阶（Cookies与验证码）

## 今日目标
用AI处理Cookies/Session，简单验证码识别（Tesseract），实战模拟登录网站，用AI生成登录流程。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 理解Cookies和Session（保持登录状态）
- [x] 用AI生成Cookies管理代码
- [x] 安装和配置Tesseract（OCR识别）
- [x] 实战：识别简单验证码
- [x] 实战：模拟登录网站
- [x] 用AI生成登录流程
- [x] 整理反爬进阶笔记

## 详细步骤

### 1. 理解Cookies和Session（20分钟）
#### 通义千问 Prompt：
```
我是反爬零基础，请用生活化例子解释：
1. Cookies：像会员卡，服务器给你，你每次请求带上
2. Session：像服务器的小本本，记录你的登录状态
3. 保持登录：带着Cookies去请求，服务器就知道是你
4. 模拟登录：先POST登录，保存Cookies，后续请求带着用

请用小白能理解的语言，配代码示例。
```

#### 创建 `day9/cookies_basics.md`：
```markdown
# Cookies与Session学习笔记（Day 9）

## 核心概念
1. **Cookies**：服务器返回给客户端的标识，客户端后续请求带上
2. **Session**：服务器端存储的会话信息，对应客户端Cookies
3. **保持登录**：登录后保存Cookies，后续请求携带

## 生活比喻
- **Cookies**：像会员卡，你每次去商店都要出示
- **Session**：像商店的会员记录本，看到会员卡就知道你是谁

## Requests保持登录
```python
import requests

# 创建Session对象（自动管理Cookies）
session = requests.Session()

# 登录
login_data = {'username': 'user', 'password': 'pass'}
session.post('https://example.com/login', data=login_data)

# 后续请求自动带上Cookies
resp = session.get('https://example.com/profile')
print(resp.text)
```
```

### 2. 用AI生成Cookies管理代码（25分钟）
#### 创建 `day9/cookies_manager.py`：
```python
import requests

class CookiesManager:
    """Cookies管理器"""
    def __init__(self):
        self.session = requests.Session()
        self.cookies_file = 'cookies.json'
    
    def login(self, login_url, data):
        """登录并保存Cookies"""
        try:
            resp = self.session.post(login_url, data=data, timeout=10)
            if resp.status_code == 200:
                print("✅ 登录成功")
                self.save_cookies()
                return True
            else:
                print(f"❌ 登录失败，状态码：{resp.status_code}")
                return False
        except Exception as e:
            print(f"❌ 登录异常：{e}")
            return False
    
    def save_cookies(self):
        """保存Cookies到文件"""
        import json
        cookies_dict = requests.utils.dict_from_cookiejar(self.session.cookies)
        with open(self.cookies_file, 'w') as f:
            json.dump(cookies_dict, f)
        print(f"Cookies已保存到 {self.cookies_file}")
    
    def load_cookies(self):
        """从文件加载Cookies"""
        import json
        try:
            with open(self.cookies_file, 'r') as f:
                cookies_dict = json.load(f)
                self.session.cookies = requests.utils.cookiejar_from_dict(cookies_dict)
            print(f"✅ Cookies已从 {self.cookies_file} 加载")
            return True
        except FileNotFoundError:
            print(f"❌ Cookies文件不存在：{self.cookies_file}")
            return False
    
    def get(self, url, **kwargs):
        """带Cookies的GET请求"""
        return self.session.get(url, **kwargs)
    
    def post(self, url, **kwargs):
        """带Cookies的POST请求"""
        return self.session.post(url, **kwargs)

# 测试
if __name__ == '__main__':
    manager = CookiesManager()
    # 尝试加载已有Cookies
    if not manager.load_cookies():
        # 如果没有，则登录
        manager.login('https://httpbin.org/post', {'user': 'test'})
    
    # 使用登录状态请求
    resp = manager.get('https://httpbin.org/cookies')
    print("请求结果：")
    print(resp.text)
```

#### 用Cursor优化：
选中代码，按`Cmd+K`，输入："添加异常处理，Cookies过期检测"

### 3. 安装Tesseract（OCR）（25分钟）
#### Windows安装：
1. 下载：https://github.com/UB-Mannheim/tesseract/wiki
2. 安装时勾选"添加到系统路径"
3. 安装中文语言包（可选）

#### Mac安装：
```bash
brew install tesseract
brew install tesseract-lang  # 中文语言包
```

#### 安装Python库：
```bash
pip install pytesseract pillow
```

#### 验证安装：
```python
import pytesseract
print(pytesseract.get_tesseract_version())
```

### 4. 实战：识别简单验证码（30分钟）
#### 创建 `day9/captcha_recognition.py`：
```python
import pytesseract
from PIL import Image
import requests
from io import BytesIO

def recognize_captcha(image_path_or_url):
    """识别验证码"""
    try:
        # 如果是URL，先下载
        if image_path_or_url.startswith('http'):
            resp = requests.get(image_path_or_url)
            img = Image.open(BytesIO(resp.content))
        else:
            img = Image.open(image_path_or_url)
        
        # 转换为灰度图
        img = img.convert('L')
        
        # OCR识别
        text = pytesseract.image_to_string(img, config='--psm 6')
        return text.strip()
    except Exception as e:
        print(f"识别失败：{e}")
        return ""

# 测试：识别简单验证码（需要准备一个验证码图片）
if __name__ == '__main__':
    # 创建一个简单的测试图片（纯色背景+数字）
    from PIL import Image, ImageDraw, ImageFont
    
    # 创建测试验证码
    img = Image.new('RGB', (100, 30), color='white')
    draw = ImageDraw.Draw(img)
    draw.text((10, 5), '1234', fill='black')
    img.save('test_captcha.png')
    
    print("测试验证码已保存：test_captcha.png")
    
    # 识别
    result = recognize_captcha('test_captcha.png')
    print(f"识别结果：{result}")
```

#### 用AI优化识别：
通义千问 Prompt：
```
请优化验证码识别代码，要求：
1. 图像预处理（二值化、去噪）
2. 尝试多种识别模式（--psm参数）
3. 添加识别准确率评估
4. 处理中文验证码

给出完整优化代码。
```

### 5. 实战：模拟登录网站（30分钟）
#### 创建 `day9/simulated_login.py`：
```python
import requests
from bs4 import BeautifulSoup

def login_website(username, password):
    """模拟登录示例（以httpbin.org为例）"""
    session = requests.Session()
    
    # 1. 先访问登录页，获取必要信息（如CSRF token）
    login_page = session.get('https://httpbin.org/forms/post')
    soup = BeautifulSoup(login_page.text, 'lxml')
    
    # 假设找到form和token（实际网站需要具体分析）
    print("登录页标题：", soup.title.string if soup.title else '无标题')
    
    # 2. 构造登录数据
    login_data = {
        'username': username,
        'password': password,
    }
    
    # 3. 提交登录
    login_result = session.post('https://httpbin.org/post', data=login_data)
    print("\n登录响应状态码：", login_result.status_code)
    print("登录响应内容：", login_result.text[:200])
    
    # 4. 验证登录（访问需要登录的页面）
    profile = session.get('https://httpbin.org/cookies')
    print("\n登录后访问：", profile.text)
    
    return session

if __name__ == '__main__':
    print("开始模拟登录...")
    session = login_website('testuser', 'testpass')
    print("\n✅ 登录流程完成")
```

#### 用AI生成登录流程：
通义千问 Prompt：
```
请为Scrapy生成模拟登录的完整代码，要求：
1. 重写start_requests方法，先登录
2. 使用FormRequest提交表单
3. 登录成功后，带着Cookies爬取数据
4. 处理登录失败重试

给出完整Spider代码。
```

### 6. 在Scrapy中实现登录（25分钟）
#### 创建 `myfirst_spider/spiders/login_spider.py`：
```python
import scrapy

class LoginSpider(scrapy.Spider):
    name = "login_spider"
    
    def start_requests(self):
        """先访问登录页，获取CSRF token"""
        return [scrapy.Request(
            url='https://httpbin.org/forms/post',
            callback=self.login
        )]
    
    def login(self, response):
        """提交登录表单"""
        # 提取CSRF token（示例，实际网站需要具体分析）
        # token = response.css('input[name="csrf_token"]::attr(value)').get()
        
        return scrapy.FormRequest.from_response(
            response,
            formdata={
                'username': 'testuser',
                'password': 'testpass',
                # 'csrf_token': token,
            },
            callback=self.after_login
        )
    
    def after_login(self, response):
        """登录后爬取数据"""
        self.logger.info("✅ 登录成功，开始爬取...")
        # 这里可以爬取需要登录的页面
        return [scrapy.Request(
            url='https://httpbin.org/cookies',
            callback=self.parse_data
        )]
    
    def parse_data(self, response):
        """解析登录后才能看的数据"""
        yield {
            'url': response.url,
            'cookies': response.request.headers.get('Cookie', b'').decode(),
        }
```

#### 用Cursor优化：选中代码，按`Cmd+K`，输入："添加登录失败检测和重试逻辑"

### 7. 整理反爬进阶笔记（15分钟）
#### 创建 `day9/反爬进阶笔记.md`：
```markdown
# 反爬进阶学习笔记（Day 9）

## Cookies与Session
- **作用**：保持登录状态，避免每次请求都登录
- **Requests**：使用`requests.Session()`自动管理
- **Scrapy**：使用`scrapy.FormRequest`提交表单

## 验证码识别
- **Tesseract**：开源OCR引擎，识别简单验证码
- **预处理**：灰度化、二值化、去噪提高识别率
- **限制**：复杂验证码（滑块、拼图）需要更高级方法

## Scrapy模拟登录流程
```
start_requests()
  ↓ 访问登录页
login()
  ↓ 提交表单（FormRequest）
after_login()
  ↓ 登录成功
parse_data()
  ↓ 爬取登录后数据
```

## 今日代码
- cookies_manager.py：Cookies管理器
- captcha_recognition.py：验证码识别
- simulated_login.py：模拟登录示例
- login_spider.py：Scrapy登录爬虫

## AI工具使用记录
- 通义千问：解释Cookies/Session，生成登录代码
- Cursor：优化Cookies管理，添加异常处理
```

## 今日交付物清单
1. **反爬进阶笔记** - 反爬进阶笔记.md
2. **Cookies管理器** - cookies_manager.py
3. **验证码识别** - captcha_recognition.py + test_captcha.png
4. **模拟登录** - simulated_login.py
5. **Scrapy登录爬虫** - login_spider.py
6. **Tesseract安装截图** - 版本号验证
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中登录代码，按`Cmd+K`输入"添加登录失败重试"
- **通义千问**："生成Scrapy模拟登录完整代码，含CSRF token处理"
- **Claude API**："基于以下登录流程，生成测试报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| Tesseract安装失败 | Windows：勾选"Add to PATH"；Mac：`brew install tesseract` |
| 验证码识别率低 | 图像预处理（灰度、二值化、去噪） |
| Scrapy登录失败 | 检查FormRequest参数，用浏览器开发者工具查看表单 |
| Cookies不生效 | 确保使用Session或FormRequest，检查Cookies过期 |

## 明日预告
明天将学习动态网页爬取，用Selenium处理JS渲染，实战爬取AJAX加载数据。

---
**今日总结**：（完成后填写）
- Cookies概念理解了吗？
- Tesseract安装成功了吗？
- 验证码识别了吗？
- Scrapy登录爬虫写了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `cookies_manager.py` | `examples/03_anti_scrape.py` (get_session) | Session 管理 + 重试机制 |
| `captcha_recognition.py` | 无直接文件（需 Tesseract） | 验证码识别未实现脚本，概念参考 `scripts/utils.py` 的数据清洗逻辑 |
| `simulated_login.py` | 无直接文件 | 模拟登录未实现专用脚本 |
| `login_spider.py` (Scrapy 登录) | 无直接文件 | Scrapy FormRequest 登录未实现 |
| `scripts/utils.py` | `scripts/utils.py` | 工具函数（clean_price / clean_html / rate_limited 装饰器） |
