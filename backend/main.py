from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pathlib import Path
import asyncio

from backend.database import engine, Base, get_db
from backend.models import Job
from backend.services.pipeline import run_conversion_pipeline
from backend.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="VideoLegenda")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
async def root():
    return FileResponse("frontend/index.html")

@app.post("/api/convert")
async def convert_video(
    youtube_url: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    job = Job(youtube_url=youtube_url)
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(run_conversion_pipeline, job, db)

    return {
        "job_id": job.id,
        "status": "pending",
        "message": "Conversão iniciada"
    }

@app.get("/api/status/{job_id}")
async def get_status(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")

    return job.to_dict()

@app.get("/api/download/video/{job_id}")
async def download_video(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or not job.video_path:
        raise HTTPException(status_code=404, detail="Vídeo não encontrado")

    return FileResponse(
        job.video_path,
        media_type="video/mp4",
        filename=f"{job.title or 'video'}_dubbed.mp4"
    )

@app.get("/api/download/subtitle/{job_id}")
async def download_subtitle(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job or not job.subtitle_path:
        raise HTTPException(status_code=404, detail="Legenda não encontrada")

    return FileResponse(
        job.subtitle_path,
        media_type="text/plain",
        filename=f"{job.title or 'subtitle'}_pt.srt"
    )

@app.get("/api/history")
async def get_history(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    return [job.to_dict() for job in jobs]

@app.delete("/api/job/{job_id}")
async def delete_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")

    import shutil
    job_dir = Path(settings.output_dir) / job_id
    if job_dir.exists():
        shutil.rmtree(job_dir)

    db.delete(job)
    db.commit()

    return {"message": "Job deletado com sucesso"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
