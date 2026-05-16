import whisper
import json
from pathlib import Path
from backend.config import settings

async def transcribe_audio(audio_path: str, job_id: str) -> dict:
    """
    Transcreve áudio em inglês para texto usando Whisper.
    Retorna lista de segmentos com texto, início e fim em segundos.
    """
    try:
        model = whisper.load_model("base")
        result = model.transcribe(audio_path, language="en")

        segments = []
        for segment in result["segments"]:
            segments.append({
                "id": segment["id"],
                "text": segment["text"].strip(),
                "start": segment["start"],
                "end": segment["end"],
            })

        output_dir = Path(settings.output_dir) / job_id
        segments_path = str(output_dir / "segments_en.json")
        with open(segments_path, "w", encoding="utf-8") as f:
            json.dump(segments, f, ensure_ascii=False, indent=2)

        return {
            "success": True,
            "segments": segments,
            "segments_path": segments_path,
            "full_text": result["text"],
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }
