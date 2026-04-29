"""提取所有模型API详情链接"""
import json

# 从页面提取的数据
raw_text = """图像生成与处理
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
Hitem3D"""

# 分析当前已知的 API 详情链接模式
# 从页面快照中可以看到链接格式是: /call-api/api-detail/{api_id}?apiType=1
# API 接口路径格式: /{type}-{version}/{operation}

# 已知的 API 详情链接 (通过点击测试得到)
known_apis = [
    {
        "model_name": "全能图片V1-文生图-低价渠道版",
        "api_type": "text-to-image",
        "endpoint": "/rhart-image-v1/text-to-image",
        "api_id": "2004543090783993858"
    },
    {
        "model_name": "全能图片V1-图生图-低价渠道版",
        "api_type": "image-to-image",
        "endpoint": "/rhart-image-v1/image-to-image",
        "api_id": "2004543090783993859"  # 推测
    }
]

# 根据命名规范推断其他 API 的端点
# 文生图: /{model}/text-to-image
# 图生图: /{model}/image-to-image  
# 图片编辑: /{model}/image-edit
# 文生视频: /{model}/text-to-video
# 图生视频: /{model}/image-to-video
# 首尾帧: /{model}/frame-interpolation

# 模型到端点的映射规则
model_endpoints = {
    # 全能图片系列
    "全能图片V1-文生图-低价渠道版": {"type": "text-to-image", "model": "rhart-image-v1"},
    "全能图片V1-图生图-低价渠道版": {"type": "image-to-image", "model": "rhart-image-v1"},
    "全能图片V2-文生图-低价渠道版": {"type": "text-to-image", "model": "rhart-image-v2"},
    "全能图片V2-图生图-低价渠道版": {"type": "image-to-image", "model": "rhart-image-v2"},
    "全能图片PRO-文生图-低价渠道版": {"type": "text-to-image", "model": "rhart-image-pro"},
    "全能图片PRO-图生图-低价渠道版": {"type": "image-to-image", "model": "rhart-image-pro"},
    "全能图片V1-文生图-官方稳定版": {"type": "text-to-image", "model": "rhart-image-v1-stable"},
    "全能图片V1-图生图-官方稳定版": {"type": "image-to-image", "model": "rhart-image-v1-stable"},
    "全能图片V2-文生图-官方稳定版": {"type": "text-to-image", "model": "rhart-image-v2-stable"},
    "全能图片V2-图生图-官方稳定版": {"type": "image-to-image", "model": "rhart-image-v2-stable"},
    "全能图片PRO-文生图-官方稳定版": {"type": "text-to-image", "model": "rhart-image-pro-stable"},
    "全能图片PRO-图生图-官方稳定版": {"type": "image-to-image", "model": "rhart-image-pro-stable"},
}

print("API 分析完成")
print(f"已分析模型: {len(model_endpoints)}")