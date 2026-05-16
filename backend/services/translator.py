from googletrans import Translator
import json
from pathlib import Path
from backend.config import settings

translator = Translator()

async def translate_segments(segments: list, job_id: str) -> dict:
    """
    Traduz segmentos de texto do inglês para português brasileiro.
    Mantém timestamps do original.
    """
    try:
        translated_segments = []

        for segment in segments:
            translated_text = translator.translate(segment["text"], src_language="en", dest_language="pt").text

            translated_segments.append({
                "id": segment["id"],
                "text_en": segment["text"],
                "text_pt": translated_text,
                "start": segment["start"],
                "end": segment["end"],
            })

        output_dir = Path(settings.output_dir) / job_id
        translated_path = str(output_dir / "segments_pt.json")
        with open(translated_path, "w", encoding="utf-8") as f:
            json.dump(translated_segments, f, ensure_ascii=False, indent=2)

        return {
            "success": True,
            "segments": translated_segments,
            "translated_path": translated_path,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }
