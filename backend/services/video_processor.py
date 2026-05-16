import ffmpeg
from pathlib import Path
import json
from backend.config import settings

async def generate_srt_subtitle(segments: list, job_id: str) -> dict:
    """
    Gera arquivo .srt de legendas em português a partir dos segmentos traduzidos.
    """
    try:
        output_dir = Path(settings.output_dir) / job_id
        srt_path = str(output_dir / "subtitle_pt.srt")

        with open(srt_path, "w", encoding="utf-8") as f:
            for i, segment in enumerate(segments, 1):
                start_time = _seconds_to_srt_time(segment["start"])
                end_time = _seconds_to_srt_time(segment["end"])
                text = segment["text_pt"]

                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{text}\n\n")

        return {
            "success": True,
            "srt_path": srt_path,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }

async def merge_audio_with_video(video_path: str, audio_files: list, segments: list, job_id: str) -> dict:
    """
    Cria arquivo de áudio combinado (concatenando todos os segmentos com ajuste de tempo).
    Depois substitui a faixa de áudio do vídeo original com o novo áudio.
    """
    try:
        output_dir = Path(settings.output_dir) / job_id
        combined_audio_path = str(output_dir / "audio_combined.wav")
        output_video_path = str(output_dir / "video_dubbed.mp4")

        concat_input = []
        filter_complex = ""
        audio_index = 0

        for audio_file in audio_files:
            segment = next(s for s in segments if s["id"] == audio_file["id"])
            duration = audio_file["duration"]
            original_duration = segment["end"] - segment["start"]

            speed = duration / original_duration if duration > 0 else 1.0
            speed = max(0.5, min(2.0, speed))

            concat_input.append(f"[{audio_index}:a]atempo={speed}[a{audio_index}]")
            audio_index += 1

        if concat_input:
            filter_complex = ";".join(concat_input) + f";{''.join([f'[a{i}]' for i in range(audio_index)])}concat=n={audio_index}:v=0:a=1[a]"

            cmd = ["ffmpeg", "-i", video_path]

            for audio_file in audio_files:
                cmd.extend(["-i", audio_file["path"]])

            if filter_complex:
                cmd.extend(["-filter_complex", filter_complex])

            cmd.extend([
                "-c:v", "copy",
                "-c:a", "aac",
                "-map", "0:v:0",
                "-map", "[a]",
                "-y",
                output_video_path,
            ])

            ffmpeg.run(output_video_path, cmd=cmd)
        else:
            import shutil
            shutil.copy(video_path, output_video_path)

        return {
            "success": True,
            "video_path": output_video_path,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }

def _seconds_to_srt_time(seconds: float) -> str:
    """Converte segundos para formato SRT (HH:MM:SS,mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
