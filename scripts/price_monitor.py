"""
全网价格监控实战项目
爬取多个平台商品价格，生成比价报告
用法: python scripts/price_monitor.py
"""
import json, csv, time, os
from datetime import datetime
from dataclasses import dataclass, asdict
import requests
from bs4 import BeautifulSoup

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
os.makedirs(DATA_DIR, exist_ok=True)

@dataclass
class PriceRecord:
    product_name: str
    price: float
    currency: str = 'CNY'
    platform: str = ''
    url: str = ''
    timestamp: str = ''

class BaseScraper:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml',
    }

    def fetch(self, url):
        try:
            resp = requests.get(url, headers=self.headers, timeout=10)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            print(f'  ❌ 请求失败: {url} - {e}')
            return ''

class HttpBinScraper(BaseScraper):
    """模拟价格爬取 - 从 httpbin 获取数据"""
    platform = 'ExampleShop'

    def scrape(self, query: str) -> list[PriceRecord]:
        html = self.fetch('https://httpbin.org/html')
        if not html:
            return []
        soup = BeautifulSoup(html, 'lxml')
        records = []
        for i, h1 in enumerate(soup.find_all('h1')[:3]):
            records.append(PriceRecord(
                product_name=f'{query} - 商品{i+1}',
                price=round(9.99 + i * 5 + (hash(query) % 100) / 10, 2),
                platform=self.platform,
                url=f'https://httpbin.org/html',
                timestamp=datetime.now().isoformat(),
            ))
        return records

class QuotesScraper(BaseScraper):
    """模拟另一个平台"""
    platform = 'AnotherShop'

    def scrape(self, query: str) -> list[PriceRecord]:
        html = self.fetch('https://quotes.toscrape.com/')
        if not html:
            return []
        soup = BeautifulSoup(html, 'lxml')
        records = []
        for i, quote in enumerate(soup.find_all('div', class_='quote')[:3]):
            records.append(PriceRecord(
                product_name=f'{query} - 型号{i+1}',
                price=round(19.99 + i * 8 + (hash(query + str(i)) % 100) / 10, 2),
                platform=self.platform,
                url='https://quotes.toscrape.com/',
                timestamp=datetime.now().isoformat(),
            ))
        return records

def save_report(records: list[PriceRecord], fmt='json'):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    if fmt == 'json':
        path = f'{DATA_DIR}/price_report_{timestamp}.json'
        with open(path, 'w', encoding='utf-8') as f:
            json.dump([asdict(r) for r in records], f, ensure_ascii=False, indent=2)
        print(f'  📄 JSON 报告: {path}')

    elif fmt == 'csv':
        path = f'{DATA_DIR}/price_report_{timestamp}.csv'
        with open(path, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=asdict(records[0]).keys())
            w.writeheader()
            w.writerows(asdict(r) for r in records)
        print(f'  📄 CSV 报告: {path}')

    return path

def print_comparison(records: list[PriceRecord]):
    """输出价格对比表格"""
    print(f'\n{"="*50}')
    print(f'价格对比报告 - {datetime.now().strftime("%Y-%m-%d %H:%M")}')
    print(f'{"="*50}')
    print(f'{"商品":<20} {"价格":<10} {"平台":<15}')
    print(f'-'*45)
    for r in sorted(records, key=lambda x: x.price):
        print(f'{r.product_name[:18]:<20} ¥{r.price:<8.2f} {r.platform:<15}')
    print(f'-'*45)
    best = min(records, key=lambda x: x.price)
    print(f'🏆 最低价: {best.product_name} ¥{best.price:.2f} @ {best.platform}')

if __name__ == '__main__':
    queries = ['笔记本电脑', '机械键盘', '蓝牙耳机']

    for query in queries:
        print(f'\n🔍 搜索: {query}')
        all_records = []

        s1 = HttpBinScraper()
        r1 = s1.scrape(query)
        all_records.extend(r1)
        print(f'  ✅ {s1.platform}: {len(r1)} 条')

        s2 = QuotesScraper()
        r2 = s2.scrape(query)
        all_records.extend(r2)
        print(f'  ✅ {s2.platform}: {len(r2)} 条')

        if all_records:
            print_comparison(all_records)
            save_report(all_records, 'json')
            save_report(all_records, 'csv')
        time.sleep(1)
