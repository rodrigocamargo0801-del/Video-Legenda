from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.sql import func
import uuid
from backend.database import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    youtube_url = Column(String, nullable=False)
    title = Column(String, nullable=True)
    status = Column(String, default="pending")  # pending | processing | done | error
    current_step = Column(String, default="")  # qual etapa está em andamento
    error_msg = Column(Text, nullable=True)
    video_path = Column(String, nullable=True)
    subtitle_path = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "youtube_url": self.youtube_url,
            "title": self.title,
            "status": self.status,
            "current_step": self.current_step,
            "error_msg": self.error_msg,
            "video_path": self.video_path,
            "subtitle_path": self.subtitle_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
