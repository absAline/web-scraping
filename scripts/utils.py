"""
爬虫工具库：通用解析 / 数据清洗 / 导出
"""
import re, json, csv
from datetime import datetime
from typing import Any

def clean_price(text: str) -> float:
    """从文本中提取价格数字"""
    nums = re.findall(r'[\d.]+', text.replace(',', ''))
    return float(nums[0]) if nums else 0.0

def clean_html(html: str) -> str:
    """去除HTML标签"""
    clean = re.sub(r'<[^>]+>', '', html)
    return re.sub(r'\s+', ' ', clean).strip()

def truncate(text: str, max_len: int = 200) -> str:
    return text[:max_len] + '...' if len(text) > max_len else text

def export_json(data: list[dict], path: str):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def export_csv(data: list[dict], path: str):
    if not data: return
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)

def rate_limited(delay: float = 1.0):
    """请求频率限制装饰器"""
    import time
    last_called = [0.0]
    def decorator(func):
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            if elapsed < delay:
                time.sleep(delay - elapsed)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator

def parse_list_page(html: str, item_selector: str, fields: dict[str, str]) -> list[dict]:
    """通用列表页解析"""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'lxml')
    items = []
    for el in soup.select(item_selector):
        item = {}
        for field, selector in fields.items():
            found = el.select_one(selector)
            item[field] = found.text.strip() if found else ''
        items.append(item)
    return items

def generate_report(data: list[dict], title: str = '爬取报告') -> str:
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
    lines = [
        f'# {title}',
        f'生成时间: {timestamp}',
        f'数据条数: {len(data)}',
        '',
        '| 字段 | 示例值 |',
        '|------|--------|',
    ]
    if data:
        for k, v in list(data[0].items())[:8]:
            lines.append(f'| {k} | {str(v)[:40]} |')
    return '\n'.join(lines)
