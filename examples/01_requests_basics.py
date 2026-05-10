"""
HTTP 基础 + Requests 示例
用法: python examples/01_requests_basics.py
"""
import requests

BASE_URL = 'https://httpbin.org'

def demo_get():
    resp = requests.get(f'{BASE_URL}/get')
    print(f'[GET] 状态码: {resp.status_code}')
    print(f'[GET] 响应: {resp.json()["url"]}\n')

def demo_params():
    resp = requests.get(f'{BASE_URL}/get', params={'q': 'python爬虫', 'page': 1})
    print(f'[Params] URL: {resp.url}\n')

def demo_headers():
    resp = requests.get(f'{BASE_URL}/headers', headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Accept': 'application/json',
    })
    print(f'[Headers] 响应: {resp.json()}\n')

def demo_status():
    codes = [200, 301, 404, 500]
    for code in codes:
        resp = requests.get(f'{BASE_URL}/status/{code}')
        print(f'[状态码 {code}] ok={resp.ok}, 实际={resp.status_code}')

def demo_timeout():
    try:
        requests.get('https://httpbin.org/delay/5', timeout=3)
    except requests.Timeout:
        print('\n[超时] 请求超过3秒自动取消 ✓')

if __name__ == '__main__':
    demo_get()
    demo_params()
    demo_headers()
    demo_status()
    demo_timeout()
