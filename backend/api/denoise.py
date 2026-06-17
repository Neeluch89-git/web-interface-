from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pathlib import Path
import uuid
import soundfile as sf
import numpy as np
import torch
import asyncio
import subprocess

from df.enhance import enhance, init_df

router = APIRouter(prefix="/api/audio", tags=["Denoise"])

print("🔹 Loading DeepFilterNet model...")
model, state, _ = init_df()
print("✅ DeepFilterNet loaded")

BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE_DIR = BASE_DIR / "storage" / "denoise"
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


# -------------------- DENOISE FUNCTION --------------------

def denoise_sync(input_path: Path, output_wav: Path):
    audio, sr = sf.read(input_path)

    if audio.ndim == 2:
        audio = np.mean(audio, axis=1)

    audio_tensor = torch.from_numpy(audio).float().unsqueeze(0)

    with torch.no_grad():
        clean = enhance(model, state, audio_tensor)

    clean = clean.squeeze(0).cpu().numpy()

    sf.write(output_wav, clean, sr)


# -------------------- API ROUTE --------------------

@router.post("/denoise")
async def denoise_audio(
    file: UploadFile = File(...),
    filename: str = Form(None)
):

    name = filename.strip() if filename else uuid.uuid4().hex

    input_path = STORAGE_DIR / f"{name}_input.wav"
    output_wav = STORAGE_DIR / f"{name}.wav"
    output_mp3 = STORAGE_DIR / f"{name}.mp3"

    # save uploaded file
    with open(input_path, "wb") as f:
        f.write(await file.read())

    # run denoise
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, denoise_sync, input_path, output_wav)

    # convert to mp3
    subprocess.run([
        "ffmpeg",
        "-y",
        "-i", str(output_wav),
        str(output_mp3)
    ])

    # return result
    return JSONResponse({
        "filename": name,
        "wav": f"/storage/denoise/{name}.wav",
        "mp3": f"/storage/denoise/{name}.mp3"
    })