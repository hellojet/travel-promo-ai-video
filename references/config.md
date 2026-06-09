# 配置说明

本技能需要三项基础能力：**图片生成**、**文件托管**、**视频生成**。
不绑定特定服务商，用户可根据自己的资源选择不同的供应商组合。

---

## 一、图片生成

用于生成参考图片（航拍图、卷轴画、浮雕海报、像素场景等）。

### 环境变量

```
TRAVEL_PROMO_IMAGE_PROVIDER=<服务商名称：openai / flux / midjourney / other>
TRAVEL_PROMO_IMAGE_API=<图片生成接口地址>
TRAVEL_PROMO_IMAGE_API_KEY=<API密钥>
```

### 支持的服务商示例

| 服务商 | IMAGE_API 示例 | 说明 |
|--------|---------------|------|
| OpenAI (GPT-image-2) | `https://api.openai.com/v1/images/generations` | 同时支持 edits 接口 |
| DashScope (通义万相) | `https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis` | 阿里云 |
| 自建代理 | `https://your-proxy.com/api/openai/v1/images/generations` | OpenAI兼容格式 |

如果服务商支持图片编辑（卷轴铺展模板需要），还需设置：
```
TRAVEL_PROMO_IMAGE_EDIT_API=<图片编辑接口地址>
```

如不支持图片编辑，卷轴铺展模板会改为生成两张独立图片代替。

---

## 二、文件托管

视频生成API通常需要通过URL引用参考图片。需要一种方式把本地图片变成可访问的URL。

### 环境变量

```
TRAVEL_PROMO_STORAGE_PROVIDER=<服务商名称：oss / s3 / r2 / local / none>
```

### 方案选择

| 方案 | 适用场景 | 额外环境变量 |
|------|---------|-------------|
| **阿里云OSS** | 国内用户推荐 | `TRAVEL_PROMO_OSS_ACCESS_KEY`、`TRAVEL_PROMO_OSS_SECRET_KEY`、`TRAVEL_PROMO_OSS_BUCKET`、`TRAVEL_PROMO_OSS_ENDPOINT`、`TRAVEL_PROMO_CDN_HOST`、`TRAVEL_PROMO_OSS_PREFIX` |
| **AWS S3** | 海外用户推荐 | `AWS_ACCESS_KEY_ID`、`AWS_SECRET_ACCESS_KEY`、`TRAVEL_PROMO_S3_BUCKET`、`TRAVEL_PROMO_S3_REGION`、`TRAVEL_PROMO_S3_PREFIX` |
| **Cloudflare R2** | 免流量费 | `TRAVEL_PROMO_R2_ACCOUNT_ID`、`TRAVEL_PROMO_R2_ACCESS_KEY`、`TRAVEL_PROMO_R2_SECRET_KEY`、`TRAVEL_PROMO_R2_BUCKET`、`TRAVEL_PROMO_R2_PUBLIC_URL` |
| **本地HTTP服务** | 开发调试用 | `TRAVEL_PROMO_LOCAL_SERVE_PORT`（默认8080） |
| **none** | 视频API支持直接上传文件时 | 无需额外配置 |

---

## 三、视频生成

用于将参考图片生成视频。

### 环境变量

```
TRAVEL_PROMO_VIDEO_PROVIDER=<服务商名称：happyhorse / jimeng / kling / runway / other>
TRAVEL_PROMO_VIDEO_API=<视频生成接口地址>
TRAVEL_PROMO_VIDEO_API_KEY=<API密钥（如果与图片生成不同）>
```

如果与图片生成共用API密钥，可省略 `TRAVEL_PROMO_VIDEO_API_KEY`，自动复用 `TRAVEL_PROMO_IMAGE_API_KEY`。

### 支持的服务商示例

| 服务商 | 说明 | 关键参数 |
|--------|------|---------|
| **HappyHorse** (马良) | 阿里达摩院，支持参考图生成视频(r2v) | 异步任务，需轮询 `TRAVEL_PROMO_TASK_API` |
| **即梦 (Jimeng)** | 字节跳动，支持图生视频 | 异步任务，有独立的任务查询接口 |
| **可灵 (Kling)** | 快手，支持图生视频 | 异步任务，有独立的任务查询接口 |
| **Runway** | Gen-3/Gen-4，支持 image-to-video | 异步任务 |
| **Pika** | 支持 image-to-video | 异步任务 |

### 异步任务轮询（大部分视频API都是异步的）

```
TRAVEL_PROMO_TASK_API=<任务状态查询接口，含 {task_id} 占位符>
```

---

## 四、通用配置

```
TRAVEL_PROMO_OUTPUT_DIR=<视频输出目录，默认为 images/>
```

---

## 配置示例

### 示例A：阿里云全家桶（OpenAI代理 + OSS + HappyHorse）

```bash
export TRAVEL_PROMO_IMAGE_PROVIDER=openai
export TRAVEL_PROMO_IMAGE_API=https://your-proxy.com/api/openai/v1/images/generations
export TRAVEL_PROMO_IMAGE_EDIT_API=https://your-proxy.com/api/openai/v1/images/edits
export TRAVEL_PROMO_IMAGE_API_KEY=your-api-key

export TRAVEL_PROMO_STORAGE_PROVIDER=oss
export TRAVEL_PROMO_OSS_ACCESS_KEY=your-access-key
export TRAVEL_PROMO_OSS_SECRET_KEY=your-secret-key
export TRAVEL_PROMO_OSS_BUCKET=your-bucket
export TRAVEL_PROMO_OSS_ENDPOINT=https://oss-cn-hangzhou.aliyuncs.com
export TRAVEL_PROMO_CDN_HOST=https://cdn.example.com
export TRAVEL_PROMO_OSS_PREFIX=tour_promo

export TRAVEL_PROMO_VIDEO_PROVIDER=happyhorse
export TRAVEL_PROMO_VIDEO_API=https://your-proxy.com/api/dashscope/v1/services/aigc/video-generation/video-synthesis
export TRAVEL_PROMO_TASK_API=https://your-proxy.com/api/dashscope/v1/tasks/{task_id}
```

### 示例B：即梦 + S3

```bash
export TRAVEL_PROMO_IMAGE_PROVIDER=openai
export TRAVEL_PROMO_IMAGE_API=https://api.openai.com/v1/images/generations
export TRAVEL_PROMO_IMAGE_EDIT_API=https://api.openai.com/v1/images/edits
export TRAVEL_PROMO_IMAGE_API_KEY=sk-xxx

export TRAVEL_PROMO_STORAGE_PROVIDER=s3
export TRAVEL_PROMO_S3_BUCKET=my-travel-videos
export TRAVEL_PROMO_S3_REGION=us-west-2
export TRAVEL_PROMO_S3_PREFIX=promo

export TRAVEL_PROMO_VIDEO_PROVIDER=jimeng
export TRAVEL_PROMO_VIDEO_API=https://jimeng.jianying.com/api/v1/video/generate
export TRAVEL_PROMO_VIDEO_API_KEY=jimeng-api-key
export TRAVEL_PROMO_TASK_API=https://jimeng.jianying.com/api/v1/video/task/{task_id}
```

### 示例C：可灵 + 本地开发

```bash
export TRAVEL_PROMO_IMAGE_PROVIDER=openai
export TRAVEL_PROMO_IMAGE_API=https://api.openai.com/v1/images/generations
export TRAVEL_PROMO_IMAGE_API_KEY=sk-xxx

export TRAVEL_PROMO_STORAGE_PROVIDER=local
export TRAVEL_PROMO_LOCAL_SERVE_PORT=8080

export TRAVEL_PROMO_VIDEO_PROVIDER=kling
export TRAVEL_PROMO_VIDEO_API=https://api.klingai.com/v1/videos/image2video
export TRAVEL_PROMO_VIDEO_API_KEY=kling-api-key
export TRAVEL_PROMO_TASK_API=https://api.klingai.com/v1/videos/image2video/{task_id}
```
