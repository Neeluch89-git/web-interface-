# AI Voice Studio

An open-source ElevenLabs-style voice platform.

## Current Features

### 1. YouTube Audio Extraction
- Paste YouTube URL
- Select start & end time
- Generate audio
- Listen inside browser
- Download MP3 & WAV

## UI
- Left sidebar like ElevenLabs
- Home page with feature cards

## Tech Stack
- FastAPI
- yt-dlp
- FFmpeg
- HTML / CSS / JS

Upcoming:
- Voice Isolation
- Text to Speech
- Voice Cloning


### when i open new day need to fozzow this steps to run code 

conda activate py310
cd "web_interface\backend"
uvicorn app:app --reload
uvicorn app:app --reload --host 127.0.0.1 --port 8000


