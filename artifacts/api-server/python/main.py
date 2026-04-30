"""
FastAPI server wrapping Clipfly, GeminiGen, and Spoo.me shortlink features.
Mounted under /api prefix via the workspace proxy.
"""

import asyncio
import base64
import os
from typing import List, Optional, Literal

import requests
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from clipfly import (
    register_clipfly_sync,
    upload_to_clipfly_sync,
    compress_image_sync,
    submit_text_to_image_task_sync,
    submit_image_task_sync,
    submit_image_combination_task_sync,
    submit_text_to_video_task_sync,
    submit_video_task_sync,
    poll_clipfly_task,
)
from geminigen import (
    get_video_token_sync,
    get_geminigen_task_sync,
    poll_geminigen_task,
)
from short import shortlink

app = FastAPI(title="AI Generation API", version="1.0.0", root_path="/api")


# ---------- Helpers ----------

def _bytes_from_input(image_b64: Optional[str], image_url: Optional[str], filename: str = "image.jpg"):
    """Return (bytes, filename) from either base64 or URL."""
    if image_b64:
        try:
            if "," in image_b64:
                image_b64 = image_b64.split(",", 1)[1]
            return base64.b64decode(image_b64), filename
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid base64 image: {e}")
    if image_url:
        try:
            r = requests.get(image_url, timeout=30)
            r.raise_for_status()
            return r.content, filename
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to fetch image_url: {e}")
    raise HTTPException(status_code=400, detail="image_b64 or image_url is required")


