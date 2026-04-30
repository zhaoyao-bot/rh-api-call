"""提取和分析 RunningHub API 详细信息"""
import json
import re

# 读取抓取的内容
with open('playwright_content.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

text = data['text_preview']

# 提取 API 费用表
api_prices = {}

# 匹配三方 API 调用费用表
price_pattern = r'([^\n]+)\n([^\n]+)\n¥([\d.]+)/\S*'
matches = re.findall(price_pattern, text)
for m in matches:
    name = m[0].strip()
    free_count = m[1].strip()
    price = m[2].strip()
    if name and price:
        api_prices[name] = {'free_calls': free_count, 'price': f'¥{price}/次'}

print("=== API 费用表 ===")
for name, info in api_prices.items():
    print(f"{name}: {info}")

# 尝试从 API 响应中提取更多信息
print("\n=== API 响应分析 ===")
for resp in data['api_responses'][:10]:
    url = resp['url']
    body = resp['body_preview']
    print(f"\nURL: {url}")
    print(f"Body preview: {body[:200]}...")
