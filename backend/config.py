import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Settings:
    elevenlabs_api_key: str = os.getenv("ELEVENLABS_API_KEY", "")
    elevenlabs_voice_id: str = os.getenv("ELEVENLABS_VOICE_ID", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    output_dir: str = os.getenv("OUTPUT_DIR", "./output")
    max_video_duration: int = int(os.getenv("MAX_VIDEO_DURATION", "1800"))
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./videolegenda.db")
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:8000")

    def __init__(self):
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)

settings = Settings()
