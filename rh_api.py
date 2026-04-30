"""RunningHub API SDK - 模型 API 调用封装"""

import os
import time
from typing import Any, Literal

import requests
from dataclasses import dataclass, field
from enum import Enum
from dotenv import load_dotenv

# 加载 .env 文件
_ = load_dotenv()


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


class TaskStatus(Enum):
    """任务状态枚举"""
    QUEUED = "QUEUED"      # 排队中
    RUNNING = "RUNNING"    # 运行中
    SUCCESS = "SUCCESS"    # 成功
    FAILED = "FAILED"      # 失败


@dataclass
class ModelConfig:
    """模型配置"""
    name: str                           # 模型名称（显示用）
    endpoint: str                       # API 端点路径，如 /rhart-image-v1/text-to-image
    category: str                       # 类别：image, video, audio, 3d
    operation: str                      # 操作类型：text-to-image, image-to-image, etc.
    parameters: list[Parameter] = field(default_factory=list)  # API 参数列表
    price: str = ""                      # 价格信息


# API 响应的 JSON 数据结构
type ApiResponse = dict[str, object]


@dataclass
class TaskResult:
    """任务结果"""
    task_id: str
    status: TaskStatus
    results: list[dict[str, object]] | None = None
    error_code: str = ""
    error_message: str = ""
    usage: dict[str, object] | None = None

    @property
    def is_success(self) -> bool:
        return self.status == TaskStatus.SUCCESS

    @property
    def output_urls(self) -> list[str]:
        """获取所有输出文件的 URL"""
        if not self.results:
            return []
        return [str(r.get('url', '')) for r in self.results if r.get('url')]


