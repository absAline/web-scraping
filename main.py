#!/usr/bin/env python3
"""
AI辅助爬虫与数据采集项目入口
"""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(__file__))

parser = argparse.ArgumentParser(description='爬虫与数据采集工具集')
sub = parser.add_subparsers(dest='cmd')

monitor = sub.add_parser('monitor', help='价格监控')
monitor.add_argument('--query', default='笔记本电脑', help='搜索关键词')
monitor.add_argument('--format', choices=['json', 'csv', 'both'], default='both')

scrape_parser = sub.add_parser('scrape', help='快速爬取')
scrape_parser.add_argument('url', help='目标URL')
scrape_parser.add_argument('--selector', default='body', help='CSS选择器')

args = parser.parse_args()

if args.cmd == 'monitor':
    from scripts.price_monitor import HttpBinScraper, QuotesScraper, print_comparison, save_report
    records = []
    records.extend(HttpBinScraper().scrape(args.query))
    records.extend(QuotesScraper().scrape(args.query))
    if records:
        print_comparison(records)
        if args.format in ('json', 'both'): save_report(records, 'json')
        if args.format in ('csv', 'both'): save_report(records, 'csv')
elif args.cmd == 'scrape':
    import requests
    from bs4 import BeautifulSoup
    resp = requests.get(args.url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
    soup = BeautifulSoup(resp.text, 'lxml')
    results = [el.text.strip() for el in soup.select(args.selector) if el.text.strip()]
    print(f'抓到 {len(results)} 条内容:')
    for r in results[:10]: print(f'  - {r[:100]}')
else:
    parser.print_help()
