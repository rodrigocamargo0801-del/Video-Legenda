import yt_dlp
import os
from pathlib import Path
from backend.config import settings

async def download_youtube_video(url: str, job_id: str) -> dict:
    """
    Baixa vídeo do YouTube usando yt-dlp.
    Retorna caminho do vídeo e título.
    """
    output_dir = Path(settings.output_dir) / job_id
    output_dir.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "format": "best[ext=mp4]",
        "outtmpl": str(output_dir / "video.%(ext)s"),
        "quiet": False,
        "no_warnings": False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_path = str(output_dir / "video.mp4")
            title = info.get("title", "Unknown")

            return {
                "success": True,
                "video_path": video_path,
                "title": title,
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }

async def extract_audio(video_path: str, job_id: str) -> dict:
    """
    Extrai áudio do vídeo como WAV usando FFmpeg.
    """
    try:
        import ffmpeg

        output_dir = Path(settings.output_dir) / job_id
        audio_path = str(output_dir / "audio.wav")

        ffmpeg.input(video_path).audio.output(audio_path, acodec="pcm_s16le", ar="16000").run(quiet=True, overwrite_output=True)

        return {
            "success": True,
            "audio_path": audio_path,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }
