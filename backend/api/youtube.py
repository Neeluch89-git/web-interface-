from fastapi import APIRouter, HTTPException, UploadFile, File, Form
import os
import uuid
import subprocess
import re
import shutil

router = APIRouter(prefix="/api/youtube", tags=["YouTube"])

# ================= PATH SETUP =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "..", "storage", "youtube")
TMP_DIR = os.path.join(STORAGE_DIR, "tmp")
OUTPUT_DIR = os.path.join(STORAGE_DIR, "outputs")

os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ================= TIME CONVERTER =================
def time_to_seconds(value) -> int:
    if isinstance(value, int):
        return value

    value = str(value).strip()
    parts = value.split(":")

    try:
        parts = list(map(int, parts))
    except:
        raise HTTPException(status_code=400, detail="Invalid time format")

    if len(parts) == 1:
        return parts[0]
    elif len(parts) == 2:
        return parts[0] * 60 + parts[1]
    elif len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    else:
        raise HTTPException(status_code=400, detail="Invalid time format")


# ================= SAFE FILENAME =================
def clean_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", name)


# ================= MAIN API =================
@router.post("/extract")
async def extract_audio(
    url: str = Form(None),
    start_time: str = Form(...),
    end_time: str = Form(...),
    filename: str = Form(None),
    file_upload: UploadFile = File(None)
):

    start_sec = time_to_seconds(start_time)
    end_sec = time_to_seconds(end_time)

    if end_sec <= start_sec:
        raise HTTPException(
            status_code=400,
            detail="end_time must be greater than start_time"
        )

    duration = end_sec - start_sec
    name = clean_filename(filename) if filename else uuid.uuid4().hex

    output_mp3 = os.path.join(OUTPUT_DIR, f"{name}.mp3")
    output_wav = os.path.join(OUTPUT_DIR, f"{name}.wav")

    try:

        # ==========================================================
        # CASE 1: Uploaded File
        # ==========================================================
        if file_upload:

            temp_input_path = os.path.join(TMP_DIR, f"{name}_{file_upload.filename}")

            with open(temp_input_path, "wb") as buffer:
                shutil.copyfileobj(file_upload.file, buffer)

            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss", str(start_sec),
                    "-i", temp_input_path,
                    "-t", str(duration),
                    "-vn",
                    "-acodec", "libmp3lame",
                    output_mp3,
                ],
                check=True
            )

        # ==========================================================
        # CASE 2: Local File Path (Existing Feature)
        # ==========================================================
        elif url and os.path.exists(url.strip().replace('"', '')):

            input_path = url.strip().replace('"', '')

            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss", str(start_sec),
                    "-i", input_path,
                    "-t", str(duration),
                    "-vn",
                    "-acodec", "libmp3lame",
                    output_mp3,
                ],
                check=True
            )

        # ==========================================================
        # CASE 3: YouTube URL (Existing Feature)
        # ==========================================================
        elif url:

            temp_template = os.path.join(TMP_DIR, f"{name}.%(ext)s")

            subprocess.run(
                [
                    "yt-dlp",
                    url,
                    "-f", "bestaudio",
                    "--no-playlist",
                    "-o", temp_template,
                ],
                check=True
            )

            temp_audio = None
            for ext in ("webm", "m4a", "mp3", "opus"):
                possible_path = os.path.join(TMP_DIR, f"{name}.{ext}")
                if os.path.exists(possible_path):
                    temp_audio = possible_path
                    break

            if not temp_audio:
                raise HTTPException(status_code=500, detail="Audio download failed")

            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss", str(start_sec),
                    "-i", temp_audio,
                    "-t", str(duration),
                    "-vn",
                    "-acodec", "libmp3lame",
                    output_mp3,
                ],
                check=True
            )

        else:
            raise HTTPException(status_code=400, detail="Provide YouTube URL or Upload File")

        # ==========================================================
        # Convert MP3 → WAV
        # ==========================================================
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", output_mp3,
                output_wav
            ],
            check=True
        )

    except subprocess.CalledProcessError:
        raise HTTPException(status_code=500, detail="FFmpeg or yt-dlp failed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "filename": name,
        "mp3": f"/storage/youtube/outputs/{name}.mp3",
        "wav": f"/storage/youtube/outputs/{name}.wav"
    }