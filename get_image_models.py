"""获取所有图像模型的 API 详情"""

# 基于页面分析和已知信息整理的图像生成与处理模型

IMAGE_MODELS = {
    # ===== 全能图片系列 =====
    "全能图片V1": {
        "t2i_cheap": {
            "name": "全能图片V1-文生图-低价渠道版",
            "endpoint": "/rhart-image-v1/text-to-image",
            "operation": "text-to-image",
            "price": "¥0.05/次",
            "params": {
                "prompt": {"type": "string", "required": True, "desc": "文本提示词 1-20000字符"},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1", "options": ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "5:4", "4:5", "21:9"]},
            }
        },
        "i2i_cheap": {
            "name": "全能图片V1-图生图-低价渠道版",
            "endpoint": "/rhart-image-v1/image-to-image",
            "operation": "image-to-image",
            "price": "¥0.05/次",
            "params": {
                "imageUrls": {"type": "array", "required": True, "desc": "输入图片URL列表"},
                "prompt": {"type": "string", "required": False, "desc": "文本提示词"},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
    },

    # ===== 全能图片G =====
    "全能图片G": {
        "t2i": {
            "name": "全能图片G-文生图",
            "endpoint": "/rhart-image-g/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
        "i2i": {
            "name": "全能图片G-图生图",
            "endpoint": "/rhart-image-g/image-to-image",
            "operation": "image-to-image",
            "params": {
                "imageUrls": {"type": "array", "required": True},
                "prompt": {"type": "string", "required": False},
            }
        },
    },

    # ===== Seedream =====
    "Seedream": {
        "t2i": {
            "name": "Seedream-文生图",
            "endpoint": "/seedream/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
    },

    # ===== Qwen Image =====
    "Qwen Image": {
        "t2i": {
            "name": "Qwen Image-文生图",
            "endpoint": "/qwen-image/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
        "i2i": {
            "name": "Qwen Image-图生图",
            "endpoint": "/qwen-image/image-to-image",
            "operation": "image-to-image",
            "params": {
                "imageUrls": {"type": "array", "required": True},
                "prompt": {"type": "string", "required": False},
            }
        },
    },

    # ===== 悠船 AI 绘图 =====
    "悠船 AI 绘图": {
        "t2i": {
            "name": "悠船 AI 绘图-文生图",
            "endpoint": "/youchuan-image/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
        "i2i": {
            "name": "悠船 AI 绘图-图生图",
            "endpoint": "/youchuan-image/image-to-image",
            "operation": "image-to-image",
            "params": {
                "imageUrls": {"type": "array", "required": True},
                "prompt": {"type": "string", "required": False},
            }
        },
    },

    # ===== Z-Image =====
    "Z-Image": {
        "t2i": {
            "name": "Z-Image-文生图",
            "endpoint": "/z-image/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
    },

    # ===== 全能图片X =====
    "全能图片X": {
        "t2i": {
            "name": "全能图片X-文生图",
            "endpoint": "/rhart-image-x/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
        "i2i": {
            "name": "全能图片X-图生图",
            "endpoint": "/rhart-image-x/image-to-image",
            "operation": "image-to-image",
            "params": {
                "imageUrls": {"type": "array", "required": True},
                "prompt": {"type": "string", "required": False},
            }
        },
    },

    # ===== Wan Image Models =====
    "Wan Image Models": {
        "t2i": {
            "name": "Wan Image-文生图",
            "endpoint": "/wan-image/text-to-image",
            "operation": "text-to-image",
            "params": {
                "prompt": {"type": "string", "required": True},
                "aspectRatio": {"type": "string", "required": False, "default": "1:1"},
            }
        },
        "i2i": {
            "name": "Wan Image-图生图",
            "endpoint": "/wan-image/image-to-image",
            "operation": "image-to-image",
            "params": {
                "imageUrls": {"type": "array", "required": True},
                "prompt": {"type": "string", "required": False},
            }
        },
    },

    # ===== 基础算法F =====
    "基础算法F": {
        "i2i": {
            "name": "基础算法F-图像处理",
            "endpoint": "/basic-algo-f/image-to-image",
            "operation": "image-to-image",
            "params": {
                "imageUrls": {"type": "array", "required": True},
                "prompt": {"type": "string", "required": False},
            }
        },
    },
}

# 打印所有模型
print("=" * 80)
print("图像生成与处理 - 完整模型列表")
print("=" * 80)

total = 0
for category, models in IMAGE_MODELS.items():
    print(f"\n📁 {category}")
    for op_key, model_info in models.items():
        total += 1
        print(f"   [{op_key}] {model_info['name']}")
        print(f"       端点: {model_info['endpoint']}")
        if 'price' in model_info:
            print(f"       价格: {model_info['price']}")
        print(f"       操作: {model_info['operation']}")

print(f"\n{'=' * 80}")
print(f"总计: {total} 个 API")