class RunningHubAPI:
    """RunningHub API 客户端"""

    BASE_URL: str = "https://www.runninghub.ai/openapi/v2"
    UPLOAD_URL: str = "https://www.runninghub.cn/openapi/v2/media/upload/binary"

    def __init__(self, api_key: str | None = None):
        """
        初始化 API 客户端

        Args:
            api_key: API Key，如果为 None 则从环境变量 RUNNINGHUB_API_KEY 读取
        """
        self.api_key: str | None = api_key or os.getenv("RUNNINGHUB_API_KEY")
        if not self.api_key:
            raise ValueError("API Key 未设置，请通过参数传入或设置 RUNNINGHUB_API_KEY 环境变量")

        self.session: requests.Session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        })

    # ============================================================
    # 预定义模型配置 - 图像生成与处理（详细参数）
    # ============================================================

    # 支持的图片比例
    ASPECT_RATIOS: list[str] = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9"]

    # 支持的分辨率
    RESOLUTIONS: list[str] = ["1k", "2k", "4k", "8k"]

    # 通用 Webhook 参数
    WEBHOOK_PARAM = Parameter("webhookUrl", "String", False, "Webhook 回调地址，任务完成时会向该地址发送 POST 请求")

    MODEL_CONFIGS: dict[str, ModelConfig] = {

        # ==================== Seedream V5 Lite ====================
        # 详细参数来源：用户提供示例 + RunningHub 官网文档
        "seedream-v5-lite-t2i": ModelConfig(
            name="Seedream V5 Lite-文生图",
            endpoint="/seedream-v5-lite/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
                Parameter("width", "Int", False, "输出图片宽度", range_min=1024, range_max=2048),
                Parameter("height", "Int", False, "输出图片高度", range_min=1024, range_max=2048),
                Parameter("resolution", "String", False, "输出分辨率", enum_values=["1k", "2k"]),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1", enum_values=["1:1", "16:9", "9:16", "4:3", "3:4"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.15/次"
        ),
        "seedream-v5-lite-i2i": ModelConfig(
            name="Seedream V5 Lite-图生图",
            endpoint="/seedream-v5-lite/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
                Parameter("width", "Int", False, "输入范围值", range_min=1600, range_max=4704),
                Parameter("height", "Int", False, "输入范围值", range_min=1344, range_max=4096),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL，最多支持10项，每张10MB", max_items=10, max_size="10MB"),
                Parameter("sequentialImageGeneration", "String", False, "顺序图生成", default="disabled", enum_values=["disabled", "auto"]),
                Parameter("maxImages", "Int", False, "最大生成数量", default=1, range_min=1, range_max=15),
                Parameter("resolution", "String", False, "输出分辨率，优先级高于width×height", enum_values=["2k", "3k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.15/次"
        ),

        # ==================== 全能图片 V1 系列 ====================
        "rhart-image-v1-t2i": ModelConfig(
            name="全能图片V1-文生图",
            endpoint="/rhart-image-v1/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1", enum_values=["1:1", "16:9", "9:16", "4:3", "3:4"]),
                Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.05/次"
        ),
        "rhart-image-v1-i2i": ModelConfig(
            name="全能图片V1-图生图",
            endpoint="/rhart-image-v1/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.05/次"
        ),
        "rhart-image-v1-stable-t2i": ModelConfig(
            name="全能图片V1-官方稳定版-文生图",
            endpoint="/rhart-image-v1-stable/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.2/次"
        ),
        "rhart-image-v1-stable-i2i": ModelConfig(
            name="全能图片V1-官方稳定版-图生图",
            endpoint="/rhart-image-v1-stable/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.2/次"
        ),

        # ==================== 全能图片 V2 系列 ====================
        "rhart-image-v2-t2i": ModelConfig(
            name="全能图片V2-文生图",
            endpoint="/rhart-image-v2/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.16/次"
        ),
        "rhart-image-v2-i2i": ModelConfig(
            name="全能图片V2-图生图",
            endpoint="/rhart-image-v2/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.16/次"
        ),
        "rhart-image-v2-stable-t2i": ModelConfig(
            name="全能图片V2-官方稳定版-文生图",
            endpoint="/rhart-image-v2-stable/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.49-0.99/次"
        ),
        "rhart-image-v2-stable-i2i": ModelConfig(
            name="全能图片V2-官方稳定版-图生图",
            endpoint="/rhart-image-v2-stable/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.49-0.99/次"
        ),

        # ==================== 全能图片 PRO 系列 ====================
        "rhart-image-pro-t2i": ModelConfig(
            name="全能图片PRO-文生图",
            endpoint="/rhart-image-pro/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.4-0.5/次"
        ),
        "rhart-image-pro-i2i": ModelConfig(
            name="全能图片PRO-图生图",
            endpoint="/rhart-image-pro/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.4-0.5/次"
        ),
        "rhart-image-pro-stable-t2i": ModelConfig(
            name="全能图片PRO-官方稳定版-文生图",
            endpoint="/rhart-image-pro-stable/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k", "8k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.8-1.5/次"
        ),
        "rhart-image-pro-stable-i2i": ModelConfig(
            name="全能图片PRO-官方稳定版-图生图",
            endpoint="/rhart-image-pro-stable/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k", enum_values=["1k", "2k", "4k", "8k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.8-1.5/次"
        ),
        "rhart-image-pro-ultra-t2i": ModelConfig(
            name="全能图片PRO Ultra-文生图",
            endpoint="/rhart-image-pro-ultra/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="4k", enum_values=["2k", "4k"]),
                WEBHOOK_PARAM,
            ],
            price="¥0.98-1.12/次"
        ),
        "rhart-image-pro-ultra-i2i": ModelConfig(
            name="全能图片PRO Ultra-图生图",
            endpoint="/rhart-image-pro-ultra/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="4k"),
                WEBHOOK_PARAM,
            ],
            price="¥0.98-1.12/次"
        ),

        # ==================== 全能图片 G 系列 ====================
        "rhart-image-g-t2i": ModelConfig(
            name="全能图片G-文生图",
            endpoint="/rhart-image-g/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
        "rhart-image-g-i2i": ModelConfig(
            name="全能图片G-图生图",
            endpoint="/rhart-image-g/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== 全能图片 X 系列 ====================
        "rhart-image-x-t2i": ModelConfig(
            name="全能图片X-文生图",
            endpoint="/rhart-image-x/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
        "rhart-image-x-i2i": ModelConfig(
            name="全能图片X-图生图",
            endpoint="/rhart-image-x/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== Seedream ====================
        "seedream-t2i": ModelConfig(
            name="Seedream-文生图",
            endpoint="/seedream/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词", max_length=2000, min_length=5),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
        "seedream-i2i": ModelConfig(
            name="Seedream-图生图",
            endpoint="/seedream/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词", max_length=2000),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL", max_items=10),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== Qwen Image ====================
        "qwen-image-t2i": ModelConfig(
            name="Qwen Image-文生图",
            endpoint="/qwen-image/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
        "qwen-image-i2i": ModelConfig(
            name="Qwen Image-图生图",
            endpoint="/qwen-image/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== 悠船 AI 绘图 ====================
        "youchuan-t2i": ModelConfig(
            name="悠船 AI 绘图-文生图",
            endpoint="/youchuan-image/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
        "youchuan-i2i": ModelConfig(
            name="悠船 AI 绘图-图生图",
            endpoint="/youchuan-image/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== Z-Image ====================
        "z-image-t2i": ModelConfig(
            name="Z-Image-文生图",
            endpoint="/z-image/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== Wan Image ====================
        "wan-image-t2i": ModelConfig(
            name="Wan Image-文生图",
            endpoint="/wan-image/text-to-image",
            category="image",
            operation="text-to-image",
            parameters=[
                Parameter("prompt", "String", True, "文本提示词"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
        "wan-image-i2i": ModelConfig(
            name="Wan Image-图生图",
            endpoint="/wan-image/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                Parameter("aspectRatio", "String", False, "图片比例", default="1:1"),
                Parameter("resolution", "String", False, "输出分辨率", default="1k"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),

        # ==================== 基础算法 F ====================
        "basic-algo-f": ModelConfig(
            name="基础算法F-图像处理",
            endpoint="/basic-algo-f/image-to-image",
            category="image",
            operation="image-to-image",
            parameters=[
                Parameter("prompt", "String", False, "文本提示词"),
                Parameter("imageUrls", "List[String]", True, "输入图片 URL"),
                WEBHOOK_PARAM,
            ],
            price="[待确认]"
        ),
    }

    # ============================================================
    # 通用操作方法
    # ============================================================

    def _validate_params(self, model_key: str, params: dict[str, object]) -> None:
        """
        验证 API 参数

        Args:
            model_key: 模型标识
            params: 请求参数

        Raises:
            ValueError: 缺少必填参数或参数值无效
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            return  # 未知的模型，跳过验证

        # 检查必填参数
        for param in config.parameters:
            if param.required:
                param_name_lower = param.name.lower()
                # 检查各种可能的参数名格式
                if param.name not in params and param_name_lower not in params:
                    raise ValueError(
                        f"缺少必填参数: {param.name} ({param.description})\n"
                        f"模型: {model_key}\n"
                        f"端点: {config.endpoint}"
                    )

        # 验证参数类型和范围
        for param in config.parameters:
            value = params.get(param.name)
            if value is None:
                continue

            # 验证枚举值
            if param.enum_values and isinstance(value, str):
                if value not in param.enum_values:
                    raise ValueError(
                        f"参数 {param.name} 的值无效: {value}\n"
                        f"有效值: {', '.join(param.enum_values)}"
                    )

            # 验证数值范围
            if param.param_type in ["Int", "Float"] and isinstance(value, (int, float)):
                if param.range_min is not None and value < param.range_min:
                    raise ValueError(
                        f"参数 {param.name} 的值 {value} 小于最小值 {param.range_min}"
                    )
                if param.range_max is not None and value > param.range_max:
                    raise ValueError(
                        f"参数 {param.name} 的值 {value} 大于最大值 {param.range_max}"
                    )

            # 验证数组项数
            if param.param_type.startswith("List") and isinstance(value, list):
                if param.max_items is not None and len(value) > param.max_items:
                    raise ValueError(
                        f"参数 {param.name} 的项数 {len(value)} 超过最大限制 {param.max_items}"
                    )

            # 验证文本长度
            if param.param_type == "String" and isinstance(value, str):
                if param.min_length is not None and len(value) < param.min_length:
                    raise ValueError(
                        f"参数 {param.name} 的长度 {len(value)} 小于最小长度 {param.min_length}"
                    )
                if param.max_length is not None and len(value) > param.max_length:
                    raise ValueError(
                        f"参数 {param.name} 的长度 {len(value)} 大于最大长度 {param.max_length}"
                    )

    def _get_default_params(self, model_key: str) -> dict[str, object]:
        """
        获取模型的默认参数

        Args:
            model_key: 模型标识

        Returns:
            默认参数字典
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            return {}

        defaults = {}
        for param in config.parameters:
            if param.default is not None:
                defaults[param.name] = param.default
        return defaults

    def get_api_info(self, model_key: str) -> dict[str, Any]:
        """
        获取 API 详细信息

        Args:
            model_key: 模型标识

        Returns:
            包含 API 详细信息的字典
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            return {}

        return {
            "name": config.name,
            "endpoint": config.endpoint,
            "category": config.category,
            "operation": config.operation,
            "price": config.price,
            "parameters": [
                {
                    "name": p.name,
                    "type": p.param_type,
                    "required": p.required,
                    "description": p.description,
                    "default": p.default,
                    "enum_values": p.enum_values,
                    "range": (p.range_min, p.range_max) if p.range_min else None,
                    "max_items": p.max_items,
                    "max_length": p.max_length,
                    "min_length": p.min_length,
                }
                for p in config.parameters
            ]
        }

    def _submit_task(self, endpoint: str, params: dict[str, object],
                     webhook_url: str | None = None) -> str:
        """
        提交任务

        Args:
            endpoint: API 端点路径
            params: 请求参数
            webhook_url: 回调 URL（可选）

        Returns:
            task_id: 任务 ID
        """
        url = f"{self.BASE_URL}{endpoint}"
        data = {k: v for k, v in params.items() if v is not None and v != ""}

        if webhook_url:
            data["webhookUrl"] = webhook_url

        response = self.session.post(url, json=data)
        response.raise_for_status()

        result: ApiResponse = response.json()
        if result.get("errorCode") or result.get("errorMessage"):
            raise RuntimeError(f"API Error: {result.get('errorCode')} - {result.get('errorMessage')}")

        task_id = result["taskId"]
        return str(task_id)

    def query_task(self, task_id: str) -> TaskResult:
        """
        查询任务状态

        Args:
            task_id: 任务 ID

        Returns:
            TaskResult: 任务结果
        """
        url = f"{self.BASE_URL}/query"
        response = self.session.post(url, json={"taskId": task_id})
        response.raise_for_status()

        result: ApiResponse = response.json()
        results_val = result.get("results")
        usage_val = result.get("usage")
        return TaskResult(
            task_id=str(result.get("taskId", task_id)),
            status=TaskStatus(str(result.get("status", "UNKNOWN"))),
            results=results_val if isinstance(results_val, list) else None,  # type: ignore[arg-type]
            error_code=str(result.get("errorCode", "")),
            error_message=str(result.get("errorMessage", "")),
            usage=usage_val if isinstance(usage_val, dict) else None
        )

    def wait_for_completion(self, task_id: str, interval: float = 2.0,
                           timeout: float = 300.0) -> TaskResult:
        """
        等待任务完成

        Args:
            task_id: 任务 ID
            interval: 查询间隔（秒）
            timeout: 超时时间（秒）

        Returns:
            TaskResult: 最终任务结果

        Raises:
            TimeoutError: 任务超时
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            result = self.query_task(task_id)
            if result.status in [TaskStatus.SUCCESS, TaskStatus.FAILED]:
                return result
            time.sleep(interval)
        raise TimeoutError(f"任务 {task_id} 执行超时")

    def upload_file(self, file_path: str) -> str:
        """
        上传本地文件，获取 URL

        Args:
            file_path: 本地文件路径

        Returns:
            download_url: 文件下载 URL（有效期 24 小时）
        """
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                self.UPLOAD_URL,
                headers={"Authorization": f"Bearer {self.api_key}"},
                files=files
            )
        response.raise_for_status()

        result: ApiResponse = response.json()
        if result.get("code") != 0:
            raise RuntimeError(f"Upload Error: {result.get('message')}")

        data_val = result["data"]
        if isinstance(data_val, dict):
            return str(data_val.get("download_url", ""))
        raise RuntimeError("Upload Error: invalid response data")

    def image_to_base64(self, image_path: str) -> str:
        """将图片转换为 Base64 Data URI"""
        import base64
        with open(image_path, 'rb') as f:
            data = base64.b64encode(f.read()).decode()
        ext = image_path.split('.')[-1].lower()
        return f"data:image/{ext};base64,{data}"

    # ============================================================
    # 按操作类型封装的方法
    # ============================================================

    def text_to_image(self, model_key: str, prompt: str,
                     aspect_ratio: str | None = None, resolution: str | None = None,
                     webhook_url: str | None = None, **kwargs: object) -> str:
        """
        文生图

        Args:
            model_key: 模型标识（如 'seedream-v5-lite-t2i'）
            prompt: 文本提示词
            aspect_ratio: 图片比例（可选，默认使用模型配置）
            resolution: 分辨率（可选，默认使用模型配置）
            webhook_url: 回调 URL（可选）
            **kwargs: 其他参数，支持模型特定的额外参数

        Returns:
            task_id: 任务 ID

        Raises:
            ValueError: 缺少必填参数或参数值无效

        Example:
            >>> api = RunningHubAPI()
            >>> task_id = api.text_to_image(
            ...     model_key="seedream-v5-lite-t2i",
            ...     prompt="一只可爱的柯基犬在草地上奔跑",
            ...     aspect_ratio="16:9",
            ...     resolution="2k"
            ... )
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            raise ValueError(f"未知的模型: {model_key}")

        # 构建参数
        params: dict[str, object] = {"prompt": prompt}

        # 添加可选参数（使用默认值如果未指定）
        defaults = self._get_default_params(model_key)
        if aspect_ratio is not None:
            params["aspectRatio"] = aspect_ratio
        elif "aspectRatio" in defaults:
            params["aspectRatio"] = defaults["aspectRatio"]

        if resolution is not None:
            params["resolution"] = resolution
        elif "resolution" in defaults:
            params["resolution"] = defaults["resolution"]

        # 添加其他参数
        params.update(kwargs)

        # 验证参数
        self._validate_params(model_key, params)

        return self._submit_task(config.endpoint, params, webhook_url)

    def image_to_image(self, model_key: str, image_urls: list[str] | str,
                      prompt: str = "", aspect_ratio: str | None = None,
                      width: int | None = None, height: int | None = None,
                      sequential_image_generation: str = "disabled",
                      max_images: int = 1, resolution: str | None = None,
                      webhook_url: str | None = None, **kwargs: object) -> str:
        """
        图生图

        Args:
            model_key: 模型标识（如 'seedream-v5-lite-i2i'）
            image_urls: 输入图片 URL 或 URL 列表
            prompt: 文本提示词（可选，但某些模型必填）
            aspect_ratio: 输出图片比例（可选）
            width: 输出图片宽度（可选，特定模型支持）
            height: 输出图片高度（可选，特定模型支持）
            sequential_image_generation: 顺序图生成模式（可选，仅 seedream-v5-lite 支持）
            max_images: 最大生成数量（可选，默认 1，范围 1-15）
            resolution: 输出分辨率（可选，优先级高于 width x height）
            webhook_url: 回调 URL（可选）
            **kwargs: 其他参数，支持模型特定的额外参数

        Returns:
            task_id: 任务 ID

        Raises:
            ValueError: 缺少必填参数或参数值无效

        Example:
            >>> api = RunningHubAPI()
            >>> task_id = api.image_to_image(
            ...     model_key="seedream-v5-lite-i2i",
            ...     image_urls="https://example.com/input.jpg",
            ...     prompt="转换为水彩画风格",
            ...     max_images=3
            ... )
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            raise ValueError(f"未知的模型: {model_key}")

        # 处理图片 URL
        if isinstance(image_urls, str):
            image_urls = [image_urls]

        # 构建参数
        params: dict[str, object] = {
            "imageUrls": image_urls,
        }

        if prompt:
            params["prompt"] = prompt

        # 添加可选参数
        defaults = self._get_default_params(model_key)

        if aspect_ratio is not None:
            params["aspectRatio"] = aspect_ratio
        elif "aspectRatio" in defaults:
            params["aspectRatio"] = defaults["aspectRatio"]

        if width is not None:
            params["width"] = width

        if height is not None:
            params["height"] = height

        if resolution is not None:
            params["resolution"] = resolution
        elif "resolution" in defaults:
            params["resolution"] = defaults["resolution"]

        # 添加图生图特定参数
        if "sequentialImageGeneration" in defaults or "sequentialImageGeneration" in kwargs:
            params["sequentialImageGeneration"] = sequential_image_generation
            params["maxImages"] = max_images

        # 添加其他参数
        params.update(kwargs)

        # 验证参数
        self._validate_params(model_key, params)

        return self._submit_task(config.endpoint, params, webhook_url)

    def image_edit(self, model_key: str, image_urls: list[str] | str,
                   mask_url: str | None = None,
                   prompt: str = "", webhook_url: str | None = None, **kwargs: object) -> str:
        """
        图片编辑（局部重绘等）

        Args:
            model_key: 模型标识
            image_urls: 输入图片 URL
            mask_url: 蒙版图片 URL（可选）
            prompt: 编辑提示词
            webhook_url: 回调 URL
            **kwargs: 其他参数

        Returns:
            task_id: 任务 ID
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            raise ValueError(f"未知的模型: {model_key}")

        params: dict[str, object] = {
            "imageUrls": image_urls if isinstance(image_urls, list) else [image_urls],
            "maskUrl": mask_url,
            "prompt": prompt,
            **kwargs
        }
        return self._submit_task(config.endpoint, params, webhook_url)

    def text_to_video(self, model_key: str, prompt: str,
                     aspect_ratio: str = "16:9", duration: str = "5s",
                     webhook_url: str | None = None, **kwargs: object) -> str:
        """
        文生视频

        Args:
            model_key: 模型标识
            prompt: 文本提示词
            aspect_ratio: 视频比例
            duration: 视频时长
            webhook_url: 回调 URL
            **kwargs: 其他参数

        Returns:
            task_id: 任务 ID
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            raise ValueError(f"未知的模型: {model_key}")

        params: dict[str, object] = {
            "prompt": prompt,
            "aspectRatio": aspect_ratio,
            "duration": duration,
            **kwargs
        }
        return self._submit_task(config.endpoint, params, webhook_url)

    def image_to_video(self, model_key: str, image_urls: list[str] | str,
                      prompt: str = "", webhook_url: str | None = None, **kwargs: object) -> str:
        """
        图生视频

        Args:
            model_key: 模型标识
            image_urls: 输入图片 URL
            prompt: 提示词（可选）
            webhook_url: 回调 URL
            **kwargs: 其他参数

        Returns:
            task_id: 任务 ID
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            raise ValueError(f"未知的模型: {model_key}")

        params: dict[str, object] = {
            "imageUrls": image_urls if isinstance(image_urls, list) else [image_urls],
            "prompt": prompt,
            **kwargs
        }
        return self._submit_task(config.endpoint, params, webhook_url)

    # ============================================================
    # 便捷快捷方法（针对常用模型）
    # ============================================================

    def generate_image(self, prompt: str, cheap: bool = True,
                      aspect_ratio: str = "1:1", resolution: str = "1k",
                      webhook_url: str | None = None) -> str:
        """
        快捷文生图（自动选择低价或稳定版）

        Args:
            prompt: 提示词
            cheap: 是否使用低价版（默认 True）
            aspect_ratio: 图片比例
            resolution: 分辨率
            webhook_url: 回调 URL

        Returns:
            task_id: 任务 ID
        """
        model_key = "rhart-image-v1-t2i-cheap" if cheap else "rhart-image-v1-t2i-stable"
        return self.text_to_image(model_key, prompt, aspect_ratio, resolution, webhook_url)

    def edit_image(self, image_path_or_url: str, prompt: str = "",
                  cheap: bool = True, webhook_url: str | None = None) -> str:
        """
        快捷图生图

        Args:
            image_path_or_url: 图片路径或 URL
            prompt: 提示词
            cheap: 是否使用低价版
            webhook_url: 回调 URL

        Returns:
            task_id: 任务 ID
        """
        # 自动判断是本地路径还是 URL
        if image_path_or_url.startswith(('http://', 'https://')):
            image_url = image_path_or_url
        else:
            # 本地文件，需要先上传
            image_url = self.upload_file(image_path_or_url)

        model_key = "rhart-image-v1-i2i-cheap" if cheap else "rhart-image-v1-i2i-stable"
        return self.image_to_image(model_key, image_url, prompt, webhook_url=webhook_url)

    # ============================================================
    # 模型管理
    # ============================================================

    @classmethod
    def register_model(cls, model_key: str, config: ModelConfig) -> None:
        """注册新模型"""
        cls.MODEL_CONFIGS[model_key] = config

    @classmethod
    def list_models(cls, category: str | None = None,
                   show_params: bool = False) -> list[dict[str, Any]]:
        """
        列出所有可用模型

        Args:
            category: 筛选类别（image, video, audio, 3d）
            show_params: 是否显示参数详情

        Returns:
            模型列表
        """
        models: list[dict[str, Any]] = []
        for key, config in cls.MODEL_CONFIGS.items():
            if category and config.category != category:
                continue
            model_info: dict[str, Any] = {
                "key": key,
                "name": config.name,
                "endpoint": config.endpoint,
                "category": config.category,
                "operation": config.operation,
                "price": config.price,
            }
            if show_params:
                model_info["parameters"] = [
                    {
                        "name": p.name,
                        "type": p.param_type,
                        "required": p.required,
                        "description": p.description,
                        "default": p.default,
                        "enum_values": p.enum_values,
                    }
                    for p in config.parameters
                ]
            models.append(model_info)
        return models

    @classmethod
    def get_model_info(cls, model_key: str) -> dict[str, Any] | None:
        """
        获取模型详细信息

        Args:
            model_key: 模型标识

        Returns:
            模型详细信息字典，包含参数列表
        """
        config = cls.MODEL_CONFIGS.get(model_key)
        if not config:
            return None
        return {
            "key": model_key,
            "name": config.name,
            "endpoint": config.endpoint,
            "category": config.category,
            "operation": config.operation,
            "price": config.price,
            "parameters": [
                {
                    "name": p.name,
                    "type": p.param_type,
                    "required": p.required,
                    "description": p.description,
                    "default": p.default,
                    "enum_values": p.enum_values,
                    "range": f"{p.range_min}-{p.range_max}" if p.range_min else None,
                    "max_items": p.max_items,
                    "max_length": p.max_length,
                }
                for p in config.parameters
            ]
        }

    @classmethod
    def print_model_params(cls, model_key: str) -> None:
        """
        打印模型参数详情

        Args:
            model_key: 模型标识
        """
        config = cls.MODEL_CONFIGS.get(model_key)
        if not config:
            print(f"未找到模型: {model_key}")
            return

        print(f"\n{'='*70}")
        print(f"模型: {config.name}")
        print(f"端点: {config.endpoint}")
        print(f"价格: {config.price}")
        print(f"{'='*70}")

        print(f"\n{'参数名':<30} {'类型':<12} {'必填':<6} {'默认值':<12} {'说明'}")
        print("-" * 90)
        for p in config.parameters:
            required = "✅" if p.required else "❌"
            default = str(p.default) if p.default is not None else "-"
            enum_str = f"({', '.join(p.enum_values)})" if p.enum_values else ""
            range_str = f"[{p.range_min}-{p.range_max}]" if p.range_min else ""
            desc = f"{p.description} {enum_str} {range_str}".strip()
            print(f"{p.name:<30} {p.param_type:<12} {required:<6} {default:<12} {desc}")


# ============================================================
# 快捷函数（无需创建客户端实例）
# ============================================================

_default_client: RunningHubAPI | None = None


def get_client() -> RunningHubAPI:
    """获取默认客户端（单例）"""
    global _default_client
    if _default_client is None:
        _default_client = RunningHubAPI()
    return _default_client


def set_api_key(api_key: str) -> None:
    """设置默认 API Key"""
    global _default_client
    _default_client = RunningHubAPI(api_key)


def quick_generate(prompt: str, cheap: bool = True,
                   aspect_ratio: str = "1:1", resolution: str = "1k",
                   webhook_url: str | None = None) -> str:
    """快捷文生图"""
    return get_client().generate_image(prompt, cheap, aspect_ratio, resolution, webhook_url)


def quick_edit(image_path_or_url: str, prompt: str = "",
               cheap: bool = True, webhook_url: str | None = None) -> str:
    """快捷图生图"""
    return get_client().edit_image(image_path_or_url, prompt, cheap, webhook_url)


def query_result(task_id: str) -> TaskResult:
    """快捷查询任务"""
    return get_client().query_task(task_id)
