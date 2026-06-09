"""
文旅宣传视频生成 - 通用工具函数

支持多种服务商组合：
- 图片生成：OpenAI兼容接口
- 文件托管：阿里云OSS / AWS S3 / 本地HTTP
- 视频生成：HappyHorse / 即梦 / 可灵 等

所有凭证通过 TRAVEL_PROMO_* 环境变量读取。
"""

import requests
import base64
import os
import time


def _env(name, default=None):
    val = os.environ.get(name, default)
    if val is None:
        raise RuntimeError(f"缺少环境变量: {name}，请参考 references/config.md 进行配置。")
    return val


# ============================================================
# 图片生成
# ============================================================

def generate_image(prompt, filename, size="1536x1024"):
    """生成图片并保存到本地。当前支持 OpenAI 兼容接口。"""
    api_url = _env("TRAVEL_PROMO_IMAGE_API")
    api_key = _env("TRAVEL_PROMO_IMAGE_API_KEY")

    resp = requests.post(api_url, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }, json={
        "model": "gpt-image-2",
        "prompt": prompt,
        "n": 1,
        "size": size,
        "quality": "medium",
        "output_format": "png"
    })
    data = resp.json()
    img_b64 = data["data"][0]["b64_json"]
    filepath = f"images/{filename}"
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(img_b64))
    print(f"已保存: {filepath}")
    return filepath


def edit_image(source_path, prompt, filename, size="1536x1024"):
    """编辑图片（卷轴铺展模板使用）。需要 IMAGE_EDIT_API 环境变量。"""
    api_url = _env("TRAVEL_PROMO_IMAGE_EDIT_API")
    api_key = _env("TRAVEL_PROMO_IMAGE_API_KEY")

    with open(source_path, "rb") as img_file:
        resp = requests.post(api_url, headers={
            "Authorization": f"Bearer {api_key}"
        }, files={"image": img_file}, data={
            "model": "gpt-image-2",
            "prompt": prompt,
            "n": 1,
            "size": size,
            "quality": "medium"
        })
    data = resp.json()
    img_b64 = data["data"][0]["b64_json"]
    filepath = f"images/{filename}"
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(img_b64))
    print(f"已保存: {filepath}")
    return filepath


# ============================================================
# 文件托管
# ============================================================

def upload_file(local_path):
    """
    将本地文件上传并返回可访问的URL。
    根据 TRAVEL_PROMO_STORAGE_PROVIDER 选择不同方案。
    """
    provider = _env("TRAVEL_PROMO_STORAGE_PROVIDER", "oss")

    if provider == "oss":
        return _upload_oss(local_path)
    elif provider == "s3":
        return _upload_s3(local_path)
    elif provider == "local":
        return _serve_local(local_path)
    elif provider == "none":
        return local_path
    else:
        raise RuntimeError(f"不支持的存储方案: {provider}，支持 oss/s3/local/none")


def _upload_oss(local_path):
    """阿里云OSS上传"""
    import oss2
    access_key = _env("TRAVEL_PROMO_OSS_ACCESS_KEY")
    secret_key = _env("TRAVEL_PROMO_OSS_SECRET_KEY")
    bucket_name = _env("TRAVEL_PROMO_OSS_BUCKET")
    endpoint = _env("TRAVEL_PROMO_OSS_ENDPOINT")
    cdn_host = _env("TRAVEL_PROMO_CDN_HOST")
    prefix = _env("TRAVEL_PROMO_OSS_PREFIX")

    auth = oss2.Auth(access_key, secret_key)
    bucket = oss2.Bucket(auth, endpoint, bucket_name)
    filename = os.path.basename(local_path)
    name, ext = os.path.splitext(filename)
    oss_key = f"{prefix}/{name}_{int(time.time())}{ext}"
    bucket.put_object_from_file(oss_key, local_path)
    cdn_url = f"{cdn_host}/{oss_key}"
    print(f"已上传(OSS): {cdn_url}")
    return cdn_url


def _upload_s3(local_path):
    """AWS S3上传"""
    import boto3
    bucket_name = _env("TRAVEL_PROMO_S3_BUCKET")
    region = _env("TRAVEL_PROMO_S3_REGION")
    prefix = _env("TRAVEL_PROMO_S3_PREFIX", "tour_promo")

    s3 = boto3.client("s3", region_name=region)
    filename = os.path.basename(local_path)
    name, ext = os.path.splitext(filename)
    s3_key = f"{prefix}/{name}_{int(time.time())}{ext}"
    s3.upload_file(local_path, bucket_name, s3_key)
    url = f"https://{bucket_name}.s3.{region}.amazonaws.com/{s3_key}"
    print(f"已上传(S3): {url}")
    return url


def _serve_local(local_path):
    """本地HTTP服务（开发调试用）"""
    port = _env("TRAVEL_PROMO_LOCAL_SERVE_PORT", "8080")
    filename = os.path.basename(local_path)
    url = f"http://localhost:{port}/{filename}"
    print(f"本地服务: {url}（请确保本地HTTP服务已启动）")
    return url


# ============================================================
# 视频生成
# ============================================================

