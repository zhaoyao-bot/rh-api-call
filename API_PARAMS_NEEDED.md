# RunningHub API 参数详情 - 待补充

## 说明

由于 RunningHub 网站需要登录才能访问完整的 API 参数详情，以下标注了 **[待确认]** 的模型需要您帮忙补充详细参数。

请按以下格式提供每个 API 的参数信息：

---

## 参数格式模板

```markdown
### 模型名称: [API名称]
- **端点**: `/模型系列/操作类型`
- **价格**: ¥X/次

#### 参数列表:

| 参数名 | 类型 | 必填 | 取值范围/说明 | 默认值 |
|--------|------|------|---------------|--------|
| prompt | String | ✅/❌ | 说明 | - |
```

---

## 需要补充的 API 列表

### 图像生成与处理

#### 全能图片G 系列
1. **全能图片G-文生图** (`/rhart-image-g/text-to-image`)
2. **全能图片G-图生图** (`/rhart-image-g/image-to-image`)

#### 全能图片X 系列
3. **全能图片X-文生图** (`/rhart-image-x/text-to-image`)
4. **全能图片X-图生图** (`/rhart-image-x/image-to-image`)

#### Seedream 系列
5. **Seedream-文生图** (`/seedream/text-to-image`)
6. **Seedream-图生图** (`/seedream/image-to-image`)

#### Qwen Image 系列
7. **Qwen Image-文生图** (`/qwen-image/text-to-image`)
8. **Qwen Image-图生图** (`/qwen-image/image-to-image`)

#### 悠船 AI 绘图 系列
9. **悠船 AI 绘图-文生图** (`/youchuan-image/text-to-image`)
10. **悠船 AI 绘图-图生图** (`/youchuan-image/image-to-image`)

#### Z-Image 系列
11. **Z-Image-文生图** (`/z-image/text-to-image`)

#### Wan Image 系列
12. **Wan Image-文生图** (`/wan-image/text-to-image`)
13. **Wan Image-图生图** (`/wan-image/image-to-image`)

#### 基础算法F 系列
14. **基础算法F-图像处理** (`/basic-algo-f/image-to-image`)

---

## 填写说明

请访问 RunningHub 控制台 → 模型 API → 找到对应的模型 → 点击查看详情

您需要提供：
1. 每个参数的**参数名**
2. **参数类型**（String, Int, List[String], Boolean 等）
3. **是否必填**（✅ 必填 / ❌ 选填）
4. **取值范围或枚举值**
5. **默认值**（如果有）
6. **参数说明**

---

## 参考示例（已确认的参数）

### seedream-v5-lite-图生图

**端点**: `/seedream-v5-lite/image-to-image`

| 参数名 | 类型 | 必填 | 取值范围/说明 | 默认值 |
|--------|------|------|---------------|--------|
| prompt | String | ✅ | 文本长度限制: 5-2000 | - |
| width | Int | ❌ | 输入范围值: 1600-4704 | - |
| height | Int | ❌ | 输入范围值: 1344-4096 | - |
| imageUrls | List[String] | ✅ | 最多支持10项图片，每张10MB | - |
| sequentialImageGeneration | String | ❌ | 枚举值: disabled, auto | disabled |
| maxImages | Int | ❌ | 输入范围值: 1-15 | 1 |
| resolution | String | ❌ | 枚举值: 2k, 3k | - |
| webhookUrl | String | ❌ | Webhook 回调地址 | - |

### 全能图片V1-文生图

**端点**: `/rhart-image-v1/text-to-image`

| 参数名 | 类型 | 必填 | 取值范围/说明 | 默认值 |
|--------|------|------|---------------|--------|
| prompt | String | ✅ | 文本提示词 | - |
| aspectRatio | String | ❌ | 图片比例: 1:1, 16:9, 9:16, 4:3, 3:4 | 1:1 |
| resolution | String | ❌ | 输出分辨率: 1k, 2k, 4k | 1k |
| webhookUrl | String | ❌ | Webhook 回调地址 | - |
