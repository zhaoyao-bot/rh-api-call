"""RunningHub API 使用示例"""

from rh_api import RunningHubAPI, get_client, set_api_key, quick_generate, query_result

# ============================================================
# 方式一：直接初始化（推荐从环境变量读取）
# ============================================================

# 方式 1a: 自动从环境变量读取
api = RunningHubAPI()

# 方式 1b: 手动传入 API Key
# api = RunningHubAPI(api_key="your_api_key_here")

# ============================================================
# 方式二：使用全局客户端
# ============================================================

# 设置 API Key
set_api_key("your_api_key_here")

# 使用全局客户端
client = get_client()

# ============================================================
# 示例 1: 文生图
# ============================================================

# 使用低价版（¥0.05/次）
task_id = api.text_to_image(
    model_key="rhart-image-v1-t2i-cheap",
    prompt="一只可爱的柯基犬在草地上奔跑，阳光明媚，超写实风格",
    aspect_ratio="1:1",
    resolution="1k"
)
print(f"文生图任务已提交，任务ID: {task_id}")

# 使用稳定版（¥0.2/次）
task_id = api.text_to_image(
    model_key="rhart-image-v1-t2i-stable",
    prompt="一只可爱的柯基犬在草地上奔跑，阳光明媚，超写实风格",
    aspect_ratio="16:9",
    resolution="2k"
)
print(f"文生图任务已提交，任务ID: {task_id}")

# 使用 PRO 版本（¥0.8-1.5/次）
task_id = api.text_to_image(
    model_key="rhart-image-pro-t2i-stable",
    prompt="一只可爱的柯基犬在草地上奔跑，阳光明媚，超写实风格",
    aspect_ratio="3:4",
    resolution="4k"
)
print(f"PRO 文生图任务已提交，任务ID: {task_id}")

# ============================================================
# 示例 2: 图生图
# ============================================================

# 方式 2a: 使用 URL
task_id = api.image_to_image(
    model_key="rhart-image-v1-i2i-cheap",
    image_urls="https://example.com/input.jpg",
    prompt="将图片风格转换为油画风格",
    aspect_ratio="1:1"
)
print(f"图生图任务已提交，任务ID: {task_id}")

# 方式 2b: 使用本地文件（自动上传）
task_id = api.edit_image(
    image_path_or_url="/path/to/local/image.jpg",
    prompt="将图片风格转换为水彩画风格"
)
print(f"本地图片编辑任务已提交，任务ID: {task_id}")

# ============================================================
# 示例 3: 查询任务状态
# ============================================================

# 查询单个任务
result = api.query_task("2013508786110730241")
print(f"任务状态: {result.status.value}")
if result.is_success:
    print(f"生成结果: {result.output_urls}")
else:
    print(f"错误信息: {result.error_message}")

# ============================================================
# 示例 4: 等待任务完成
# ============================================================

result = api.wait_for_completion(
    task_id="2013508786110730241",
    interval=2.0,  # 每 2 秒查询一次
    timeout=300    # 超时 5 分钟
)
print(f"任务完成！状态: {result.status.value}")
if result.results:
    for r in result.results:
        print(f"  - {r.get('url')}")

# ============================================================
# 示例 5: 使用 Webhook 回调
# ============================================================

task_id = api.text_to_image(
    model_key="rhart-image-v1-t2i-cheap",
    prompt="一只在森林里的小狐狸",
    webhook_url="https://your-server.com/webhook/runninghub"
)
print(f"已提交带回调的任务，任务ID: {task_id}")

# ============================================================
# 示例 6: 使用快捷函数
# ============================================================

# 设置 API Key
set_api_key("your_api_key_here")

# 快捷文生图
task_id = quick_generate(
    prompt="一个未来城市的夜景，赛博朋克风格",
    cheap=True,
    aspect_ratio="16:9"
)
print(f"快捷生成任务: {task_id}")

# 快捷图生图
task_id = quick_edit(
    image_path_or_url="https://example.com/photo.jpg",
    prompt="转换成黑白照片"
)
print(f"快捷编辑任务: {task_id}")

# 查询结果
result = query_result(task_id)
print(f"状态: {result.status.value}")

# ============================================================
# 示例 7: 查看所有可用模型
# ============================================================

models = api.list_models()
print(f"\n共有 {len(models)} 个可用模型:")
for m in models:
    print(f"  [{m['category']}] {m['name']} ({m['key']})")

# 只看图像模型
image_models = api.list_models(category="image")
print(f"\n图像模型 ({len(image_models)} 个):")
for m in image_models:
    print(f"  - {m['name']}")

# ============================================================
# 示例 8: 自定义新模型
# ============================================================

from rh_api import ModelConfig

# 注册新的自定义模型
api.register_model(
    "my-custom-model",
    ModelConfig(
        name="我的自定义模型",
        endpoint="/my-model/text-to-image",
        category="image",
        operation="text-to-image",
        required_params=["prompt"],
        optional_params={"aspectRatio": "1:1"}
    )
)

# 使用自定义模型
task_id = api.text_to_image(
    model_key="my-custom-model",
    prompt="测试自定义模型"
)
print(f"自定义模型任务: {task_id}")

# ============================================================
# 示例 9: 获取模型信息
# ============================================================

config = api.get_model_info("rhart-image-v1-t2i-cheap")
if config:
    print(f"模型名称: {config.name}")
    print(f"端点: {config.endpoint}")
    print(f"必填参数: {config.required_params}")
    print(f"可选参数: {config.optional_params}")
