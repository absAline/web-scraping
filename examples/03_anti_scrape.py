"""
反爬策略工具集
包含：随机UA / 代理池 / Cookies 管理 / 请求重试
用法: python examples/03_anti_scrape.py
"""
import random, time
from typing import Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# ── 随机 User-Agent ──
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0.0.0',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0.0.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
]

def random_ua() -> dict:
    return {'User-Agent': random.choice(USER_AGENTS)}

# ── 带重试的 Session ──
def get_session(retries: int = 3, backoff: float = 0.5) -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=retries,
        backoff_factor=backoff,
        status_forcelist=[500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

# ── 代理配置 ──
def get_proxy() -> Optional[dict]:
    """返回代理字典，可接爬虫代理服务"""
    # 示例：免费代理
    # proxies = {'http': 'http://user:pass@proxy:port', 'https': 'http://user:pass@proxy:port'}
    return None  # 不需要代理时返回 None

# ── 请求装饰器 ──
def safe_request(func):
    """带错误处理和延迟的请求包装器"""
    def wrapper(*args, **kwargs):
        kwargs.setdefault('headers', {}).update(random_ua())
        kwargs.setdefault('timeout', 10)
        kwargs.setdefault('proxies', get_proxy())

        delay = random.uniform(1, 3)
        print(f'  ⏳ 延迟 {delay:.1f}s...')
        time.sleep(delay)

        try:
            resp = func(*args, **kwargs)
            resp.raise_for_status()
            print(f'  ✅ {resp.status_code} {len(resp.content)} bytes')
            return resp
        except requests.exceptions.RequestException as e:
            print(f'  ❌ 失败: {e}')
            return None
    return wrapper

# ── 演示 ──
@safe_request
def demo_fetch(url: str, **kwargs) -> requests.Response:
    return requests.get(url, **kwargs)

if __name__ == '__main__':
    urls = [
        'https://httpbin.org/headers',
        'https://httpbin.org/ip',
        'https://httpbin.org/delay/2',
    ]
    for url in urls:
        print(f'\n访问: {url}')
        demo_fetch(url)
