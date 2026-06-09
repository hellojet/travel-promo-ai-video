# 卷轴铺展

## Overview

| Field | Value |
|-------|-------|
| Template ID | `scroll-unrolling` |
| Style | 国风古画卷轴从收拢到展开，画面内容逐步显现 |
| Recommended Duration | 10s |
| Supported Ratios | 16:9 |
| Reference Images | 2 (rolled-up scroll + full painting) |
| Video Model | happyhorse-1.0-r2v |

## Suitable Scenarios

- Ancient cities with rich historical heritage (capitals, ancient towns)
- Festival and cultural celebration scenes (lantern festivals, markets)
- Traditional Chinese painting aesthetics (mountains, rivers, classical architecture)
- Any destination that suits ink wash / gongbi painting style

## Workflow

### Step 1: Generate Full Scroll Painting

**API**: GPT-image-2 (`/images/generations`)

**Prompt Template**:
```
生成完整版《{destination}{theme}》全幅卷轴参考图: 
卷轴自右上向左下斜向波浪展开长铺在实木案台，画卷细长。
画卷内部为{era}{destination}{scene_description}全景长卷，
{main_feature}穿城而过，{architecture_description}错落排布，
{decoration_description}，{water_activity}；
{people_activity}，远处{distant_view}；
国风工笔写实，细腻纹理，绢布卷轴质感，{lighting}，
8K细节，画面纵深透视，微缩立体景观，16:9
```

**Parameters**: model `gpt-image-2`, size `1536x1024`, quality `medium`

**Output**: `{destination}_scroll_full.png`

### Step 2: Generate Rolled-Up Scroll (via Image Edit)

**API**: GPT-image-2 Image Edits (`/images/edits`)

**Input**: Step 1 output image

**Prompt** (fixed, no adaptation needed):
```
保留原有卷轴造型、绢布纹理、实木案台构图、拍摄角度和光影，
但将卷轴完全卷起收拢为一根圆柱形卷轴棍，
放置在画面右上方的案台上，卷轴两端露出轴头，
绢布完全收卷看不到任何画面内容，
只有一根收拢的仿古绢本卷轴静置于案台，
光影和材质与原图完全统一，画面干净简洁。
```

**Parameters**: model `gpt-image-2`, size `1536x1024`, quality `medium`

**Output**: `{destination}_scroll_closed.png`

### Step 3: Upload Both Images to OSS

Upload both images, get CDN URLs for `closed` and `full`.

### Step 4: Generate Video

**API**: HappyHorse r2v (async)

**Prompt Template**:
```
[Image 1]为收拢状态的古卷轴，[Image 2]为展开后的《{destination}{theme}》全景长卷。
从卷轴收拢状态起步，卷轴缓缓从右上向左下舒展打开，
{destination}{scene}景观随着卷轴展开逐步显现铺满画面；
{elements}从平面绢布向上弹跳隆起，形成明显3D高低立体层次；
{animation_details}；
镜头跟随卷轴展开节奏匀速缓慢左移推镜，
整体是国风{era_style}+流光数码特效融合的微缩立体古城，
画面流畅稳定无崩坏，4K超清画质。
```

**Parameters**:
- model: `happyhorse-1.0-r2v`
- media: `[{type: "reference_image", url: CLOSED_URL}, {type: "reference_image", url: FULL_URL}]`
- resolution: `1080P`
- ratio: `16:9`
- duration: `{duration}` (default 10)
- watermark: `false`

### Step 5: Poll & Download

Poll every 30s. Download video.

## Reference Example (Verified)

**Destination**: 汴京上元灯会

**Full Scroll Prompt**:
```
生成完整版《汴京上元灯会》全幅卷轴参考图: 卷轴自右上向左下斜向波浪展开长铺在实木案台，画卷细长。画卷内部为北宋汴京上元灯会全景长卷，汴河穿城而过，两岸临水酒楼、瓦舍勾栏、临街茶坊、朱红楼阁错落排布，沿街挂满各式宫灯、花灯、走马灯，河边停靠彩灯画舫，河面游船往来；街巷布满逛灯百姓、挑担小贩、骑马仕绅、游春的闺阁女子、沿街杂耍艺人，远处城楼巍峨，花灯星火；国风工笔写实，细腻纹理，绢布卷轴质感，柔和暖黄灯火光影，8K细节，画面纵深透视，微缩立体景观，16:9
```

**Video Prompt**:
```
[Image 1]为收拢状态的古卷轴，[Image 2]为展开后的《汴京上元灯会》全景长卷。从卷轴收拢状态起步，卷轴缓缓从右上向左下舒展打开，汴京城上元灯会景观随着卷轴展开逐步显现铺满画面；建筑、花灯、汴河、人物从平面绢布向上弹跳隆起，形成明显3D高低立体层次；满城灯火从零星微光慢慢整片点亮，汴河水面添加青蓝流光透明流动特效，画中游人自主走动、小贩拍手叫卖、画舫缓缓漂动；镜头跟随卷轴展开节奏匀速缓慢左移推镜，整体是国风宋韵+流光数码特效融合的微缩立体古城，画面流畅稳定无崩坏，4K超清画质。
```

**Result**: 1080P, 10s, 21MB
