"""提取页面数据并保存"""
import json
import asyncio
from playwright.async_api import async_playwright

async def extract_data():
    p = await async_playwright().start()
    browser = await p.chromium.launch(headless=False)
    context = await browser.new_context(storage_state='rh_session.json')
    page = await context.new_page()
    
    # 导航到第三方费用页面
    await page.goto('https://www.runninghub.ai/third-party-fees')
    await page.wait_for_load_state('networkidle')
    await page.wait_for_timeout(3000)
    
    # 提取所有模型数据
    data = await page.evaluate('''() => {
        const results = [];
        const sections = document.querySelectorAll('main > div > div');
        
        sections.forEach(section => {
            const category = section.querySelector('a[href^="#group"]')?.innerText || '';
            const items = section.querySelectorAll('[class*="item"], [class*="card"]');
            
            items.forEach(item => {
                const nameEl = item.querySelector('[class*="title"], [class*="name"], h3, h4');
                if (!nameEl) return;
                
                const name = nameEl.innerText.trim();
                const table = item.querySelector('table');
                const priceInfo = [];
                
                if (table) {
                    table.querySelectorAll('tr').forEach(row => {
                        const cells = Array.from(row.querySelectorAll('td, th'))
                            .map(c => c.innerText.trim())
                            .filter(c => c);
                        if (cells.length > 0) priceInfo.push(cells.join(' | '));
                    });
                }
                
                results.push({
                    category,
                    name,
                    price: priceInfo.length > 0 ? priceInfo : [name.includes('¥') ? name : '']
                });
            });
        });
        
        return results;
    }''')
    
    print(f"提取到 {len(data)} 条数据")
    
    # 保存到文件
    with open('scraped_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print("数据已保存到 scraped_data.json")
    
    await browser.close()
    await p.stop()

if __name__ == '__main__':
    asyncio.run(extract_data())
