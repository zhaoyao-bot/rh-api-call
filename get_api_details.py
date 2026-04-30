"""获取 RunningHub API 详细参数"""
import asyncio
import json
import re
from playwright.async_api import async_playwright

async def get_api_details():
    """获取每个 API 的详细参数"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        page = await context.new_page()
        
        # 收集所有 API 数据
        all_api_data = {}
        
        async def handle_response(response):
            try:
                if 'api' in response.url.lower():
                    body = await response.text()
                    if len(body) < 50000 and '{' in body:
                        all_api_data[response.url] = {
                            'url': response.url,
                            'status': response.status,
                            'body': body
                        }
            except:
                pass
        
        page.on('response', handle_response)
        
        # 访问 API 页面
        await page.goto('https://www.runninghub.cn/call-api', wait_until='networkidle', timeout=60000)
        await page.wait_for_timeout(2000)
        
        # 查找左侧菜单中的模型列表
        menu_items = await page.query_selector_all('a[href*="#child"]')
        model_links = []
        for item in menu_items:
            href = await item.get_attribute('href')
            text = await item.inner_text()
            if href and text:
                model_links.append({'href': href, 'text': text})
        
        print(f"Found {len(model_links)} model links:")
        for link in model_links[:30]:
            print(f"  {link['text']}: {link['href']}")
        
        # 尝试点击第一个模型链接并获取详情
        if model_links:
            print(f"\n尝试获取第一个模型的详情...")
            first_link = model_links[0]
            try:
                # 点击链接
                await page.click(f'a[href="{first_link["href"]}"]')
                await page.wait_for_timeout(2000)
                
                # 截图
                await page.screenshot(path='model_detail.png')
                
                # 获取当前页面内容
                content = await page.content()
                print(f"页面内容长度: {len(content)}")
                
            except Exception as e:
                print(f"点击失败: {e}")
        
        # 保存收集到的 API 数据
        with open('api_responses.json', 'w', encoding='utf-8') as f:
            json.dump(all_api_data, f, ensure_ascii=False, indent=2)
        
        await browser.close()
        return model_links

if __name__ == '__main__':
    model_links = asyncio.run(get_api_details())
    print("\n模型链接已保存")
