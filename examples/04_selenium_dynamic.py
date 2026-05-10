"""
Selenium 动态页面爬取示例
自动打开浏览器，处理 JS 渲染的内容
用法: python examples/04_selenium_dynamic.py
"""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json, time

def create_driver(headless=True):
    opts = Options()
    if headless:
        opts.add_argument('--headless=new')
    opts.add_argument('--no-sandbox')
    opts.add_argument('--disable-dev-shm-usage')
    opts.add_argument(f'--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
    return webdriver.Chrome(options=opts)

def scrape_dynamic_content(url: str, wait_selector='body'):
    """爬取动态渲染的页面内容"""
    driver = create_driver()
    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, wait_selector))
        )
        time.sleep(2)

        return {
            'title': driver.title,
            'url': driver.current_url,
            'html_length': len(driver.page_source),
            'text_length': len(driver.find_element(By.TAG_NAME, 'body').text),
        }
    finally:
        driver.quit()

def scrape_quotes_js():
    """爬取 quotes.toscrape.com/js (JS 渲染版本)"""
    driver = create_driver()
    try:
        driver.get('https://quotes.toscrape.com/js/')
        quotes = []
        for _ in range(3):
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.quote'))
            )
            for el in driver.find_elements(By.CSS_SELECTOR, 'div.quote'):
                quotes.append({
                    'text': el.find_element(By.CSS_SELECTOR, 'span.text').text,
                    'author': el.find_element(By.CSS_SELECTOR, 'small.author').text,
                })
            try:
                driver.find_element(By.CSS_SELECTOR, 'li.next a').click()
                time.sleep(1)
            except:
                break
        return quotes
    finally:
        driver.quit()

if __name__ == '__main__':
    print('=== Selenium 动态页面爬取 ===\n')

    info = scrape_dynamic_content('https://quotes.toscrape.com/js/')
    print(f'页面信息: {json.dumps(info, ensure_ascii=False, indent=2)}\n')

    quotes = scrape_quotes_js()
    print(f'爬取到 {len(quotes)} 条名言:')
    for q in quotes[:5]:
        print(f'  - {q["text"][:40]}... — {q["author"]}')
