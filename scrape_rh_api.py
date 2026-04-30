"""抓取 RunningHub API 文档信息"""
import requests
from bs4 import BeautifulSoup
import json
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def fetch_api_page(url: str) -> dict | None:
    """获取 API 页面内容"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        return {
            'html': response.text,
            'status': response.status_code,
            'url': response.url
        }
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def parse_api_details(html: str) -> list[dict]:
    """解析 API 详情页"""
    soup = BeautifulSoup(html, 'html.parser')
    apis = []
    
    # 查找所有模型卡片
    model_cards = soup.select('[class*="model"], [class*="api"], [class*="card"]')
    
    for card in model_cards:
        api_info = {}
        
        # 提取模型名称
        name_elem = card.select_one('[class*="name"], [class*="title"], h3, h4')
        if name_elem:
            api_info['name'] = name_elem.get_text(strip=True)
        
        # 提取端点
        endpoint_elem = card.select_one('[class*="endpoint"], code')
        if endpoint_elem:
            api_info['endpoint'] = endpoint_elem.get_text(strip=True)
        
        # 提取参数表格
        param_tables = card.select('table')
        for table in param_tables:
            headers = [th.get_text(strip=True) for th in table.select('thead th')]
            rows = []
            for tr in table.select('tbody tr'):
                row = [td.get_text(strip=True) for td in tr.select('td')]
                rows.append(dict(zip(headers, row)))
            api_info['parameters'] = rows
        
        if api_info.get('name'):
            apis.append(api_info)
    
    return apis

def main():
    # 尝试访问 RunningHub API 页面
    urls_to_try = [
        'https://www.runninghub.cn/call-api',
        'https://www.runninghub.cn/openapi',
    ]
    
    all_apis = []
    
    for url in urls_to_try:
        print(f"Trying: {url}")
        result = fetch_api_page(url)
        if result:
            print(f"Status: {result['status']}")
            apis = parse_api_details(result['html'])
            print(f"Found {len(apis)} API entries")
            all_apis.extend(apis)
    
    print(f"\nTotal APIs found: {len(all_apis)}")
    
    # 保存结果
    with open('scraped_apis.json', 'w', encoding='utf-8') as f:
        json.dump(all_apis, f, ensure_ascii=False, indent=2)
    
    print("Results saved to scraped_apis.json")

if __name__ == '__main__':
    main()
