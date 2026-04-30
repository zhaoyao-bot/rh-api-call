"""RunningHub API SDK - 模型 API 调用封装"""

import os
import time

import requests
from dataclasses import dataclass, field
from enum import Enum
from dotenv import load_dotenv

# 加载 .env 文件
_ = load_dotenv()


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
    required_params: list[str] = field(default_factory=list)  # 必填参数
    optional_params: dict[str, str | list[str]] = field(default_factory=dict)  # 可选参数及默认值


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
    # 预定义模型配置 - 图像生成与处理
    # ============================================================

    # 支持的图片比例
    ASPECT_RATIOS: list[str] = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9"]

    # 支持的分辨率
    RESOLUTIONS: list[str] = ["1k", "2k", "4k", "8k"]

    MODEL_CONFIGS: dict[str, ModelConfig] = {

        # ==================== 全能图片 V1 系列 ====================
        "rhart-image-v1-t2i-cheap": ModelConfig(
            name="全能图片V1-文生图-低价渠道版",
            endpoint="/rhart-image-v1/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "rhart-image-v1-i2i-cheap": ModelConfig(
            name="全能图片V1-图生图-低价渠道版",
            endpoint="/rhart-image-v1/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),
        "rhart-image-v1-t2i-stable": ModelConfig(
            name="全能图片V1-文生图-官方稳定版",
            endpoint="/rhart-image-v1-stable/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "rhart-image-v1-i2i-stable": ModelConfig(
            name="全能图片V1-图生图-官方稳定版",
            endpoint="/rhart-image-v1-stable/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== 全能图片 V2 系列 ====================
        "rhart-image-v2-t2i-cheap": ModelConfig(
            name="全能图片V2-文生图-低价渠道版",
            endpoint="/rhart-image-v2/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1", "resolution": "1k"}
        ),
        "rhart-image-v2-i2i-cheap": ModelConfig(
            name="全能图片V2-图生图-低价渠道版",
            endpoint="/rhart-image-v2/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),
        "rhart-image-v2-t2i-stable": ModelConfig(
            name="全能图片V2-文生图-官方稳定版",
            endpoint="/rhart-image-v2-stable/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1", "resolution": "1k"}
        ),
        "rhart-image-v2-i2i-stable": ModelConfig(
            name="全能图片V2-图生图-官方稳定版",
            endpoint="/rhart-image-v2-stable/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== 全能图片 PRO 系列 ====================
        "rhart-image-pro-t2i-cheap": ModelConfig(
            name="全能图片PRO-文生图-低价渠道版",
            endpoint="/rhart-image-pro/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1", "resolution": "1k"}
        ),
        "rhart-image-pro-i2i-cheap": ModelConfig(
            name="全能图片PRO-图生图-低价渠道版",
            endpoint="/rhart-image-pro/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),
        "rhart-image-pro-t2i-stable": ModelConfig(
            name="全能图片PRO-文生图-官方稳定版",
            endpoint="/rhart-image-pro-stable/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1", "resolution": "1k"}
        ),
        "rhart-image-pro-i2i-stable": ModelConfig(
            name="全能图片PRO-图生图-官方稳定版",
            endpoint="/rhart-image-pro-stable/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),
        "rhart-image-pro-t2i-ultra": ModelConfig(
            name="全能图片PRO-文生图Ultra-官方稳定版",
            endpoint="/rhart-image-pro-ultra/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1", "resolution": "4k"}
        ),
        "rhart-image-pro-i2i-ultra": ModelConfig(
            name="全能图片PRO-图生图Ultra-官方稳定版",
            endpoint="/rhart-image-pro-ultra/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== 全能图片 G 系列 ====================
        "rhart-image-g-t2i": ModelConfig(
            name="全能图片G-文生图",
            endpoint="/rhart-image-g/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "rhart-image-g-i2i": ModelConfig(
            name="全能图片G-图生图",
            endpoint="/rhart-image-g/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== 全能图片 X 系列 ====================
        "rhart-image-x-t2i": ModelConfig(
            name="全能图片X-文生图",
            endpoint="/rhart-image-x/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "rhart-image-x-i2i": ModelConfig(
            name="全能图片X-图生图",
            endpoint="/rhart-image-x/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== Seedream ====================
        "seedream-t2i": ModelConfig(
            name="Seedream-文生图",
            endpoint="/seedream/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),

        # ==================== Qwen Image ====================
        "qwen-image-t2i": ModelConfig(
            name="Qwen Image-文生图",
            endpoint="/qwen-image/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "qwen-image-i2i": ModelConfig(
            name="Qwen Image-图生图",
            endpoint="/qwen-image/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== 悠船 AI 绘图 ====================
        "youchuan-t2i": ModelConfig(
            name="悠船 AI 绘图-文生图",
            endpoint="/youchuan-image/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "youchuan-i2i": ModelConfig(
            name="悠船 AI 绘图-图生图",
            endpoint="/youchuan-image/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== Z-Image ====================
        "z-image-t2i": ModelConfig(
            name="Z-Image-文生图",
            endpoint="/z-image/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),

        # ==================== Wan Image ====================
        "wan-image-t2i": ModelConfig(
            name="Wan Image-文生图",
            endpoint="/wan-image/text-to-image",
            category="image",
            operation="text-to-image",
            required_params=["prompt"],
            optional_params={"aspectRatio": "1:1"}
        ),
        "wan-image-i2i": ModelConfig(
            name="Wan Image-图生图",
            endpoint="/wan-image/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": "", "aspectRatio": "1:1"}
        ),

        # ==================== 基础算法 F ====================
        "basic-algo-f": ModelConfig(
            name="基础算法F-图像处理",
            endpoint="/basic-algo-f/image-to-image",
            category="image",
            operation="image-to-image",
            required_params=["imageUrls"],
            optional_params={"prompt": ""}
        ),
    }

    # ============================================================
    # 价格表（供查询参考）
    # ============================================================
    MODEL_PRICES: dict[str, str] = {
        "rhart-image-v1-t2i-cheap": "¥0.05/次",
        "rhart-image-v1-i2i-cheap": "¥0.05/次",
        "rhart-image-v1-t2i-stable": "¥0.2/次",
        "rhart-image-v1-i2i-stable": "¥0.2/次",
        "rhart-image-v2-t2i-cheap": "¥0.16/次",
        "rhart-image-v2-i2i-cheap": "¥0.16/次",
        "rhart-image-v2-t2i-stable": "¥0.49-0.99/次",
        "rhart-image-v2-i2i-stable": "¥0.49-0.99/次",
        "rhart-image-pro-t2i-cheap": "¥0.4-0.5/次",
        "rhart-image-pro-i2i-cheap": "¥0.4-0.5/次",
        "rhart-image-pro-t2i-stable": "¥0.8-1.5/次",
        "rhart-image-pro-i2i-stable": "¥0.8-1.5/次",
        "rhart-image-pro-t2i-ultra": "¥0.98-1.12/次",
        "rhart-image-pro-i2i-ultra": "¥0.98-1.12/次",
        # 其他模型价格待确认
    }

    # ============================================================
    # 通用操作方法
    # ============================================================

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
                     aspect_ratio: str = "1:1", resolution: str = "1k",
                     webhook_url: str | None = None, **kwargs: object) -> str:
        """
        文生图

        Args:
            model_key: 模型标识（如 'rhart-image-v1-t2i-cheap'）
            prompt: 文本提示词
            aspect_ratio: 图片比例（默认 1:1）
            resolution: 分辨率（默认 1k）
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
            "resolution": resolution,
            **kwargs
        }
        return self._submit_task(config.endpoint, params, webhook_url)

    def image_to_image(self, model_key: str, image_urls: list[str] | str,
                      prompt: str = "", aspect_ratio: str = "1:1",
                      webhook_url: str | None = None, **kwargs: object) -> str:
        """
        图生图

        Args:
            model_key: 模型标识
            image_urls: 输入图片 URL 或 URL 列表
            prompt: 文本提示词（可选）
            aspect_ratio: 输出图片比例
            webhook_url: 回调 URL
            **kwargs: 其他参数

        Returns:
            task_id: 任务 ID
        """
        config = self.MODEL_CONFIGS.get(model_key)
        if not config:
            raise ValueError(f"未知的模型: {model_key}")

        if isinstance(image_urls, str):
            image_urls = [image_urls]

        params: dict[str, object] = {
            "imageUrls": image_urls,
            "prompt": prompt,
            "aspectRatio": aspect_ratio,
            **kwargs
        }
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
    def list_models(cls, category: str | None = None) -> list[dict[str, str]]:
        """列出所有可用模型"""
        models: list[dict[str, str]] = []
        for key, config in cls.MODEL_CONFIGS.items():
            if category and config.category != category:
                continue
            models.append({
                "key": key,
                "name": config.name,
                "endpoint": config.endpoint,
                "category": config.category,
                "operation": config.operation
            })
        return models

    @classmethod
    def get_model_info(cls, model_key: str) -> ModelConfig | None:
        """获取模型信息"""
        return cls.MODEL_CONFIGS.get(model_key)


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
