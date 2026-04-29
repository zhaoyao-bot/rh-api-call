"""获取价格页面上所有"图像生成与处理"模型的 API 详情链接"""

# 基于之前获取的页面内容，图像生成与处理下的模型包括：
# - 全能图片（包含多个子版本）
# - 基础算法F
# - 全能图片G
# - Seedream
# - Qwen Image
# - 悠船 AI 绘图
# - Z-Image
# - 全能图片X
# - Wan Image Models

# 模型名称到页面 title 的映射（从页面快照中获取）
IMAGE_MODELS_FROM_PAGE = [
    # 全能图片系列
    ("全能图片PRO-文生图-低价渠道版", "rhart-image-pro/text-to-image", "text-to-image"),
    ("全能图片PRO-图生图-低价渠道版", "rhart-image-pro/image-to-image", "image-to-image"),
    ("全能图片V2-图生图-低价渠道版", "rhart-image-v2/image-to-image", "image-to-image"),
    ("全能图片V2-文生图-低价渠道版", "rhart-image-v2/text-to-image", "text-to-image"),
    ("全能图片V1-图生图-官方稳定版", "rhart-image-v1-stable/image-to-image", "image-to-image"),
    ("全能图片V1-文生图-官方稳定版", "rhart-image-v1-stable/text-to-image", "text-to-image"),
    ("全能图片V2-图生图-官方稳定版", "rhart-image-v2-stable/image-to-image", "image-to-image"),
    ("全能图片V2-文生图-官方稳定版", "rhart-image-v2-stable/text-to-image", "text-to-image"),
    ("全能图片PRO-图生图Ultra-官方稳定版", "rhart-image-pro-ultra/image-to-image", "image-to-image"),
    ("全能图片PRO-文生图Ultra-官方稳定版", "rhart-image-pro-ultra/text-to-image", "text-to-image"),
    ("全能图片PRO-文生图-官方稳定版", "rhart-image-pro-stable/text-to-image", "text-to-image"),
    ("全能图片PRO-图生图-官方稳定版", "rhart-image-pro-stable/image-to-image", "image-to-image"),
    ("全能图片V1-文生图-低价渠道版", "rhart-image-v1/text-to-image", "text-to-image"),
    ("全能图片V1-图生图-低价渠道版", "rhart-image-v1/image-to-image", "image-to-image"),

    # 其他图像模型（端点待确认）
    ("基础算法F", "/basic-algo-f/image-to-image", "image-to-image"),
    ("全能图片G", "/rhart-image-g/text-to-image", "text-to-image"),
    ("Seedream", "/seedream/text-to-image", "text-to-image"),
    ("Qwen Image", "/qwen-image/text-to-image", "text-to-image"),
    ("悠船 AI 绘图", "/youchuan-image/text-to-image", "text-to-image"),
    ("Z-Image", "/z-image/text-to-image", "text-to-image"),
    ("全能图片X", "/rhart-image-x/text-to-image", "text-to-image"),
    ("Wan Image Models", "/wan-image/text-to-image", "text-to-image"),
]

# 完整的端点映射
IMAGE_MODEL_ENDPOINTS = {
    # 全能图片 V1 系列
    "全能图片V1-文生图-低价渠道版": "/rhart-image-v1/text-to-image",
    "全能图片V1-图生图-低价渠道版": "/rhart-image-v1/image-to-image",
    "全能图片V1-文生图-官方稳定版": "/rhart-image-v1-stable/text-to-image",
    "全能图片V1-图生图-官方稳定版": "/rhart-image-v1-stable/image-to-image",

    # 全能图片 V2 系列
    "全能图片V2-文生图-低价渠道版": "/rhart-image-v2/text-to-image",
    "全能图片V2-图生图-低价渠道版": "/rhart-image-v2/image-to-image",
    "全能图片V2-文生图-官方稳定版": "/rhart-image-v2-stable/text-to-image",
    "全能图片V2-图生图-官方稳定版": "/rhart-image-v2-stable/image-to-image",

    # 全能图片 PRO 系列
    "全能图片PRO-文生图-低价渠道版": "/rhart-image-pro/text-to-image",
    "全能图片PRO-图生图-低价渠道版": "/rhart-image-pro/image-to-image",
    "全能图片PRO-文生图-官方稳定版": "/rhart-image-pro-stable/text-to-image",
    "全能图片PRO-图生图-官方稳定版": "/rhart-image-pro-stable/image-to-image",
    "全能图片PRO-文生图Ultra-官方稳定版": "/rhart-image-pro-ultra/text-to-image",
    "全能图片PRO-图生图Ultra-官方稳定版": "/rhart-image-pro-ultra/image-to-image",

    # 其他图像模型
    "基础算法F": "/basic-algo-f/image-to-image",
    "全能图片G-文生图": "/rhart-image-g/text-to-image",
    "全能图片G-图生图": "/rhart-image-g/image-to-image",
    "Seedream-文生图": "/seedream/text-to-image",
    "Qwen Image-文生图": "/qwen-image/text-to-image",
    "Qwen Image-图生图": "/qwen-image/image-to-image",
    "悠船 AI 绘图-文生图": "/youchuan-image/text-to-image",
    "悠船 AI 绘图-图生图": "/youchuan-image/image-to-image",
    "Z-Image-文生图": "/z-image/text-to-image",
    "全能图片X-文生图": "/rhart-image-x/text-to-image",
    "全能图片X-图生图": "/rhart-image-x/image-to-image",
    "Wan Image-文生图": "/wan-image/text-to-image",
    "Wan Image-图生图": "/wan-image/image-to-image",
}

# 价格信息
IMAGE_MODEL_PRICES = {
    "全能图片V1-文生图-低价渠道版": "¥0.05/次",
    "全能图片V1-图生图-低价渠道版": "¥0.05/次",
    "全能图片V2-文生图-低价渠道版": "¥0.16/次",
    "全能图片V2-图生图-低价渠道版": "¥0.16/次",
    "全能图片PRO-文生图-低价渠道版": "¥0.4-0.5/次",
    "全能图片PRO-图生图-低价渠道版": "¥0.4-0.5/次",
    "全能图片V1-文生图-官方稳定版": "¥0.2/次",
    "全能图片V1-图生图-官方稳定版": "¥0.2/次",
    "全能图片V2-文生图-官方稳定版": "¥0.49-0.99/次",
    "全能图片V2-图生图-官方稳定版": "¥0.49-0.99/次",
    "全能图片PRO-文生图-官方稳定版": "¥0.8-1.5/次",
    "全能图片PRO-图生图-官方稳定版": "¥0.8-1.5/次",
    "全能图片PRO-文生图Ultra-官方稳定版": "¥0.98-1.12/次",
    "全能图片PRO-图生图Ultra-官方稳定版": "¥0.98-1.12/次",
}

print("=" * 80)
print("图像生成与处理 - 模型端点映射")
print("=" * 80)
for name, endpoint in IMAGE_MODEL_ENDPOINTS.items():
    price = IMAGE_MODEL_PRICES.get(name, "待确认")
    print(f"• {name}")
    print(f"  端点: {endpoint}")
    print(f"  价格: {price}")
    print()

print(f"\n总计: {len(IMAGE_MODEL_ENDPOINTS)} 个 API 端点")