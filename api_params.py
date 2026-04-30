"""
RunningHub API SDK - 模型 API 详细参数配置
============================================

本文件包含所有可用 API 的详细参数信息。
参数来源：用户提供的 seedream-v5-lite 示例格式，以及从网页抓取的价格信息。

注意：标注 [待确认] 的参数需要从 RunningHub 控制台获取完整信息
"""

from dataclasses import dataclass, field
from typing import Literal, Any

# ============================================================
# 参数类型定义
# ============================================================

type ParamType = Literal["String", "Int", "Float", "Boolean", "List[String]", "List[Int]", "Object"]

@dataclass
class Parameter:
    """API 参数定义"""
    name: str                          # 参数名
    param_type: ParamType              # 参数类型
    required: bool                     # 是否必填
    description: str                   # 参数说明
    default: Any = None                # 默认值
    enum_values: list[str] | None = None  # 枚举值（如果有）
    range_min: int | None = None      # 数值范围最小值
    range_max: int | None = None      # 数值范围最大值
    max_items: int | None = None      # 数组最多项数
    max_length: int | None = None     # 文本最大长度
    min_length: int | None = None     # 文本最小长度
    max_size: str | None = None       # 文件大小限制

@dataclass
class APIEndpoint:
    """API 端点定义"""
    endpoint: str                      # API 端点路径
    method: str = "POST"               # HTTP 方法
    description: str = ""              # API 描述
    parameters: list[Parameter] = field(default_factory=list)  # 参数列表
    price: str = ""                     # 价格信息

# ============================================================
# 图像生成与处理 API
# ============================================================