def submit_video_task(prompt, image_urls, duration=10):
    """
    提交视频生成任务，返回任务ID。
    根据 TRAVEL_PROMO_VIDEO_PROVIDER 选择不同API格式。
    """
    provider = _env("TRAVEL_PROMO_VIDEO_PROVIDER", "happyhorse")
    video_api = _env("TRAVEL_PROMO_VIDEO_API")
    api_key = os.environ.get("TRAVEL_PROMO_VIDEO_API_KEY") or _env("TRAVEL_PROMO_IMAGE_API_KEY")

    if provider == "happyhorse":
        return _submit_happyhorse(video_api, api_key, prompt, image_urls, duration)
    elif provider == "jimeng":
        return _submit_jimeng(video_api, api_key, prompt, image_urls, duration)
    elif provider == "kling":
        return _submit_kling(video_api, api_key, prompt, image_urls, duration)
    else:
        return _submit_happyhorse(video_api, api_key, prompt, image_urls, duration)


def _submit_happyhorse(api_url, api_key, prompt, image_urls, duration):
    """HappyHorse(马良) 参考图生成视频"""
    media = [{"type": "reference_image", "url": url} for url in image_urls]
    resp = requests.post(api_url, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Dashscope-Async": "enable"
    }, json={
        "model": "happyhorse-1.0-r2v",
        "input": {"prompt": prompt, "media": media},
        "parameters": {
            "resolution": "1080P",
            "ratio": "16:9",
            "duration": duration,
            "watermark": False
        }
    })
    data = resp.json()
    task_id = data["output"]["task_id"]
    print(f"任务已提交(HappyHorse): {task_id}")
    return task_id


def _submit_jimeng(api_url, api_key, prompt, image_urls, duration):
    """即梦 图生视频"""
    resp = requests.post(api_url, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }, json={
        "prompt": prompt,
        "image_url": image_urls[0],
        "duration": duration,
        "resolution": "1080p",
        "aspect_ratio": "16:9"
    })
    data = resp.json()
    task_id = data.get("task_id") or data.get("data", {}).get("task_id")
    print(f"任务已提交(即梦): {task_id}")
    return task_id


def _submit_kling(api_url, api_key, prompt, image_urls, duration):
    """可灵 图生视频"""
    resp = requests.post(api_url, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }, json={
        "prompt": prompt,
        "image": image_urls[0],
        "duration": str(duration),
        "aspect_ratio": "16:9",
        "mode": "std"
    })
    data = resp.json()
    task_id = data.get("task_id") or data.get("data", {}).get("task_id")
    print(f"任务已提交(可灵): {task_id}")
    return task_id


# ============================================================
# 任务轮询与下载
# ============================================================

def poll_and_download(task_id, output_filename, interval=30):
    """轮询任务状态，完成后下载视频。"""
    task_api = _env("TRAVEL_PROMO_TASK_API")
    api_key = os.environ.get("TRAVEL_PROMO_VIDEO_API_KEY") or _env("TRAVEL_PROMO_IMAGE_API_KEY")
    provider = _env("TRAVEL_PROMO_VIDEO_PROVIDER", "happyhorse")

    task_url = task_api.format(task_id=task_id)

    while True:
        resp = requests.get(task_url, headers={"Authorization": f"Bearer {api_key}"})
        data = resp.json()

        status, video_url = _parse_task_status(data, provider)
        print(f"任务 {task_id}: {status}")

        if status == "SUCCEEDED":
            filepath = f"images/{output_filename}"
            video_data = requests.get(video_url).content
            with open(filepath, "wb") as f:
                f.write(video_data)
            print(f"已下载: {filepath} ({len(video_data) // 1024 // 1024}MB)")
            return filepath
        elif status == "FAILED":
            print(f"任务失败: {data}")
            return None
        time.sleep(interval)


def _parse_task_status(data, provider):
    """从不同服务商的响应中解析任务状态和视频URL。"""
    if provider == "happyhorse":
        status = data.get("output", {}).get("task_status", "UNKNOWN")
        video_url = None
        if status == "SUCCEEDED":
            video_url = data["output"]["results"][0]["url"]
        return status, video_url

    elif provider == "jimeng":
        state = data.get("data", {}).get("state") or data.get("state", "")
        status_map = {"SUCCESS": "SUCCEEDED", "FAILED": "FAILED", "PROCESSING": "RUNNING"}
        status = status_map.get(state.upper(), "RUNNING")
        video_url = data.get("data", {}).get("video_url") if status == "SUCCEEDED" else None
        return status, video_url

    elif provider == "kling":
        state = data.get("data", {}).get("task_status") or data.get("task_status", "")
        status_map = {"succeed": "SUCCEEDED", "failed": "FAILED", "processing": "RUNNING"}
        status = status_map.get(state.lower(), "RUNNING")
        video_url = None
        if status == "SUCCEEDED":
            works = data.get("data", {}).get("task_result", {}).get("videos", [])
            video_url = works[0]["url"] if works else None
        return status, video_url

    else:
        return "UNKNOWN", None


# ============================================================
# 辅助工具
# ============================================================

def extract_bg_color_and_save(source_path, output_filename):
    """从图片角落提取主色调，生成纯色背景图（浮雕生长模板使用）。"""
    from PIL import Image
    import numpy as np
    img = Image.open(source_path)
    arr = np.array(img)
    corners = np.concatenate([
        arr[:100, :100].reshape(-1, 3),
        arr[:100, -100:].reshape(-1, 3),
        arr[-100:, :100].reshape(-1, 3),
    ])
    avg = corners.mean(axis=0).astype(int)
    solid = Image.new('RGB', (1536, 1024), (int(avg[0]), int(avg[1]), int(avg[2])))
    filepath = f"images/{output_filename}"
    solid.save(filepath)
    print(f"已保存纯色底图: {filepath}, 颜色: RGB({avg[0]},{avg[1]},{avg[2]})")
    return filepath
