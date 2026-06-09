# 像素漫游

## Overview

| Field | Value |
|-------|-------|
| Template ID | `pixel-world` |
| Style | 星露谷物语像素风格，鸟瞰2D游戏场景 |
| Recommended Duration | 5s per clip, total = 5 x (1 + landmark count) |
| Supported Ratios | 16:9 |
| Reference Images | 1 per clip (start screen + each landmark) |
| Video Model | happyhorse-1.0-r2v |
| Post-processing | ffmpeg concat |

## Suitable Scenarios

- Cities with multiple distinct landmarks/districts
- Destinations with varied scene types (gardens, streets, waterfront, modern)
- Light-hearted, fun tone suitable for social media
- Any destination that would look charming in retro pixel art

## Workflow

### Step 1: Generate Game Start Screen

**API**: GPT-image-2 (`/images/generations`)

**Prompt Template**:
```
星露谷像素风格，游戏启动页。画面中央是带绿叶装饰的木质牌匾，
钉有"{destination}物语"木纹棕色立体大字。背景是{destination}地域像素画，
风景建筑包含{all_landmarks_brief}，只生成建筑景物。
下方有"创建"、"加载"、"回家"、"退出"四个木质功能按钮。
复古像素风，细节丰富，色彩和谐，游戏UI设计感拉满。16:9
```

**Output**: `{destination}_pixel_start.png`

### Step 2: Generate Landmark Images (repeat for each landmark)

**Prompt Template**:
```
星露谷物语像素风格，鸟瞰视角，32x32像素精度。
{landmark_scene_description}，
左下角木质牌匾写"{landmark_name}"，{color_tone}，全景2D。16:9，画面无多余文字
```

**Output**: `{destination}_pixel_{landmark_id}.png`

All images: model `gpt-image-2`, size `1536x1024`, quality `medium`

### Step 3: Upload All Images to OSS

Upload start screen + all landmark images.

### Step 4: Generate Videos (one per image)

**Start Screen Video Prompt**:
```
[Image 1]为像素游戏启动页面。
镜头完全固定不动，画面中背景里的像素小人在缓慢走动，
建筑上的灯光微微闪烁，{water_feature}水面像素波纹缓缓流动，
树叶轻轻摇摆，整体营造像素游戏待机画面的温馨生动感。
一个像素风鼠标箭头缓缓移向"回家"按钮并点击，按钮轻微浮动放大。
保持像素画风格不变。
```

**Landmark Video Prompt Template**:
```
[Image 1]为像素风格的{landmark_name}鸟瞰图。
镜头完全固定不动。{scene_specific_animation}。
整体保持像素画风格不变，{atmosphere}。
```

**Scene-specific animation examples** (adapt per landmark type):

- **Garden/Park**: 荷花池里锦鲤缓缓游动，水面泛起像素涟漪，桥上游客小人缓步行走，灯笼微微摇晃，树木枝叶轻轻摇摆
- **Waterfront/Bund**: 江面像素轮船缓缓驶过留下波纹，建筑群窗户灯光明灭闪烁，江边行人小人缓步散步，路灯微微发光
- **Old Streets/Alleys**: 弄堂里游客小人穿梭走动，店铺门口霓虹招牌灯光闪烁，咖啡馆冒出袅袅热气，晾晒的衣物随风轻轻飘动
- **Modern District**: 摩天楼霓虹灯光不断明灭变幻，江面游轮缓缓驶过泛起像素波纹，天桥上行人小人走动，灯球旋转发光

**Parameters** (all clips):
- model: `happyhorse-1.0-r2v`
- media: `[{type: "reference_image", url: IMAGE_CDN_URL}]`
- resolution: `1080P`
- ratio: `16:9`
- duration: `5`
- watermark: `false`

### Step 5: Poll All Video Tasks

Poll all tasks in parallel, wait for all to complete.

### Step 6: Download & Concatenate

Download all video clips, then use ffmpeg to concatenate:

```bash
# Create concat file
cat > concat.txt << EOF
file 'start_video.mp4'
file 'landmark1_video.mp4'
file 'landmark2_video.mp4'
...
EOF

# Concatenate
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy output.mp4
```

**Output**: `{destination}_pixel_world.mp4`

## Reference Example (Verified)

**Destination**: 上海物语

**Landmarks**: 豫园、外滩、田子坊、陆家嘴

**Start Screen Prompt**:
```
星露谷像素风格，游戏启动页。画面中央是带绿叶装饰的木质牌匾，钉有"上海物语"木纹棕色立体大字。背景是上海地域像素画，风景建筑包含外滩万国建筑群、东方明珠、豫园、石库门弄堂、黄浦江、外白渡桥、武康大楼，只生成建筑景物。下方有"创建"、"加载"、"回家"、"退出"四个木质功能按钮。复古像素风，细节丰富，色彩和谐，游戏UI设计感拉满。16:9
```

**Yuyuan Video Prompt**:
```
[Image 1]为像素风格的豫园鸟瞰图。镜头完全固定不动。画面中荷花池里锦鲤缓缓游动，水面泛起像素涟漪，九曲桥上游客小人缓步行走，湖心亭灯笼微微摇晃，茶馆中有人举杯品茶，树木枝叶轻轻摇摆。整体保持像素画风格不变，营造宁静生动的像素世界。
```

**Result**: 5 clips x 5s = 25s total, 1080P, 30MB concatenated
