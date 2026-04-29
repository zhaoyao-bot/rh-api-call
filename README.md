# RunningHub API SDK

Python SDK for RunningHub Model API

## 安装

```bash
pip install python-dotenv requests
```

## 配置

1. 复制 `.env.example` 为 `.env`
2. 在 [RunningHub](https://www.runninghub.ai) 获取 API Key 并填入

```bash
cp .env.example .env
```

编辑 `.env`:
```
RUNNINGHUB_API_KEY=your_api_key_here
```

## 快速开始

```python
from rh_api import RunningHubAPI, quick_generate, query_result

# 初始化（自动从环境变量读取）
api = RunningHubAPI()

# 文生图
task_id = api.text_to_image(
    model_key="rhart-image-v1-t2i-cheap",
    prompt="一只可爱的柯基犬在草地上奔跑",
    aspect_ratio="1:1",
    resolution="1k"
)

# 等待完成
result = api.wait_for_completion(task_id)

# 获取结果
if result.is_success:
    for url in result.output_urls:
        print(url)
```

## API 文档

### 支持的模型

| 模型 Key | 名称 | 类型 | 价格 |
|----------|------|------|------|
| rhart-image-v1-t2i-cheap | 全能图片V1-文生图-低价版 | text-to-image | ¥0.05/次 |
| rhart-image-v1-i2i-cheap | 全能图片V1-图生图-低价版 | image-to-image | ¥0.05/次 |
| rhart-image-v2-t2i-cheap | 全能图片V2-文生图-低价版 | text-to-image | ¥0.16/次 |
| rhart-image-pro-t2i-stable | 全能图片PRO-文生图-稳定版 | text-to-image | ¥0.8-1.5/次 |
| ... | ... | ... | ... |

完整列表请运行 `api.list_models()`

### 主要方法

#### 文生图
```python
task_id = api.text_to_image(
    model_key="rhart-image-v1-t2i-cheap",
    prompt="一只可爱的柯基犬",
    aspect_ratio="1:1",  # 可选: 1:1, 16:9, 9:16, 4:3, 3:4 等
    resolution="1k"      # 可选: 1k, 2k, 4k
)
```

#### 图生图
```python
task_id = api.image_to_image(
    model_key="rhart-image-v1-i2i-cheap",
    image_urls="https://example.com/input.jpg",  # 或本地文件路径
    prompt="转换为油画风格",
    aspect_ratio="1:1"
)
```

#### 图片编辑
```python
task_id = api.image_edit(
    model_key="rhart-image-v1-edit",
    image_urls="https://example.com/input.jpg",
    mask_url="https://example.com/mask.png",  # 可选蒙版
    prompt="只重绘蒙版区域"
)
```

#### 查询任务
```python
# 单次查询
result = api.query_task(task_id)
print(result.status.value)

# 等待完成
result = api.wait_for_completion(task_id, interval=2.0, timeout=300)
```

### 快捷函数

```python
from rh_api import quick_generate, quick_edit, query_result

# 快捷文生图
task_id = quick_generate("一只柯基犬", cheap=True)

# 快捷图生图
task_id = quick_edit("input.jpg", "油画风格")

# 查询结果
result = query_result(task_id)
```

### 文件上传

```python
# 上传本地文件获取 URL
url = api.upload_file("/path/to/image.jpg")

# 或使用 Base64
base64_uri = api.image_to_base64("/path/to/image.jpg")
```

### Webhook 回调

```python
task_id = api.text_to_image(
    model_key="rhart-image-v1-t2i-cheap",
    prompt="测试",
    webhook_url="https://your-server.com/webhook"
)
```

### 自定义模型

```python
from rh_api import ModelConfig

api.register_model(
    "my-model",
    ModelConfig(
        name="我的自定义模型",
        endpoint="/my-model/text-to-image",
        category="image",
        operation="text-to-image",
        required_params=["prompt"],
        optional_params={"aspectRatio": "1:1"}
    )
)

task_id = api.text_to_image(model_key="my-model", prompt="测试")
```

## License

MIT