async def _clipfly_upload_image(image_bytes: bytes, filename: str, token: str):
    """Compress + upload to clipfly storage. Returns (storage_path, material_id)."""
    compressed_bytes, new_name = await asyncio.to_thread(
        compress_image_sync, image_bytes, filename
    )
    b64 = base64.b64encode(compressed_bytes).decode("utf-8")
    storage_path, user_id, err = await asyncio.to_thread(
        upload_to_clipfly_sync, b64, new_name, token
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    return storage_path, user_id


# ---------- Health ----------

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {
        "name": "AI Generation API",
        "endpoints": [
            "GET  /api/healthz",
            "POST /api/clipfly/register",
            "POST /api/clipfly/text-to-image",
            "POST /api/clipfly/image-to-image",
            "POST /api/clipfly/image-combine",
            "POST /api/clipfly/text-to-video",
            "POST /api/clipfly/image-to-video",
            "POST /api/geminigen/token",
            "POST /api/geminigen/video",
            "POST /api/short",
        ],
    }


# ---------- Clipfly: register ----------

@app.post("/clipfly/register")
async def clipfly_register():
    token, err = await asyncio.to_thread(register_clipfly_sync)
    if err:
        raise HTTPException(status_code=502, detail=err)
    return {"token": token}


# ---------- Clipfly: text-to-image ----------

class T2IReq(BaseModel):
    prompt: str = Field(..., min_length=1)
    size_id: str = Field("9:16", description="One of 1:1,9:16,16:9,3:4,4:3,2:3,3:2,21:9")
    token: Optional[str] = Field(None, description="Optional pre-fetched clipfly token")


@app.post("/clipfly/text-to-image")
async def clipfly_t2i(req: T2IReq):
    token = req.token
    if not token:
        token, err = await asyncio.to_thread(register_clipfly_sync)
        if err:
            raise HTTPException(status_code=502, detail=err)
    queue_id, err = await asyncio.to_thread(
        submit_text_to_image_task_sync, req.prompt, token, req.size_id
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    status, result = await poll_clipfly_task(queue_id, token, is_img=True)
    if status != "success":
        raise HTTPException(status_code=502, detail={"status": status, "reason": result})
    return {"status": status, "url": result, "queue_id": queue_id, "token": token}


# ---------- Clipfly: image-to-image ----------

class I2IReq(BaseModel):
    prompt: str = Field(..., min_length=1)
    image_b64: Optional[str] = None
    image_url: Optional[str] = None
    token: Optional[str] = None


@app.post("/clipfly/image-to-image")
async def clipfly_i2i(req: I2IReq):
    token = req.token
    if not token:
        token, err = await asyncio.to_thread(register_clipfly_sync)
        if err:
            raise HTTPException(status_code=502, detail=err)
    img_bytes, fname = _bytes_from_input(req.image_b64, req.image_url)
    storage_path, material_id = await _clipfly_upload_image(img_bytes, fname, token)
    queue_id, err = await asyncio.to_thread(
        submit_image_task_sync, storage_path, req.prompt, token, material_id
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    status, result = await poll_clipfly_task(queue_id, token, is_img=True)
    if status != "success":
        raise HTTPException(status_code=502, detail={"status": status, "reason": result})
    return {"status": status, "url": result, "queue_id": queue_id, "token": token}


# ---------- Clipfly: image combination ----------

class ImageInput(BaseModel):
    image_b64: Optional[str] = None
    image_url: Optional[str] = None


class CombineReq(BaseModel):
    prompt: str = Field(..., min_length=1)
    images: List[ImageInput] = Field(..., min_length=2, max_length=5)
    size_id: str = "9:16"
    token: Optional[str] = None


@app.post("/clipfly/image-combine")
async def clipfly_combine(req: CombineReq):
    token = req.token
    if not token:
        token, err = await asyncio.to_thread(register_clipfly_sync)
        if err:
            raise HTTPException(status_code=502, detail=err)
    paths = []
    user_id = ""
    for idx, img in enumerate(req.images):
        b, n = _bytes_from_input(img.image_b64, img.image_url, filename=f"image_{idx}.jpg")
        sp, mid = await _clipfly_upload_image(b, n, token)
        paths.append(sp)
        # All uploads use the same account so user_id is consistent; just keep one.
        if not user_id:
            user_id = mid
    queue_id, err = await asyncio.to_thread(
        submit_image_combination_task_sync, paths, req.prompt, token, user_id, req.size_id
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    status, result = await poll_clipfly_task(queue_id, token, is_img=True)
    if status != "success":
        raise HTTPException(status_code=502, detail={"status": status, "reason": result})
    return {"status": status, "url": result, "queue_id": queue_id, "token": token}


# ---------- Clipfly: text-to-video ----------

class T2VReq(BaseModel):
    prompt: str = Field(..., min_length=1)
    voice: str = Field("none", description="'none' or a voice id; controls audio")
    model: Literal["seedance", "veo"] = "veo"
    ratio: str = Field("9:16")
    token: Optional[str] = None


@app.post("/clipfly/text-to-video")
async def clipfly_t2v(req: T2VReq):
    token = req.token
    if not token:
        token, err = await asyncio.to_thread(register_clipfly_sync)
        if err:
            raise HTTPException(status_code=502, detail=err)
    queue_id, err = await asyncio.to_thread(
        submit_text_to_video_task_sync, req.prompt, token, req.voice, req.model, req.ratio
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    status, result = await poll_clipfly_task(queue_id, token, is_img=False)
    if status != "success":
        raise HTTPException(status_code=502, detail={"status": status, "reason": result})
    return {"status": status, "url": result, "queue_id": queue_id, "token": token}


# ---------- Clipfly: image-to-video ----------

class I2VReq(BaseModel):
    prompt: str = Field(..., min_length=1)
    image_b64: Optional[str] = None
    image_url: Optional[str] = None
    voice: str = "none"
    model: Literal["seedance", "veo", "lumen"] = "veo"
    token: Optional[str] = None


@app.post("/clipfly/image-to-video")
async def clipfly_i2v(req: I2VReq):
    token = req.token
    if not token:
        token, err = await asyncio.to_thread(register_clipfly_sync)
        if err:
            raise HTTPException(status_code=502, detail=err)
    img_bytes, fname = _bytes_from_input(req.image_b64, req.image_url)
    storage_path, _ = await _clipfly_upload_image(img_bytes, fname, token)
    queue_id, err = await asyncio.to_thread(
        submit_video_task_sync, storage_path, req.prompt, token, req.voice, req.model
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    status, result = await poll_clipfly_task(queue_id, token, is_img=False)
    if status != "success":
        raise HTTPException(status_code=502, detail={"status": status, "reason": result})
    return {"status": status, "url": result, "queue_id": queue_id, "token": token}


# ---------- GeminiGen: token ----------

@app.post("/geminigen/token")
async def gg_token():
    token = await asyncio.to_thread(get_video_token_sync)
    if not token:
        raise HTTPException(status_code=502, detail="Failed to obtain GeminiGen token")
    return {"token": token}


# ---------- GeminiGen: video ----------

class GGVideoReq(BaseModel):
    prompt: str = Field(..., min_length=1)
    model: Literal["veo_fast", "veo_lite", "grok"] = "veo_fast"
    ratio: str = "9:16"
    images: List[ImageInput] = Field(default_factory=list)
    token: Optional[str] = None


@app.post("/geminigen/video")
async def gg_video(req: GGVideoReq):
    token = req.token
    if not token:
        token = await asyncio.to_thread(get_video_token_sync)
        if not token:
            raise HTTPException(status_code=502, detail="Failed to obtain GeminiGen token")
    images_payload = []
    for idx, img in enumerate(req.images):
        b, n = _bytes_from_input(img.image_b64, img.image_url, filename=f"image_{idx}.jpg")
        images_payload.append({"bytes": b, "name": n})
    uuid_str, err = await asyncio.to_thread(
        get_geminigen_task_sync, req.prompt, token, images_payload, req.model, req.ratio
    )
    if err:
        raise HTTPException(status_code=502, detail=err)
    status, result = await poll_geminigen_task(uuid_str, token)
    if status != "success":
        raise HTTPException(status_code=502, detail={"status": status, "reason": result})
    return {"status": status, "url": result, "uuid": uuid_str, "token": token}


# ---------- Short link ----------

class ShortReq(BaseModel):
    url: str


@app.post("/short")
async def short(req: ShortReq):
    try:
        s = await asyncio.to_thread(shortlink, req.url)
        return {"short_url": s}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", "8080"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
