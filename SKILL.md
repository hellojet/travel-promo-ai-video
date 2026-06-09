---
name: travel-promo-ai-video
description: >
  AI文旅宣传视频生成，支持多种电影级视觉风格。
  覆盖完整流程：AI图片生成 → 文件托管 → AI视频生成 → 轮询 → 下载。
  不绑定特定服务商，支持多种图片生成API、文件托管方案和视频生成API。
  内置四种模板：FPV无人机穿越、国风卷轴铺展、浮雕城市生长动画、像素风游戏世界。
  当用户提到 文旅视频、宣传片、宣传视频、景点视频、旅游视频、tour video、promotional video、
  travel video、destination video，或者想要制作任何旅游/文旅/目的地宣传内容时触发此技能。
  当用户提到具体模板风格如 FPV穿越、卷轴、浮雕、像素风，或要求从航拍/卷轴/浮雕/像素图片
  生成视频时，也应触发此技能。
argument-hint: "<目的地名称，如：杭州西湖>"
allowed-tools:
  - Bash
  - Read
  - Write
  - AskUserQuestion
---

# 文旅宣传视频生成

根据用户指定的目的地或景点名称，自动生成多种风格的AI文旅宣传视频。
完整流程自动执行：生成参考图片 → 上传至CDN → AI模型生成视频 → 下载成品。

## 可用模板

| 模板           | 风格            | 时长        | 参考图数量        |
| ------------ | ------------- | --------- | ------------ |
| **FPV 一镜到底** | 无人机第一人称穿越飞行   | 10秒       | 1张（航拍图）      |
| **卷轴铺展**     | 国风古画卷轴从收拢到展开  | 10秒       | 2张（收拢 + 展开）  |
| **浮雕生长**     | 立体浮雕城市地图从底板生长 | 10秒       | 2张（纯色底 + 浮雕） |
| **像素漫游**     | 星露谷像素风鸟瞰游戏场景  | 每段5秒 × N段 | 每段1张         |

## 前置条件

本技能需要三项基础能力，不绑定特定服务商：

1. **图片生成** — 用于生成参考图片（支持 OpenAI GPT-image-2、通义万相等）
2. **文件托管** — 将图片变成可访问的URL（支持 阿里云OSS、AWS S3、Cloudflare R2、本地HTTP等）
3. **视频生成** — 从参考图片生成视频（支持 HappyHorse、即梦、可灵、Runway等）

使用前需设置相应环境变量，详见 `references/config.md`，其中包含多种服务商组合的完整配置示例。

核心环境变量：

```
TRAVEL_PROMO_IMAGE_PROVIDER   — 图片生成服务商（openai / flux / other）
TRAVEL_PROMO_IMAGE_API        — 图片生成接口地址
TRAVEL_PROMO_IMAGE_API_KEY    — 图片生成API密钥
TRAVEL_PROMO_STORAGE_PROVIDER — 文件托管方案（oss / s3 / r2 / local / none）
TRAVEL_PROMO_VIDEO_PROVIDER   — 视频生成服务商（happyhorse / jimeng / kling / runway / other）
TRAVEL_PROMO_VIDEO_API        — 视频生成接口地址
TRAVEL_PROMO_TASK_API         — 任务轮询接口地址（含 {task_id} 占位符）
```

## 执行流程

### 第一步：获取目的地

如果用户在 `$ARGUMENTS` 中提供了目的地，直接使用。否则询问：

```
请问您想为哪个目的地或景点生成宣传视频？
（例如：杭州西湖、重庆、上海、汴京上元灯会）
```

### 第二步：选择模板

用 `AskUserQuestion` 让用户选择模板：

- **FPV 一镜到底** — 无人机穿越飞行，适合有水面、山体、桥梁的自然景区，极致动感与沉浸感
- **卷轴铺展** — 国风古画卷轴展开，适合古城、历史文化名城，工笔写实长卷风格
- **浮雕生长** — 立体浮雕从底板生长，适合有独特地形和建筑特色的城市，高级海报装置美感
- **像素漫游** — 像素风游戏场景，适合有多个标志性景点的城市，趣味复古，适合社交媒体传播

### 第三步：收集参数

用 `AskUserQuestion` 收集：

