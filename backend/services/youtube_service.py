import subprocess
import io
import yt_dlp
import os
import uuid

# ----------------------------------------
# YouTube Extraction (Existing)
# ----------------------------------------

def extract_audio_bytes(url, start_time, end_time):
    """
    Download audio in memory and trim using FFmpeg in-memory
    Returns: mp3_bytes, wav_bytes
    """

    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": True,
        "noplaylist": True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        audio_url = info['url']

    # WAV generation
    wav_proc = subprocess.Popen([
        "ffmpeg", "-i", audio_url,
        "-ss", start_time,
        "-to", end_time,
        "-f", "wav", "pipe:1"
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    wav_bytes, _ = wav_proc.communicate()

    # MP3 generation
    mp3_proc = subprocess.Popen([
        "ffmpeg",
        "-f", "wav",
        "-i", "pipe:0",
        "-f", "mp3",
        "pipe:1"
    ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    mp3_bytes, _ = mp3_proc.communicate(input=wav_bytes)

    return mp3_bytes, wav_bytes


# ----------------------------------------
# Local File Extraction (NEW)
# ----------------------------------------

def extract_audio_from_local(file_path, start_time, end_time):
    """
    Extract audio from local video/audio file
    Returns: mp3_bytes, wav_bytes
    """

    # WAV
    wav_proc = subprocess.Popen([
        "ffmpeg", "-i", file_path,
        "-ss", start_time,
        "-to", end_time,
        "-f", "wav", "pipe:1"
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    wav_bytes, _ = wav_proc.communicate()

    # MP3
    mp3_proc = subprocess.Popen([
        "ffmpeg",
        "-f", "wav",
        "-i", "pipe:0",
        "-f", "mp3",
        "pipe:1"
    ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    mp3_bytes, _ = mp3_proc.communicate(input=wav_bytes)

    return mp3_bytes, wav_bytes