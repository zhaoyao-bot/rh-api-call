"""
RunningHub API SDK - 使用示例
无需 API Key 即可查看模型参数信息
"""

from rh_api import RunningHubAPI


def main():
    # ============================================================
    # 1. 列出所有图像模型（带参数详情）
    # ============================================================
    print("\n" + "="*70)
    print("1. 列出所有图像模型")
    print("="*70)

    # 只需要 API 类即可查看模型列表，不需要实例化
    models = RunningHubAPI.list_models(category="image", show_params=True)
    print(f"\n共有 {len(models)} 个图像模型：")
    for model in models[:5]:  # 只显示前5个
        print(f"  - {model['key']}: {model['name']}")
        print(f"    端点: {model['endpoint']}")
        print(f"    价格: {model['price']}")
        print(f"    参数: {len(model.get('parameters', []))} 个")

    # ============================================================
    # 2. 查看特定模型的详细参数
    # ============================================================
    print("\n" + "="*70)
    print("2. 查看 seedream-v5-lite-i2i 的详细参数")
    print("="*70)

    RunningHubAPI.print_model_params("seedream-v5-lite-i2i")

    # ============================================================
    # 3. 获取模型信息
    # ============================================================
    print("\n" + "="*70)
    print("3. 获取模型信息")
    print("="*70)

    info = RunningHubAPI.get_model_info("seedream-v5-lite-i2i")
    if info:
        print(f"\n模型名称: {info['name']}")
        print(f"API 端点: {info['endpoint']}")
        print(f"价格: {info['price']}")
        print(f"\n参数列表:")
        for p in info['parameters']:
            required = "必填" if p['required'] else "选填"
            default = f"，默认值: {p['default']}" if p['default'] else ""
            enum = f"，枚举值: {p['enum_values']}" if p['enum_values'] else ""
            print(f"  - {p['name']} ({p['type']}) [{required}]{default}{enum}")
            print(f"    说明: {p['description']}")

    # ============================================================
    # 4. 查看全能图片 V2 官方稳定版的参数
    # ============================================================
    print("\n" + "="*70)
    print("4. 查看全能图片V2-官方稳定版-文生图 的详细参数")
    print("="*70)

    RunningHubAPI.print_model_params("rhart-image-v2-stable-t2i")

    # ============================================================
    # 5. 查看所有可用模型的价格
    # ============================================================
    print("\n" + "="*70)
    print("5. 所有模型价格汇总")
    print("="*70)

    models = RunningHubAPI.list_models(category="image")
    print(f"\n{'模型名称':<45} {'价格':<15}")
    print("-" * 60)
    for model in models:
        price = model['price'] if model['price'] else "待确认"
        print(f"{model['name']:<45} {price:<15}")

    # ============================================================
    # 6. 调用示例（需要 API Key）
    # ============================================================
    print("\n" + "="*70)
    print("6. API 调用示例（需要设置 API Key）")
    print("="*70)

    print("""
    # 初始化 API 客户端
    api = RunningHubAPI()  # 或传入 API Key: RunningHubAPI("your-api-key")

    # 文生图示例
    task_id = api.text_to_image(
        model_key="seedream-v5-lite-t2i",
        prompt="一只可爱的柯基犬在草地上奔跑",
        aspect_ratio="16:9",
        resolution="2k"
    )

    # 图生图示例（seedream-v5-lite）
    task_id = api.image_to_image(
        model_key="seedream-v5-lite-i2i",
        image_urls="https://example.com/image.jpg",
        prompt="转换为水彩画风格",
        max_images=3
    )

    # 快捷生成
    task_id = api.generate_image(
        prompt="一只可爱的柯基犬",
        cheap=True
    )

    # 查询任务结果
    result = api.query_task(task_id)
    if result.is_success:
        print(result.output_urls)

    # 等待任务完成
    result = api.wait_for_completion(task_id)
    """)


if __name__ == "__main__":
    main()
