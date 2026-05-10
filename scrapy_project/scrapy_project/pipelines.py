import json, sqlite3, os
from scrapy.exceptions import DropItem

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
os.makedirs(DATA_DIR, exist_ok=True)

class DuplicatesPipeline:
    """去重管线：防止重复爬取"""
    def __init__(self):
        self.seen = set()

    def process_item(self, item, spider):
        url = item.get('url', '')
        if url and url in self.seen:
            raise DropItem(f'重复: {url}')
        self.seen.add(url)
        return item

class JsonWriterPipeline:
    """写入 JSON Lines 文件"""
    def open_spider(self, spider):
        self.file = open(f'{DATA_DIR}/{spider.name}.jl', 'a', encoding='utf-8')

    def close_spider(self, spider):
        self.file.close()

    def process_item(self, item, spider):
        line = json.dumps(dict(item), ensure_ascii=False) + '\n'
        self.file.write(line)
        return item

class SqlitePipeline:
    """写入 SQLite 数据库"""
    def open_spider(self, spider):
        self.conn = sqlite3.connect(f'{DATA_DIR}/scraper.db')
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                spider TEXT, data TEXT, created_at TEXT DEFAULT (datetime('now'))
            )
        ''')

    def close_spider(self, spider):
        self.conn.close()

    def process_item(self, item, spider):
        self.conn.execute(
            'INSERT INTO items (spider, data) VALUES (?, ?)',
            (spider.name, json.dumps(dict(item), ensure_ascii=False))
        )
        self.conn.commit()
        return item
