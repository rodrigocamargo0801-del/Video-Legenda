from elevenlabs.client import ElevenLabs
from pathlib import Path
import asyncio
from backend.config import settings

client = ElevenLabs(api_key=settings.elevenlabs_api_key)

async def synthesize_audio(segments: list, job_id: str) -> dict:
    """
    Gera áudio em português usando ElevenLabs para cada segmento.
    Retorna lista de caminhos de arquivo de áudio.
    """
    try:
        output_dir = Path(settings.output_dir) / job_id / "audio_segments"
        output_dir.mkdir(parents=True, exist_ok=True)

        audio_files = []

        for segment in segments:
            text_pt = segment["text_pt"]

            audio = client.generate(
                text=text_pt,
                voice=settings.elevenlabs_voice_id,
                model="eleven_monolingual_v1",
            )

            segment_path = str(output_dir / f"segment_{segment['id']:03d}.mp3")

            with open(segment_path, "wb") as f:
                for chunk in audio:
                    f.write(chunk)

            audio_files.append({
                "id": segment["id"],
                "path": segment_path,
                "start": segment["start"],
                "end": segment["end"],
                "duration": segment["end"] - segment["start"],
            })

            await asyncio.sleep(0.5)

        return {
            "success": True,
            "audio_files": audio_files,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }
