# RunningHub API 参数详情模板

## 说明
以下是需要整理的 API 参数信息格式。请按此格式提供每个 API 的详细信息。

---

## 格式示例

### 模型名称: [API名称]
- **端点**: `/seedream-v5-lite/image-to-image`
- **描述**: [简短描述]

#### 参数列表:

| 参数名 | 类型 | 必填 | 取值范围/说明 | 默认值 |
|--------|------|------|---------------|--------|
| prompt | String | ✅ | 文本长度限制: 5-2000 | - |
| width | Int | ❌ | 输入范围值: 1600-4704 | 2048 |
| height | Int | ❌ | 输入范围值: 1344-4096 | 2048 |
| imageUrls | List[String] | ✅ | 最多支持10项图片，每张10MB | - |
| sequentialImageGeneration | String | ❌ | 枚举值: disabled, auto | disabled |
| maxImages | Int | ❌ | 输入范围值: 1-15 | 1 |
| resolution | String | ❌ | 枚举值: 2k, 3k | - |
| webhookUrl | String | ❌ | Webhook回调地址 | - |

---

## 待整理的 API 列表

### 图像生成与处理

#### 全能图片系列
1. **全能图片V1-文生图** (`/rhart-image-v1/text-to-image`)
2. **全能图片V1-图生图** (`/rhart-image-v1/image-to-image`)
3. **全能图片V2-文生图** (`/rhart-image-v2/text-to-image`)
4. **全能图片V2-图生图** (`/rhart-image-v2/image-to-image`)
5. **全能图片V2-官方稳定版-文生图** (`/rhart-image-v2-stable/text-to-image`)
6. **全能图片V2-官方稳定版-图生图** (`/rhart-image-v2-stable/image-to-image`)
7. **全能图片PRO-文生图** (`/rhart-image-pro/text-to-image`)
8. **全能图片PRO-图生图** (`/rhart-image-pro/image-to-image`)
9. **全能图片PRO-官方稳定版-文生图** (`/rhart-image-pro-stable/text-to-image`)
10. **全能图片PRO-官方稳定版-图生图** (`/rhart-image-pro-stable/image-to-image`)
11. **全能图片PRO-Ultra-文生图** (`/rhart-image-pro-ultra/text-to-image`)
12. **全能图片PRO-Ultra-图生图** (`/rhart-image-pro-ultra/image-to-image`)
13. **全能图片G-文生图** (`/rhart-image-g/text-to-image`)
14. **全能图片G-图生图** (`/rhart-image-g/image-to-image`)
15. **全能图片X-文生图** (`/rhart-image-x/text-to-image`)
16. **全能图片X-图生图** (`/rhart-image-x/image-to-image`)

#### Seedream 系列
17. **Seedream-文生图** (`/seedream/text-to-image`)
18. **Seedream-图生图** (`/seedream/image-to-image`)
19. **Seedream-v5-lite-文生图** (`/seedream-v5-lite/text-to-image`)
20. **Seedream-v5-lite-图生图** (`/seedream-v5-lite/image-to-image`)

#### 其他图像模型
21. **Qwen Image-文生图** (`/qwen-image/text-to-image`)
22. **Qwen Image-图生图** (`/qwen-image/image-to-image`)
23. **悠船 AI 绘图-文生图** (`/youchuan-image/text-to-image`)
24. **悠船 AI 绘图-图生图** (`/youchuan-image/image-to-image`)
25. **Z-Image-文生图** (`/z-image/text-to-image`)
26. **Wan Image-文生图** (`/wan-image/text-to-image`)
27. **Wan Image-图生图** (`/wan-image/image-to-image`)
28. **基础算法F-图像处理** (`/basic-algo-f/image-to-image`)

### 视频生成与处理
(待补充...)

### 音频生成与处理
(待补充...)

### 3D 生成与处理
(待补充...)

---

## cURL 请求示例

```
curl --location --request POST 'https://www.runninghub.ai/openapi/v2/{endpoint}' \
--header "Content-Type: application/json" \
--header "Authorization: Bearer ${RUNNINGHUB_API_KEY}" \
--data-raw '{
  "prompt": "...",
  ...
}'
```
