"""使用 Playwright 抓取 RunningHub 模型 API 信息 - 增强版"""
import asyncio
import json
from playwright.async_api import async_playwright


class ChromeConnector:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        
    async def connect_to_chrome(self):
        """使用 Chrome 用户数据目录启动浏览器"""
        p = await async_playwright().start()
        self.p = p
        
        chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        user_data_dir = "~/Library/Application Support/Google/Chrome"
        
        print(f"正在启动 Chrome...")
        
        try:
            self.context = await p.chromium.launch_persistent_context(
                user_data_dir,
                channel='chrome',
                headless=False,
                args=['--disable-blink-features=AutomationControlled']
            )
            self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
            print("✅ 已启动 Chrome 并加载用户配置")
        except Exception as e:
            print(f"⚠️ 启动失败: {e}")
            self.browser = await p.chromium.launch(headless=False)
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()
            print("⚠️ 已使用 Playwright Chromium，请在浏览器中登录")
            input("登录完成后按 Enter 继续...")
        
        print(f"✅ 浏览器就绪")
    
    async def check_and_wait_for_login(self):
        """检查是否需要登录，如果需要则等待"""
        # 检查登录弹窗
        login_text = await self.page.evaluate('''() => {
            const text = document.body.innerText;
            return text.includes('登录') && (text.includes('验证码登录') || text.includes('密码登录'));
        }''')
        
        if login_text:
            print("\n⚠️  检测到登录弹窗！")
            print("请在浏览器中完成登录或关闭登录弹窗...")
            print("完成后按 Enter 继续...")
            try:
                input()
            except EOFError:
                import time
                time.sleep(60)
            print("✅ 继续执行...")
            await self.page.wait_for_timeout(2000)
    
    async def scroll_and_load(self, max_scrolls=5):
        """滚动页面加载更多内容"""
        print("正在滚动加载更多内容...")
        for i in range(max_scrolls):
            # 获取当前高度
            height = await self.page.evaluate("document.body.scrollHeight")
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await self.page.wait_for_timeout(1500)
            
            # 检查是否加载了新内容
            new_height = await self.page.evaluate("document.body.scrollHeight")
            if new_height == height:
                print(f"  第 {i+1} 次滚动: 已到达底部")
                break
            print(f"  第 {i+1} 次滚动: {height} -> {new_height}")
    
    async def scrape_list_page(self, url: str, page_name: str):
        """抓取列表页面"""
        print(f"\n{'='*60}")
        print(f"正在抓取: {page_name}")
        print(f"URL: {url}")
        print(f"{'='*60}")
        
        await self.page.goto(url, wait_until='networkidle', timeout=60000)
        await self.page.wait_for_timeout(3000)
        
        # 检测登录弹窗并等待
        await self.check_and_wait_for_login()
        
        # 滚动加载
        await self.scroll_and_load(10)
        
        # 回到顶部
        await self.page.evaluate("window.scrollTo(0, 0)")
        await self.page.wait_for_timeout(500)
        
        # 获取页面文本
        text = await self.page.evaluate('''() => document.body?.innerText || ""''')
        print(f"\n页面内容预览 (前3000字符):\n{text[:3000]}...")
        
        # 获取所有 API 详情链接
        links = await self.page.evaluate('''() => {
            const links = [];
            document.querySelectorAll('a[href*="api-detail"]').forEach(a => {
                // 获取父元素的名称信息
                let name = '';
                const parent = a.closest('[class*="card"], [class*="item"], [class*="model"], [class*="api"]');
                if (parent) {
                    const title = parent.querySelector('h1, h2, h3, h4, [class*="title"], [class*="name"]');
                    name = title?.innerText || '';
                }
                links.push({
                    text: a.innerText.trim() || name,
                    href: a.href,
                    name: name
                });
            });
            return links;
        }''')
        
        print(f"\n发现 {len(links)} 个 API 链接:")
        for link in links[:20]:
            print(f"  - {link['name'] or link['text']}: {link['href']}")
        
        return text, links
    
    async def scrape_api_detail(self, url: str):
        """抓取 API 详情"""
        print(f"\n{'='*60}")
        print(f"正在抓取 API 详情: {url}")
        print(f"{'='*60}")
        
        await self.page.goto(url, wait_until='networkidle', timeout=60000)
        await self.page.wait_for_timeout(3000)
        
        # 检测登录弹窗
        await self.check_and_wait_for_login()
        
        # 获取页面文本
        text = await self.page.evaluate('''() => document.body?.innerText || ""''')
        print(f"\n页面内容:\n{text[:5000]}")
        
        # 获取请求参数
        params = await self.page.evaluate('''() => {
            const inputs = [];
            document.querySelectorAll('input, select, textarea').forEach(el => {
                const parent = el.closest('[class*="form"], [class*="param"], [class*="field"], [class*="row"]');
                const labelEl = parent?.querySelector('label, [class*="label"], [class*="name"], [class*="title"]');
                const descEl = parent?.querySelector('[class*="desc"], [class*="description"], [class*="help"]');
                
                // 获取选项
                let options = [];
                if (el.tagName === 'SELECT') {
                    el.querySelectorAll('option').forEach(opt => {
                        options.push({value: opt.value, text: opt.innerText.trim()});
                    });
                }
                
                inputs.push({
                    tag: el.tagName,
                    name: el.name || el.id || '',
                    placeholder: el.placeholder || el.title || '',
                    type: el.type || '',
                    required: el.required || el.getAttribute('aria-required') === 'true',
                    label: labelEl?.innerText || '',
                    description: descEl?.innerText || '',
                    options: options
                });
            });
            return inputs;
        }''')
        print(f"\n参数: {json.dumps(params, ensure_ascii=False, indent=2)}")
        
        # 获取表格
        tables = await self.page.evaluate('''() => {
            const tableData = [];
            document.querySelectorAll('table').forEach(table => {
                const rows = [];
                table.querySelectorAll('tr').forEach(tr => {
                    const cells = [];
                    tr.querySelectorAll('td, th').forEach(cell => {
                        cells.push(cell.innerText.trim());
                    });
                    if (cells.length > 0) rows.push(cells);
                });
                if (rows.length > 0) tableData.push(rows);
            });
            return tableData;
        }''')
        if tables:
            print(f"\n表格: {json.dumps(tables, ensure_ascii=False, indent=2)}")
        
        # 获取代码示例
        codes = await self.page.evaluate('''() => {
            const codes = [];
            document.querySelectorAll('pre code, [class*="code"], [class*="example"]').forEach(el => {
                const code = el.innerText;
                if (code && code.length > 10) {
                    codes.push(code);
                }
            });
            return codes;
        }''')
        if codes:
            print(f"\n代码示例: {json.dumps(codes, ensure_ascii=False, indent=2)}")
        
        # 获取模型名称和描述
        model_info = await self.page.evaluate('''() => {
            const info = {};
            
            // 标题
            const title = document.querySelector('h1, h2, [class*="title"]:not([class*="card"])');
            if (title) info.title = title.innerText.trim();
            
            // 描述
            const desc = document.querySelector('[class*="description"], [class*="desc"], meta[name="description"]');
            if (desc) info.description = desc.innerText?.trim() || desc.content;
            
            // 接口路径
            const endpoint = document.querySelector('[class*="endpoint"], code');
            if (endpoint) info.endpoint = endpoint.innerText.trim();
            
            // 价格
            const price = document.querySelector('[class*="price"], [class*="fee"]');
            if (price) info.price = price.innerText.trim();
            
            // API 类型
            const apiType = document.querySelector('[class*="type"], [class*="tag"]');
            if (apiType) info.apiType = apiType.innerText.trim();
            
            return info;
        }''')
        print(f"\n模型信息: {json.dumps(model_info, ensure_ascii=False, indent=2)}")
        
        return {
            'url': url,
            'text': text,
            'params': params,
            'tables': tables,
            'codes': codes,
            'model_info': model_info
        }
    
    async def close(self):
        """关闭连接"""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.p:
            await self.p.stop()
        print("\n连接已关闭")