IMAGE_APIS: dict[str, APIEndpoint] = {

    # ==================== Seedream V5 Lite ====================
    "seedream-v5-lite-t2i": APIEndpoint(
        endpoint="/seedream-v5-lite/text-to-image",
        description="Seedream V5 Lite 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
            Parameter("width", "Int", False, "输出图片宽度", default=1024, range_min=1024, range_max=2048),
            Parameter("height", "Int", False, "输出图片高度", default=1024, range_min=1024, range_max=2048),
            Parameter("resolution", "String", False, "输出分辨率", enum_values=["1k", "2k"]),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1", enum_values=["1:1", "16:9", "9:16", "4:3", "3:4"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.15/次"
    ),

    "seedream-v5-lite-i2i": APIEndpoint(
        endpoint="/seedream-v5-lite/image-to-image",
        description="Seedream V5 Lite 图生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
            Parameter("width", "Int", False, "输入范围值", range_min=1600, range_max=4704),
            Parameter("height", "Int", False, "输入范围值", range_min=1344, range_max=4096),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL，最多支持10项，每张10MB", max_items=10, max_size="10MB"),
            Parameter("sequentialImageGeneration", "String", False, "顺序图生成", default="disabled", enum_values=["disabled", "auto"]),
            Parameter("maxImages", "Int", False, "最大生成数量", default=1, range_min=1, range_max=15),
            Parameter("resolution", "String", False, "输出分辨率，优先级高于width×height", enum_values=["2k", "3k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.15/次"
    ),

    # ==================== Seedream ====================
    "seedream-t2i": APIEndpoint(
        endpoint="/seedream/text-to-image",
        description="Seedream 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
            Parameter("width", "Int", False, "输出图片宽度", default=1024),
            Parameter("height", "Int", False, "输出图片高度", default=1024),
            Parameter("resolution", "String", False, "输出分辨率", enum_values=["1k", "2k"]),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1", enum_values=["1:1", "16:9", "9:16"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    "seedream-i2i": APIEndpoint(
        endpoint="/seedream/image-to-image",
        description="Seedream 图生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL，最多支持10项，每张10MB", max_items=10),
            Parameter("width", "Int", False, "输出图片宽度"),
            Parameter("height", "Int", False, "输出图片高度"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", enum_values=["1k", "2k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== 全能图片 V1 ====================
    "rhart-image-v1-t2i": APIEndpoint(
        endpoint="/rhart-image-v1/text-to-image",
        description="全能图片V1 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.05/次"
    ),

    "rhart-image-v1-i2i": APIEndpoint(
        endpoint="/rhart-image-v1/image-to-image",
        description="全能图片V1 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.05/次"
    ),

    "rhart-image-v1-stable-t2i": APIEndpoint(
        endpoint="/rhart-image-v1-stable/text-to-image",
        description="全能图片V1 官方稳定版 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.2/次"
    ),

    "rhart-image-v1-stable-i2i": APIEndpoint(
        endpoint="/rhart-image-v1-stable/image-to-image",
        description="全能图片V1 官方稳定版 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.2/次"
    ),

    # ==================== 全能图片 V2 ====================
    "rhart-image-v2-t2i": APIEndpoint(
        endpoint="/rhart-image-v2/text-to-image",
        description="全能图片V2 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.16/次"
    ),

    "rhart-image-v2-i2i": APIEndpoint(
        endpoint="/rhart-image-v2/image-to-image",
        description="全能图片V2 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.16/次"
    ),

    "rhart-image-v2-stable-t2i": APIEndpoint(
        endpoint="/rhart-image-v2-stable/text-to-image",
        description="全能图片V2 官方稳定版 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.49-0.99/次"
    ),

    "rhart-image-v2-stable-i2i": APIEndpoint(
        endpoint="/rhart-image-v2-stable/image-to-image",
        description="全能图片V2 官方稳定版 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.49-0.99/次"
    ),

    # ==================== 全能图片 PRO ====================
    "rhart-image-pro-t2i": APIEndpoint(
        endpoint="/rhart-image-pro/text-to-image",
        description="全能图片PRO 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.4-0.5/次"
    ),

    "rhart-image-pro-i2i": APIEndpoint(
        endpoint="/rhart-image-pro/image-to-image",
        description="全能图片PRO 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.4-0.5/次"
    ),

    "rhart-image-pro-stable-t2i": APIEndpoint(
        endpoint="/rhart-image-pro-stable/text-to-image",
        description="全能图片PRO 官方稳定版 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k", "8k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.8-1.5/次"
    ),

    "rhart-image-pro-stable-i2i": APIEndpoint(
        endpoint="/rhart-image-pro-stable/image-to-image",
        description="全能图片PRO 官方稳定版 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k", "8k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.8-1.5/次"
    ),

    "rhart-image-pro-ultra-t2i": APIEndpoint(
        endpoint="/rhart-image-pro-ultra/text-to-image",
        description="全能图片PRO Ultra 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="4k", enum_values=["2k", "4k"]),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.98-1.12/次"
    ),

    "rhart-image-pro-ultra-i2i": APIEndpoint(
        endpoint="/rhart-image-pro-ultra/image-to-image",
        description="全能图片PRO Ultra 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="4k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="¥0.98-1.12/次"
    ),

    # ==================== 全能图片 G ====================
    "rhart-image-g-t2i": APIEndpoint(
        endpoint="/rhart-image-g/text-to-image",
        description="全能图片G 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    "rhart-image-g-i2i": APIEndpoint(
        endpoint="/rhart-image-g/image-to-image",
        description="全能图片G 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== 全能图片 X ====================
    "rhart-image-x-t2i": APIEndpoint(
        endpoint="/rhart-image-x/text-to-image",
        description="全能图片X 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    "rhart-image-x-i2i": APIEndpoint(
        endpoint="/rhart-image-x/image-to-image",
        description="全能图片X 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== Qwen Image ====================
    "qwen-image-t2i": APIEndpoint(
        endpoint="/qwen-image/text-to-image",
        description="Qwen Image 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    "qwen-image-i2i": APIEndpoint(
        endpoint="/qwen-image/image-to-image",
        description="Qwen Image 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== 悠船 AI 绘图 ====================
    "youchuan-t2i": APIEndpoint(
        endpoint="/youchuan-image/text-to-image",
        description="悠船 AI 绘图 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    "youchuan-i2i": APIEndpoint(
        endpoint="/youchuan-image/image-to-image",
        description="悠船 AI 绘图 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== Z-Image ====================
    "z-image-t2i": APIEndpoint(
        endpoint="/z-image/text-to-image",
        description="Z-Image 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== Wan Image ====================
    "wan-image-t2i": APIEndpoint(
        endpoint="/wan-image/text-to-image",
        description="Wan Image 文生图",
        parameters=[
            Parameter("prompt", "String", True, "文本提示词"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    "wan-image-i2i": APIEndpoint(
        endpoint="/wan-image/image-to-image",
        description="Wan Image 图生图",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
            Parameter("resolution", "String", False, "输出分辨率", default="1k"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),

    # ==================== 基础算法 F ====================
    "basic-algo-f": APIEndpoint(
        endpoint="/basic-algo-f/image-to-image",
        description="基础算法F 图像处理",
        parameters=[
            Parameter("prompt", "String", False, "文本提示词"),
            Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
            Parameter("webhookUrl", "String", False, "Webhook 回调地址"),
        ],
        price="[待确认]"
    ),
}


# ============================================================
# 视频生成与处理 API
# ============================================================

VIDEO_APIS: dict[str, APIEndpoint] = {
    # (待补充...)
}


# ============================================================
# 音频生成与处理 API
# ============================================================

AUDIO_APIS: dict[str, APIEndpoint] = {
    # (待补充...)
}


# ============================================================
# 3D 生成与处理 API
# ============================================================

3D_APIS: dict[str, APIEndpoint] = {
    # (待补充...)
}


# ============================================================
# 辅助函数
# ============================================================

def get_api_params(model_key: str) -> list[Parameter]:
    """获取 API 参数列表"""
    for apis in [IMAGE_APIS, VIDEO_APIS, AUDIO_APIS, 3D_APIS]:
        if model_key in apis:
            return apis[model_key].parameters
    return []


def get_required_params(model_key: str) -> list[str]:
    """获取必填参数列表"""
    params = get_api_params(model_key)
    return [p.name for p in params if p.required]


def get_optional_params(model_key: str) -> dict[str, Any]:
    """获取可选参数及其默认值"""
    params = get_api_params(model_key)
    return {p.name: p.default for p in params if not p.required and p.default is not None}


def print_api_params(model_key: str) -> None:
    """打印 API 参数详情"""
    for apis in [IMAGE_APIS, VIDEO_APIS, AUDIO_APIS, 3D_APIS]:
        if model_key in apis:
            api = apis[model_key]
            print(f"\n{'='*60}")
            print(f"API: {api.endpoint}")
            print(f"描述: {api.description}")
            print(f"价格: {api.price}")
            print(f"{'='*60}")
            print(f"\n{'参数名':<30} {'类型':<15} {'必填':<6} {'说明'}")
            print("-" * 80)
            for p in api.parameters:
                required = "✅" if p.required else "❌"
                enum_str = f" ({', '.join(p.enum_values)})" if p.enum_values else ""
                range_str = f" [{p.range_min}-{p.range_max}]" if p.range_min else ""
                desc = f"{p.description}{enum_str}{range_str}"
                print(f"{p.name:<30} {p.param_type:<15} {required:<6} {desc}")
            break
    else:
        print(f"未找到 API: {model_key}")
