"""
Scrapy 爬虫项目 - 完整的爬虫配置
学习目标：Spider / Item / Pipeline / Middleware
"""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))

BOT_NAME = 'scraper'
SPIDER_MODULES = ['scrapy_project.spiders']
NEWSPIDER_MODULE = 'scrapy_project.spiders'
ROBOTSTXT_OBEY = True
CONCURRENT_REQUESTS = 8
DOWNLOAD_DELAY = 1
COOKIES_ENABLED = True

USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    'scrapy_user_agents.middlewares.RandomUserAgentMiddleware': 400,
}

ITEM_PIPELINES = {
    'scrapy_project.pipelines.DuplicatesPipeline': 100,
    'scrapy_project.pipelines.JsonWriterPipeline': 200,
    'scrapy_project.pipelines.SqlitePipeline': 300,
}

REQUEST_FINGERPRINTER_IMPLEMENTATION = '2.7'
TWISTED_REACTOR = 'twisted.internet.asyncioreactor.AsyncioSelectorReactor'
FEED_EXPORT_ENCODING = 'utf-8'