async def main():
    connector = ChromeConnector()
    all_results = {'third_party_fees': [], 'model_api': [], 'api_details': []}
    
    try:
        await connector.connect_to_chrome()
        
        # 1. 抓取第三方费用页面
        _, links1 = await connector.scrape_list_page(
            'https://www.runninghub.ai/third-party-fees', 
            '第三方费用页面'
        )
        all_results['third_party_fees'] = links1
        
        # 2. 抓取 Model API 页面
        _, links2 = await connector.scrape_list_page(
            'https://www.runninghub.ai/model-api',
            'Model API 页面'
        )
        all_results['model_api'] = links2
        
        # 合并所有链接
        all_links = {}
        for link in links1 + links2:
            all_links[link['href']] = link
        
        print(f"\n\n{'='*60}")
        print(f"总共发现 {len(all_links)} 个 API")
        print("="*60)
        
        # 3. 抓取每个 API 详情
        if all_links:
            sample_urls = list(all_links.keys())[:10]  # 最多抓取 10 个
            for i, url in enumerate(sample_urls):
                print(f"\n[{i+1}/{len(sample_urls)}] 正在抓取详情...")
                try:
                    result = await connector.scrape_api_detail(url)
                    all_results['api_details'].append(result)
                except Exception as e:
                    print(f"⚠️ 抓取失败: {e}")
        
        # 保存结果
        with open('scraped_data.json', 'w', encoding='utf-8') as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2)
        
        print(f"\n\n{'='*60}")
        print("✅ 完成！")
        print(f"第三方费用 API 数: {len(links1)}")
        print(f"Model API 数: {len(links2)}")
        print(f"API 详情数: {len(all_results['api_details'])}")
        print("数据已保存到 scraped_data.json")
        print("="*60)
        
    finally:
        await connector.close()


if __name__ == '__main__':
    asyncio.run(main())
