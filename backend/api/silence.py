from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from pydub import AudioSegment
import os
import uuid

router = APIRouter(prefix="/api/silence", tags=["Silence"])

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
HISTORY_DIR = os.path.join(PROJECT_ROOT, "history")

os.makedirs(HISTORY_DIR, exist_ok=True)


@router.post("/add")
async def add_silence(
    file: UploadFile = File(...),
    silence_before: int = Form(0),
    silence_after: int = Form(0),
    filename: str = Form(...)
):

    if not filename.strip():
        raise HTTPException(status_code=400, detail="Filename required")

    # Save temp upload
    temp_path = os.path.join(HISTORY_DIR, f"temp_{uuid.uuid4().hex}.mp3")

    with open(temp_path, "wb") as f:
        f.write(await file.read())

    try:
        audio = AudioSegment.from_file(temp_path)
    except:
        raise HTTPException(status_code=400, detail="Invalid audio file")

    before = AudioSegment.silent(duration=silence_before * 1000)
    after = AudioSegment.silent(duration=silence_after * 1000)

    final_audio = before + audio + after

    base_name = filename.strip()

    mp3_name = f"{base_name}.mp3"
    wav_name = f"{base_name}.wav"

    mp3_path = os.path.join(HISTORY_DIR, mp3_name)
    wav_path = os.path.join(HISTORY_DIR, wav_name)

    # ✅ EXPORT BOTH FORMATS
    final_audio.export(mp3_path, format="mp3")
    final_audio.export(wav_path, format="wav")

    return JSONResponse({
        "filename": base_name,
        "mp3": f"/history/{mp3_name}",
        "wav": f"/history/{wav_name}"
    })
