from sqlalchemy.orm import Session
from backend.models import Job
from backend.services import downloader, transcriber, translator, synthesizer, video_processor
import asyncio

async def run_conversion_pipeline(job: Job, db: Session) -> None:
    """
    Orquestra todo o pipeline de conversão de vídeo.
    Atualiza o status do job em cada etapa.
    """
    try:
        job_id = job.id

        job.status = "processing"
        job.current_step = "downloading"
        db.commit()

        download_result = await downloader.download_youtube_video(job.youtube_url, job_id)
        if not download_result["success"]:
            raise Exception(f"Erro ao baixar vídeo: {download_result.get('error')}")

        video_path = download_result["video_path"]
        job.title = download_result["title"]
        job.current_step = "extracting_audio"
        db.commit()

        audio_result = await downloader.extract_audio(video_path, job_id)
        if not audio_result["success"]:
            raise Exception(f"Erro ao extrair áudio: {audio_result.get('error')}")

        audio_path = audio_result["audio_path"]
        job.current_step = "transcribing"
        db.commit()

        transcribe_result = await transcriber.transcribe_audio(audio_path, job_id)
        if not transcribe_result["success"]:
            raise Exception(f"Erro ao transcrever: {transcribe_result.get('error')}")

        segments = transcribe_result["segments"]
        job.current_step = "translating"
        db.commit()

        translate_result = await translator.translate_segments(segments, job_id)
        if not translate_result["success"]:
            raise Exception(f"Erro ao traduzir: {translate_result.get('error')}")

        translated_segments = translate_result["segments"]
        job.current_step = "synthesizing"
        db.commit()

        synthesize_result = await synthesizer.synthesize_audio(translated_segments, job_id)
        if not synthesize_result["success"]:
            raise Exception(f"Erro ao sintetizar áudio: {synthesize_result.get('error')}")

        audio_files = synthesize_result["audio_files"]
        job.current_step = "generating_subtitles"
        db.commit()

        srt_result = await video_processor.generate_srt_subtitle(translated_segments, job_id)
        if not srt_result["success"]:
            raise Exception(f"Erro ao gerar legendas: {srt_result.get('error')}")

        subtitle_path = srt_result["srt_path"]
        job.current_step = "merging_audio"
        db.commit()

        merge_result = await video_processor.merge_audio_with_video(video_path, audio_files, translated_segments, job_id)
        if not merge_result["success"]:
            raise Exception(f"Erro ao mesclar áudio: {merge_result.get('error')}")

        output_video_path = merge_result["video_path"]

        job.status = "done"
        job.current_step = "completed"
        job.video_path = output_video_path
        job.subtitle_path = subtitle_path
        db.commit()

    except Exception as e:
        job.status = "error"
        job.error_msg = str(e)
        job.current_step = "failed"
        db.commit()