- **视频时长**：默认按模板推荐值（可调整）
- **像素漫游专属**：景点列表（3-5个），如不提供则根据目的地自动规划

### 第四步：读取模板并执行

根据用户选择，读取 `references/templates/` 下对应的模板文档：

| 模板       | 模板文件                                       |
| -------- | ------------------------------------------ |
| FPV 一镜到底 | `references/templates/fpv-flythrough.md`   |
| 卷轴铺展     | `references/templates/scroll-unrolling.md` |
| 浮雕生长     | `references/templates/relief-growth.md`    |
| 像素漫游     | `references/templates/pixel-world.md`      |

每个模板文档包含：

- 带 `{占位符}` 的提示词模板，需根据目的地适配
- 分步骤的工作流程和API参数
- 经过验证的参考示例，展示实际使用过的提示词

API配置详见 `references/config.md`。

### 第五步：适配提示词

将模板中的占位符替换为目的地的实际内容，这需要创意适配：

- 根据目的地特点选择合适的景点、色调、氛围描述
- 匹配目的地的特征（历史 vs 现代、沿海 vs 山城等）
- 参考模板文档中「参考示例」部分，了解经过验证的提示词风格

### 第六步：执行生成流程

使用 `scripts/tour_video_utils.py` 中的工具函数执行各步骤。在Bash中运行Python：

```python
import sys
sys.path.insert(0, '.claude/skills/travel-promo-ai-video/scripts')
from tour_video_utils import *
import os
os.chdir('<项目根目录>')
```

按模板工作流依次调用以下函数：

1. `generate_image(prompt, filename)` — 生成参考图片
2. `edit_image(source, prompt, filename)` — 编辑图片（仅卷轴铺展模板使用）
3. `extract_bg_color_and_save(source, filename)` — 提取主色调生成纯色底图（仅浮雕生长模板使用）
4. `upload_file(local_path)` → 返回可访问的URL（自动选择配置的托管方案）
5. `submit_video_task(prompt, [image_urls], duration)` → 返回任务ID
6. `poll_and_download(task_id, output_filename)` → 返回下载后的视频路径

**像素漫游模板**生成所有片段后，使用ffmpeg拼接：

```bash
ffmpeg -y -f concat -safe 0 -i images/concat.txt -c copy images/{destination}_pixel_world.mp4
```

### 第七步：输出成品

最终视频保存为 `images/{目的地}_{模板ID}.mp4`，告知用户文件路径和大小。

## 模板速查

### FPV 一镜到底

- 流程：生成航拍图 → 上传 → 生成视频
- 提示词要点：第一人称无人机FPV视角、超高速穿梭飞行、一镜到底
- 适用场景：湖泊、河流、峡谷、标志性天际线

### 卷轴铺展

- 流程：生成完整画卷 → 编辑生成收拢卷轴 → 上传两张 → 生成视频
- 提示词要点：卷轴从右上向左下舒展打开、3D立体层次弹跳隆起、暖黄灯火光影
- 适用场景：古都、灯会节庆、水墨山水

### 浮雕生长

- 流程：生成浮雕海报 → 提取主色调生成纯色底图 → 上传两张 → 生成视频
- 提示词要点：MG动画、微缩元素从底板一点点生长突起、标题文字优雅淡入
- 适用场景：山城、江城、古今交融的城市

### 像素漫游

- 流程：生成游戏启动页 + 各景点图 → 全部上传 → 每张图分别生成视频（固定镜头！） → ffmpeg拼接
- 提示词要点：星露谷像素风、镜头完全固定不动、生活化动效（小人走动、灯光闪烁、水流流动）
- 适用场景：拥有3-5个标志性景点的城市，社交媒体内容

## 目录结构

```
travel-promo-ai-video/
├── SKILL.md                   ← 当前文件
├── scripts/
│   └── tour_video_utils.py    ← 可复用的Python工具函数
└── references/
    ├── config.md              ← API接口与环境变量配置说明
    └── templates/
        ├── fpv-flythrough.md  ← FPV一镜到底模板（工作流 + 提示词 + 示例）
        ├── scroll-unrolling.md ← 卷轴铺展模板
        ├── relief-growth.md   ← 浮雕生长模板
        └── pixel-world.md     ← 像素漫游模板
```
