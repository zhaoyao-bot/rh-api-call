#!/usr/bin/env python3
"""解析抓取的文本数据并保存为结构化 JSON"""
import json
import re

# 从 playwright-cli eval 获取的原始文本
raw_text = """API中心
调用记录
API密钥
文档中心
API价格
22,726
10.6
模型API价格
AI 应用/工作流节点调用 API 价格
图像生成与处理
全能图片
基础算法F
全能图片G
Seedream
Qwen Image
悠船 AI 绘图
Z-Image
全能图片X
Wan Image Models
视频生成与处理
全能视频S
可灵
Wan Video Models
海螺AI
Vidu
全能视频X
全能视频V
Seedance
悠船 AI 视频
LTX-2.3
pixverse
可灵 3.0
Seedance2.0
RH超分
Happyhorse
音频生成与处理
Minimax Hailuo Audio
Suno
3D 生成与处理
混元 3D
Hitem3D
全能图片
全能图片PRO-文生图-低价渠道版
API详情
resolution	价格 (￥)
1k	0.4/次
2k	0.4/次
4k	0.5/次
全能图片PRO-图生图-低价渠道版
API详情
resolution	价格 (￥)
1k	0.4/次
2k	0.4/次
4k	0.5/次
全能图片V2-图生图-低价渠道版
API详情
resolution	价格 (￥)
1k	0.16/次
2k	0.16/次
4k	0.2/次
全能图片V2-文生图-低价渠道版
API详情
resolution	价格 (￥)
1k	0.16/次
2k	0.16/次
4k	0.2/次
全能图片V1-图生图-官方稳定版
API详情
价格
每次调用仅需 ¥0.2
全能图片V1-文生图-官方稳定版
API详情
价格
每次调用仅需 ¥0.2
全能图片V2-图生图-官方稳定版
API详情
resolution	价格 (￥)
1k	0.49/次
2k	0.74/次
4k	0.99/次
全能图片V2-文生图-官方稳定版
API详情
resolution	价格 (￥)
1k	0.49/次
2k	0.74/次
4k	0.99/次
全能图片PRO-图生图Ultra-官方稳定版
API详情
resolution	价格 (￥)
4k	0.98/次
8k	1.12/次
全能图片PRO-文生图Ultra-官方稳定版
API详情
resolution	价格 (￥)
4k	0.98/次
8k	1.12/次
全能图片PRO-文生图-官方稳定版
API详情
resolution	价格 (￥)	备注
1k	0.8/次	官方稳定版
2k	1/次	官方稳定版
4k	1.5/次	官方稳定版
全能图片PRO-图生图-官方稳定版
API详情
resolution	价格 (￥)	备注
1k	0.8/次	官方稳定版
2k	1/次	官方稳定版
4k	1.5/次	官方稳定版
全能图片V1-文生图-低价渠道版
API详情
价格
每次调用仅需 ¥0.05
全能图片V1-图生图-低价渠道版
API详情
价格
每次调用仅需 ¥0.05"""

# 解析数据
categories = {
    '图像生成与处理': ['全能图片', '基础算法F', '全能图片G', 'Seedream', 'Qwen Image', '悠船 AI 绘图', 'Z-Image', '全能图片X', 'Wan Image Models'],
    '视频生成与处理': ['全能视频S', '可灵', 'Wan Video Models', '海螺AI', 'Vidu', '全能视频X', '全能视频V', 'Seedance', '悠船 AI 视频', 'LTX-2.3', 'pixverse', '可灵 3.0', 'Seedance2.0', 'RH超分', 'Happyhorse'],
    '音频生成与处理': ['Minimax Hailuo Audio', 'Suno'],
    '3D 生成与处理': ['混元 3D', 'Hitem3D']
}

def parse_pricing_table(text):
    """解析价格表格"""
    lines = text.strip().split('\n')
    result = []
    current_item = None
    
    for line in lines:
        line = line.strip()
        if not line or line == 'API详情':
            continue
        
        # 检查是否是模型名称
        if '全能图片' in line or '基础算法' in line or 'Seedream' in line or 'Qwen' in line or '悠船' in line or 'Z-Image' in line or 'Wan' in line:
            if current_item:
                result.append(current_item)
            current_item = {'name': line, 'pricing': []}
        elif current_item:
            # 解析价格行
            if '¥' in line:
                current_item['pricing'].append({'type': 'fixed', 'text': line})
            elif '\t' in line:
                parts = line.split('\t')
                if len(parts) >= 2:
                    resolution = parts[0]
                    price = parts[1]
                    note = parts[2] if len(parts) > 2 else ''
                    current_item['pricing'].append({
                        'type': 'tiered',
                        'resolution': resolution,
                        'price': price,
                        'note': note
                    })
    
    if current_item:
        result.append(current_item)
    
    return result

# 提取价格数据
lines = raw_text.split('\n')
data = []
current_category = None
current_item = None

for i, line in enumerate(lines):
    line = line.strip()
    
    # 检测类别
    if line in categories:
        current_category = line
        continue
    
    # 检测模型名称（价格数据前的名称）
    if current_category and ('全能图片' in line or '全能视频' in line or '基础算法' in line) and '¥' not in line and 'k' not in line and '/' not in line:
        if current_item:
            data.append(current_item)
        current_item = {
            'category': current_category,
            'name': line,
            'pricing': []
        }
    elif current_item and line:
        # 解析价格
        if '¥' in line:
            current_item['pricing'].append({'type': 'fixed', 'text': line})
        elif '\t' in line:
            parts = line.split('\t')
            if len(parts) >= 2 and any(c.isdigit() for c in parts[0]):
                current_item['pricing'].append({
                    'type': 'tiered',
                    'resolution': parts[0],
                    'price': parts[1],
                    'note': parts[2] if len(parts) > 2 else ''
                })

if current_item:
    data.append(current_item)

# 整理数据
output = {
    'page': 'https://www.runninghub.ai/third-party-fees',
    'title': '模型API价格',
    'description': 'AI 应用/工作流节点调用 API 价格',
    'models': data
}

# 保存
with open('scraped_data.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"✅ 数据解析完成！")
print(f"   - 共 {len(data)} 个模型价格")
print(f"   - 数据已保存到 scraped_data.json")
