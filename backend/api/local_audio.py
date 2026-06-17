from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import subprocess
import os
import uuid

router = APIRouter(prefix="/api/local", tags=["Local Audio"])

OUTPUT_DIR = "storage/local"
os.makedirs(OUTPUT_DIR, exist_ok=True)


class LocalAudioRequest(BaseModel):
    file_path: str
    start_time: int
    end_time: int


@router.post("/trim")
async def trim_local_audio(data: LocalAudioRequest):

    input_path = data.file_path.strip().replace('"', '')

    if not os.path.exists(input_path):
        raise HTTPException(status_code=400, detail="File not found")

    if data.end_time <= data.start_time:
        raise HTTPException(status_code=400, detail="Invalid time range")

    duration = data.end_time - data.start_time

    name = uuid.uuid4().hex
    output_path = os.path.join(OUTPUT_DIR, f"{name}.wav")

    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss", str(data.start_time),  # START
                "-i", input_path,             # INPUT
                "-t", str(duration),          # DURATION
                "-vn",
                output_path
            ],
            check=True
        )

    except subprocess.CalledProcessError:
        raise HTTPException(status_code=500, detail="FFmpeg failed")

    return {
        "output": f"/storage/local/{name}.wav"
    }