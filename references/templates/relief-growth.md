# 浮雕生长

## Overview

| Field | Value |
|-------|-------|
| Template ID | `relief-growth` |
| Style | 立体浮雕城市地图海报，元素从底板逐渐生长突起 |
| Recommended Duration | 10s |
| Supported Ratios | 16:9 |
| Reference Images | 2 (solid background + full relief) |
| Video Model | happyhorse-1.0-r2v |

## Suitable Scenarios

- Cities with distinctive terrain (mountain cities, river cities, coastal cities)
- Destinations with strong architectural identity
- Modern + traditional mixed cityscapes
- Any destination suitable for a premium poster / art installation aesthetic

## Workflow

### Step 1: Generate Relief City Map Poster

**API**: GPT-image-2 (`/images/generations`)

**Prompt Template**:
```
设计一张高级「立体浮雕城市地图海报」，主题为【{destination}】的【{theme_tagline}】。
整体不是普通平面插画，而是结合微缩城市模型、立体浮雕地图、建筑沙盘、当代海报设计的物理装置级视觉作品。
背景为极简【{bg_color_desc}】底板，大面积留白，呈现高级展览海报与收藏级城市装置美学。
画面右下角或底部偏右放置一个极小的背影人物（或{vehicle}），作为视觉叙事起点。
从该主体延伸出一条自然流动的主线（{main_line}），
这条主线逐渐演化为城市地形与河流系统，并有机串联整座城市的代表性元素。
沿着主线依次组织：{landmarks_list}。
所有视觉元素必须呈现为"从底板上真实立体突起"的浮雕模型效果，
具有明确的多层厚度变化（3-12mm不等），锐利干净的边缘切面、柔和自然阴影与精致高光。
材质为哑光硬质树脂/亚克力建筑模型质感，坚硬、精致、整洁，
像被CNC精密雕刻并手工拼装而成的实体艺术装置。
色彩严格围绕【{theme_tagline}】展开，主色调【{primary_colors}】，
辅以【{accent_colors}】，整体低饱和、高级统一，极简克制。
通过{seasonal_elements}等季节元素体现时间氛围，但绝不艳丽。
在画面左上角以同风格优雅字体加入主标题"【{destination}·{theme_tagline}】"，
下方搭配简洁副标题"{subtitle}"和少量诗意描述文字块。
所有文字需与浮雕风格高度统一，具有纪念感与收藏级质感。
整体气质：优雅、克制、精致、纪念感、城市收藏感、可系列化。
```

**Parameters**: model `gpt-image-2`, size `1536x1024`, quality `medium`

**Output**: `{destination}_relief.png`

### Step 2: Extract Dominant Color & Generate Solid Background

**Method**: Python PIL/numpy — sample corner pixels from the relief image to get the background color, then create a solid color 1536x1024 image.

```python
from PIL import Image
import numpy as np

img = Image.open('{destination}_relief.png')
arr = np.array(img)
corners = np.concatenate([
    arr[:100, :100].reshape(-1, 3),
    arr[:100, -100:].reshape(-1, 3),
    arr[-100:, :100].reshape(-1, 3),
])
avg = corners.mean(axis=0).astype(int)
solid = Image.new('RGB', (1536, 1024), (int(avg[0]), int(avg[1]), int(avg[2])))
solid.save('{destination}_solid_bg.png')
```

**Output**: `{destination}_solid_bg.png`

### Step 3: Upload Both Images to OSS

Upload both images, get CDN URLs.

### Step 4: Generate Video

**API**: HappyHorse r2v (async)

**Prompt Template**:
```
过渡丝滑，MG动画，微缩元素一点点生长出来，最后出现文字，不要旁白。
从纯色{bg_color_desc}背景开始，画面中央逐渐浮现立体浮雕城市元素，
{destination}的{key_features}从底板中一点点生长突起，
形成精致的立体浮雕地图海报效果，
最后标题文字"{destination}·{theme_tagline}"优雅淡入。
```

**Parameters**:
- model: `happyhorse-1.0-r2v`
- media: `[{type: "reference_image", url: SOLID_BG_URL}, {type: "reference_image", url: RELIEF_URL}]`
- resolution: `1080P`
- ratio: `16:9`
- duration: `{duration}` (default 10)
- watermark: `false`

### Step 5: Poll & Download

Poll every 30s. Download video.

## Reference Example (Verified)

**Destination**: 重庆 · 酷暑山城

**Relief Prompt** (abbreviated):
```
设计一张高级「立体浮雕城市地图海报」，主题为【重庆】的【酷暑山城】。...背景为极简【深炭灰蓝】底板...沿着主线依次组织：解放碑、洪崖洞、李子坝轻轨穿楼、千厮门大桥、南山一棵树观景带、朝天门码头、黄梅垭老街、山城梯坎巷弄、现代高楼群。...主色调【浓荫墨绿与岩层褐褚】，辅以【雾蓝与暖橙高光】...
```

**Extracted BG Color**: RGB(37, 43, 49) — deep charcoal blue

**Video Prompt**:
```
过渡丝滑，MG动画，微缩元素一点点生长出来，最后出现文字，不要旁白。从纯色深炭灰蓝背景开始，画面中央逐渐浮现立体浮雕城市元素，重庆山城的建筑、桥梁、长江、阶梯从底板中一点点生长突起，形成精致的立体浮雕地图海报效果，最后标题文字"重庆·酷暑山城"优雅淡入。
```

**Result**: 1080P, 10s, 12MB
