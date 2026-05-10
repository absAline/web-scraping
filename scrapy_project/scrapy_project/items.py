import scrapy

class ProductItem(scrapy.Item):
    name = scrapy.Field()
    price = scrapy.Field()
    url = scrapy.Field()
    description = scrapy.Field()
    category = scrapy.Field()
    rating = scrapy.Field()
    source = scrapy.Field()

class ArticleItem(scrapy.Item):
    title = scrapy.Field()
    url = scrapy.Field()
    content = scrapy.Field()
    author = scrapy.Field()
    publish_date = scrapy.Field()
    tags = scrapy.Field()

class PriceItem(scrapy.Item):
    product_name = scrapy.Field()
    price = scrapy.Field()
    currency = scrapy.Field()
    platform = scrapy.Field()
    url = scrapy.Field()
    timestamp = scrapy.Field()
