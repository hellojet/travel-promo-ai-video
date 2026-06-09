# FPV 一镜到底

## Overview

| Field | Value |
|-------|-------|
| Template ID | `fpv-flythrough` |
| Style | FPV无人机第一人称穿越飞行 |
| Recommended Duration | 10s |
| Supported Ratios | 16:9 |
| Reference Images | 1 (aerial photo) |
| Video Model | happyhorse-1.0-r2v |

## Suitable Scenarios

- Natural scenic spots with water, mountains, bridges (lakes, rivers, gorges)
- Cities with iconic skyline and landmarks
- Historical sites with large architectural complexes
- Any destination where an aerial fly-through would be dramatic

## Workflow

### Step 1: Generate Aerial Photo

**API**: GPT-image-2 (`/images/generations`)

**Prompt Template**:
```
Ultra realistic aerial drone photograph of {destination} China from above, 
bird eye view looking straight down at 45 degree angle. 
Visible landmarks: {landmarks_description}. 
Golden hour warm sunlight, calm reflections, lush green vegetation. 
Ultra high resolution drone view, cinematic color grading, 8K quality photography. 
No text, no labels, no watermark.
```

**Parameters**:
- model: `gpt-image-2`
- size: `1536x1024`
- quality: `medium`
- output_format: `png`

**Output**: `{destination}_aerial.png`

### Step 2: Upload to OSS

Upload `{destination}_aerial.png` to OSS, get CDN URL.

### Step 3: Generate Video

**API**: HappyHorse r2v (async)

**Prompt Template**:
```
[Image 1]为{destination}的航拍全景。
镜头采用第一人称无人机视角（FPV），超高速穿梭飞行，电影化运镜，一镜到底。
无人机从{landmark_1}上空俯冲而下，紧贴{surface}高速掠过，{surface_effect}，
随即拉升飞越{landmark_2}，穿过{passage}，
沿{path}低空飞行掠过{landmark_3}，
急速转弯绕{landmark_4}盘旋上升，俯瞰整个{destination}全景，
最后高速穿入{landmark_5}之间。
画面全程保持超高速运动模糊与电影级色彩，光线为黄金时段暖色调，
{atmosphere}。风格参考FPV穿越机航拍，极致动感与沉浸感。
```

**Parameters**:
- model: `happyhorse-1.0-r2v`
- media: `[{type: "reference_image", url: CDN_URL}]`
- resolution: `1080P`
- ratio: `16:9`
- duration: `{duration}` (default 10)
- watermark: `false`

### Step 4: Poll & Download

Poll `TASK_API` every 30s until `SUCCEEDED` or `FAILED`. Download video.

## Reference Example (Verified)

**Destination**: 杭州西湖

**Aerial Prompt**:
```
Ultra realistic aerial drone photograph of Hangzhou West Lake China from above, 
bird eye view looking straight down at 45 degree angle. 
Visible landmarks: Su Causeway cutting across the lake, Three Pools Mirroring the Moon stone pagodas in the water, Broken Bridge and Bai Causeway in the north, Leifeng Pagoda on the southern hill, city skyline on the east shore. 
Golden hour warm sunlight, calm mirror-like water reflections, lush green trees along the causeways. 
Ultra high resolution drone view, cinematic color grading, 8K quality photography. 
No text, no labels, no watermark.
```

**Video Prompt**:
```
[Image 1]为杭州西湖的航拍全景。镜头采用第一人称无人机视角（FPV），超高速穿梭飞行，电影化运镜，一镜到底。无人机从断桥残雪上空俯冲而下，紧贴湖面高速掠过，水花四溅，随即拉升飞越苏堤春晓的杨柳长堤，穿过堤上石桥桥洞，沿湖面低空飞行掠过三潭印月的三座石塔，急速转弯绕雷峰塔盘旋上升，俯瞰整个西湖全景，最后高速穿入花港观鱼的园林树冠之间。画面全程保持超高速运动模糊与电影级色彩，光线为黄金时段暖色调，湖水波光粼粼，远山如黛。风格参考FPV穿越机航拍，极致动感与沉浸感。
```

**Result**: 1080P, 10s, 18MB
