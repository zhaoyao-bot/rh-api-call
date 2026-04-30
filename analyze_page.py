"""抓取 RunningHub API 文档信息 - 增强版"""
import requests
from bs4 import BeautifulSoup
import json
import re

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def fetch_and_analyze(url: str) -> dict:
    """获取并分析页面内容"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 检查是否有 JSON 数据嵌入
        json_data = []
        for script in soup.find_all('script'):
            if script.string:
                # 查找包含 API 相关信息的脚本
                if 'api' in script.string.lower() or 'model' in script.string.lower():
                    # 尝试提取 JSON
                    matches = re.findall(r'\{[^{}]*"[^"]*":\s*[^{}]+\}', script.string)
                    for m in matches[:5]:
                        try:
                            json_data.append(json.loads(m))
                        except:
                            pass
        
        # 检查页面标题和主要内容
        title = soup.find('title')
        
        # 检查是否有预渲染的数据
        pre_rendered = []
        for script in soup.find_all('script', type='application/json'):
            try:
                data = json.loads(script.string)
                pre_rendered.append(data)
            except:
                pass
        
        return {
            'url': url,
            'status': response.status_code,
            'title': title.get_text() if title else None,
            'html_length': len(response.text),
            'script_count': len(soup.find_all('script')),
            'json_data_count': len(json_data),
            'pre_rendered_count': len(pre_rendered),
            'body_text_preview': soup.body.get_text()[:500] if soup.body else None,
        }
    except Exception as e:
        return {'url': url, 'error': str(e)}

def main():
    result = fetch_and_analyze('https://www.runninghub.cn/call-api')
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
