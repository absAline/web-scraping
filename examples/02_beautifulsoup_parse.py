"""
BeautifulSoup 网页解析
用法: python examples/02_beautifulsoup_parse.py
"""
import requests
from bs4 import BeautifulSoup

URL = 'https://httpbin.org/html'

resp = requests.get(URL)
soup = BeautifulSoup(resp.text, 'lxml')

print(f'=== 页面解析: {URL} ===\n')

print(f'标题: {soup.title.string if soup.title else "无"}')
print(f'H1: {soup.h1.text if soup.h1 else "无"}')
print(f'所有链接:')
for a in soup.find_all('a')[:5]:
    print(f'  - {a.text.strip() or a.get("href")}: {a.get("href")}')

# 通用解析工具函数
def extract_meta(soup):
    metas = {}
    for meta in soup.find_all('meta'):
        name = meta.get('name') or meta.get('property', '')
        content = meta.get('content', '')
        if name and content:
            metas[name] = content
    return metas

metas = extract_meta(soup)
print(f'\nMeta 标签: {metas}')

print(f'\n纯文本长度: {len(soup.get_text(strip=True))} 字符')
