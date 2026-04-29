"""使用 Playwright 抓取 RunningHub 模型 API 信息
保持单一浏览器实例，登录后复用会话抓取多个页面
"""
import asyncio
import json
from playwright.async_api import async_playwright


class RunningHubScraper:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.api_links = []
        
    async def initialize(self):
        """初始化浏览器，伪装成真实 Safari"""
        # 使用真实的 macOS Safari User-Agent
        safari_user_agent = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) "
            "Version/17.4 Safari/605.1.15"
        )
        
        self.browser = await self.webkit.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-features=IsolateOrigins,site-per-process',
            ]
        )
        self.context = await self.browser.new_context(
            viewport={'width': 1280, 'height': 1600},
            user_agent=safari_user_agent,
            locale='zh-CN',
            timezone_id='Asia/Shanghai',
            permissions=['geolocation'],
        )
        self.page = await self.context.new_page()
        
        # 隐藏 webkit 自动化标志
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            window.navigator.chrome = undefined;
            delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
            delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
            delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
        """)
        
        print("✅ 浏览器已启动（伪装为真实 Safari）")
    
    async def wait_for_login(self, url: str):
        """打开页面并等待用户登录"""
        print(f"\n正在打开: {url}")
        await self.page.goto(url, wait_until='networkidle', timeout=60000)
        await self.page.wait_for_timeout(2000)
        
        # 检查是否显示登录弹窗或需要登录的明显标志
        login_modal = await self.page.query_selector('[class*="login"], [class*="signin"], [class*="modal"]')
        signin_button = await self.page.query_selector('button:has-text("Sign In"), button:has-text("登录")')
        
        # 检查页面主要内容是否加载（如果没有加载说明需要登录）
        page_content = await self.page.evaluate('''() => {
            const main = document.querySelector('main, [role="main"], #app, #root, .content');
            return main ? main.innerText.length : document.body.innerText.length;
        }''')
        
        # 如果有登录弹窗或主要内容太短，说明需要登录
        if login_modal or signin_button or page_content < 200:
            print("\n" + "="*60)
            print("⚠️  检测到需要登录！")
            print("请在浏览器窗口中完成登录...")
            print("登录完成后在此窗口按 Enter 继续...")
            print("="*60 + "\n")
            try:
                input()
            except EOFError:
                print("(非交互模式，请手动关闭窗口继续)")
                import time
                time.sleep(60)  # 等待 60 秒
            print("✅ 检测到登录完成，继续执行...")
        else:
            print("✅ 页面已加载，无需登录")
        
        await self.page.wait_for_timeout(2000)
    
    async def scrape_page(self, url: str, page_name: str):
        """抓取单个页面"""
        print(f"\n{'='*60}")
        print(f"正在抓取: {page_name}")
        print(f"URL: {url}")
        print(f"{'='*60}")
        
        await self.page.goto(url, wait_until='networkidle', timeout=60000)
        await self.page.wait_for_timeout(3000)
        
        # 获取页面文本
        text = await self.page.evaluate('''() => document.body?.innerText || ""''')
        print(f"\n页面内容预览:\n{text[:2000]}...")
        
        # 获取 API 详情链接
        links = await self.page.evaluate('''() => {
            const links = [];
            document.querySelectorAll('a[href*="api-detail"]').forEach(a => {
                links.push({text: a.innerText.trim(), href: a.href});
            });
            return links;
        }''')
        
        if links:
            print(f"\n发现 {len(links)} 个 API 详情链接:")
            for link in links:
                print(f"  - {link['text']}: {link['href']}")
            self.api_links.extend(links)
        
        return text, links
    
    async def scrape_api_detail(self, url: str, api_id: str):
        """抓取 API 详情页面"""
        print(f"\n{'='*60}")
        print(f"正在抓取 API 详情: {api_id}")
        print(f"URL: {url}")
        print(f"{'='*60}")
        
        await self.page.goto(url, wait_until='networkidle', timeout=60000)
        await self.page.wait_for_timeout(3000)
        
        # 获取页面文本
        text = await self.page.evaluate('''() => document.body?.innerText || ""''')
        print(f"\n页面内容:\n{text}")
        
        # 获取表单参数
        params = await self.page.evaluate('''() => {
            const inputs = [];
            document.querySelectorAll('input, select, textarea').forEach(el => {
                const parent = el.closest('[class*="form"], [class*="param"], [class*="field"]');
                const label = parent?.querySelector('label, [class*="label"], [class*="name"]');
                inputs.push({
                    tag: el.tagName,
                    name: el.name || el.id || '',
                    placeholder: el.placeholder || '',
                    type: el.type || '',
                    required: el.required || false,
                    label: label?.innerText || ''
                });
            });
            return inputs;
        }''')
        print(f"\n表单参数: {json.dumps(params, ensure_ascii=False, indent=2)}")
        
        # 获取表格
        tables = await self.page.evaluate('''() => {
            const tableData = [];
            document.querySelectorAll('table').forEach((table, idx) => {
                const rows = [];
                table.querySelectorAll('tr').forEach(tr => {
                    const cells = [];
                    tr.querySelectorAll('td, th').forEach(cell => {
                        cells.push(cell.innerText.trim());
                    });
                    if (cells.length > 0) rows.push(cells);
                });
                if (rows.length > 0) tableData.push({idx, rows});
            });
            return tableData;
        }''')
        print(f"\n表格: {json.dumps(tables, ensure_ascii=False, indent=2)}")
        
        # 获取代码块
        codes = await self.page.evaluate('''() => {
            const codes = [];
            document.querySelectorAll('pre code, [class*="code"], [class*="example"]').forEach(el => {
                codes.push(el.innerText);
            });
            return codes;
        }''')
        print(f"\n代码块: {json.dumps(codes, ensure_ascii=False, indent=2)}")
        
        return {'text': text, 'params': params, 'tables': tables, 'codes': codes}
    
    async def close(self):
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()
            print("\n浏览器已关闭")


async def main():
    p = None
    scraper = RunningHubScraper()
    
    try:
        p = await async_playwright().start()
        scraper.webkit = p.webkit
        scraper.p = p
        
        await scraper.initialize()
        
        # 1. 打开第三方费用页面，等待登录
        await scraper.wait_for_login('https://www.runninghub.ai/third-party-fees')
        
        # 2. 抓取第三方费用页面
        text1, links1 = await scraper.scrape_page(
            'https://www.runninghub.ai/third-party-fees', 
            '第三方费用页面'
        )
        
        # 3. 抓取 Model API 页面
        text2, links2 = await scraper.scrape_page(
            'https://www.runninghub.ai/model-api',
            'Model API 页面'
        )
        
        # 合并所有链接
        all_links = {}
        for link in scraper.api_links:
            all_links[link['href']] = link
        
        # 4. 抓取示例 API 详情
        sample_urls = [
            ('https://www.runninghub.ai/call-api/api-detail/2004543847939751938?apiType=1', '2004543847939751938'),
        ]
        
        all_results = []
        for url, api_id in sample_urls:
            result = await scraper.scrape_api_detail(url, api_id)
            result['api_id'] = api_id
            result['url'] = url
            all_results.append(result)
        
        # 保存结果
        output = {
            'all_api_links': list(all_links.values()),
            'api_details': all_results
        }
        
        with open('scraped_data.json', 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        
        print(f"\n\n{'='*60}")
        print("✅ 数据抓取完成！")
        print(f"总共获取 {len(all_links)} 个 API 链接")
        print(f"详细分析了 {len(all_results)} 个 API 详情")
        print(f"数据已保存到 scraped_data.json")
        print("="*60)
        
        print("\n按 Enter 关闭浏览器...")
        try:
            input()
        except (EOFError, OSError):
            print("(非交互模式，将在 30 秒后自动关闭)")
            import time
            time.sleep(30)
        
    finally:
        await scraper.close()
        if p:
            await p.stop()


if __name__ == '__main__':
    asyncio.run(main())
