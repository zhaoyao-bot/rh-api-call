"""使用 Playwright 抓取 RunningHub API 页面"""
import asyncio
import json
from playwright.async_api import async_playwright

async def scrape_api_page():
    """使用 Playwright 渲染 SPA 页面"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        page = await context.new_page()
        
        # 监听网络请求，尝试捕获 API 数据
        api_data = []
        
        async def handle_response(response):
            if 'api' in response.url or 'model' in response.url:
                try:
                    body = await response.text()
                    if len(body) < 100000:  # 只保存较小的响应
                        api_data.append({
                            'url': response.url,
                            'status': response.status,
                            'body_preview': body[:2000]
                        })
                except:
                    pass
        
        page.on('response', handle_response)
        
        # 访问页面
        await page.goto('https://www.runninghub.cn/call-api', wait_until='networkidle', timeout=60000)
        
        # 等待页面完全加载
        await page.wait_for_timeout(3000)
        
        # 获取页面内容
        content = await page.content()
        
        # 尝试获取展开的模型列表
        # 查找所有可点击的分类元素
        categories = await page.query_selector_all('[class*="group"], [class*="category"], [class*="model"]')
        
        print(f"Found {len(categories)} potential category/model elements")
        
        # 获取页面文本内容
        text = await page.evaluate('''() => {
            return document.body.innerText;
        }''')
        
        print(f"Page text length: {len(text)}")
        print(f"API responses captured: {len(api_data)}")
        
        # 保存结果
        result = {
            'text_preview': text[:5000],
            'api_responses': api_data[:20]  # 限制数量
        }
        
        with open('playwright_content.json', 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        await browser.close()
        return result

if __name__ == '__main__':
    result = asyncio.run(scrape_api_page())
    print("Content saved to playwright_content.json")
