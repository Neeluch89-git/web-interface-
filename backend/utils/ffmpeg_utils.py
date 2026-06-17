import subprocess
import os

def trim_and_convert(input_audio, start, end, file_id):
    # Temporary output
    wav_out = f"storage/temp/{file_id}.wav"
    mp3_out = f"storage/temp/{file_id}.mp3"

    # Trim WAV within timeframe
    subprocess.run([
        "ffmpeg", "-y",
        "-i", input_audio,
        "-ss", start,
        "-to", end,
        wav_out
    ], check=True)

    # Convert to MP3
    subprocess.run([
        "ffmpeg", "-y",
        "-i", wav_out,
        mp3_out
    ], check=True)

    return mp3_out, wav_out
