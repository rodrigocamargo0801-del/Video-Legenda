# VideoLegenda

## Visão Geral

**VideoLegenda** é uma aplicação web que automatiza a dublagem de vídeos do YouTube do inglês para o português. A ferramenta combina transcrição com Whisper, tradução com Google Translate, síntese de voz com ElevenLabs e remuxagem com FFmpeg para entrega de um vídeo dublado + legenda em português.

## Stack

- **Backend**: Python 3.11 + FastAPI
- **Frontend**: HTML/CSS/JavaScript vanilla
- **Banco de Dados**: SQLite + SQLAlchemy
- **Processamento de Áudio/Vídeo**: FFmpeg
- **APIs Externas**: 
  - OpenAI Whisper (transcrição)
  - Google Translate (tradução)
  - ElevenLabs (síntese de voz)
  - yt-dlp (download do YouTube)

## Estrutura do Projeto

```
videolegenda/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── .env.example
├── backend/
│   ├── main.py               # FastAPI app
│   ├── config.py             # Configuração de variáveis de ambiente
│   ├── database.py           # Sessão SQLAlchemy
│   ├── models.py             # Modelo de Job (conversões)
│   └── services/
│       ├── downloader.py     # yt-dlp
│       ├── transcriber.py    # Whisper
│       ├── translator.py     # Google Translate
│       ├── synthesizer.py    # ElevenLabs
│       ├── video_processor.py # FFmpeg
│       └── pipeline.py       # Orquestrador
└── frontend/
    ├── index.html
    ├── style.css
    └── app.js
```

## Configuração de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```
ELEVENLABS_API_KEY=your_api_key_here
ELEVENLABS_VOICE_ID=your_voice_id_here
OPENAI_API_KEY=your_openai_key_here
OUTPUT_DIR=./output
MAX_VIDEO_DURATION=1800
DATABASE_URL=sqlite:///./videolegenda.db
```

## Instalação e Execução

### Pré-requisitos
- Python 3.11+
- FFmpeg instalado e no PATH
- pip ou poetry

### Setup

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar servidor de desenvolvimento
uvicorn backend.main:app --reload

# Acessar em http://localhost:8000
```

## Fluxo de Trabalho

1. Usuário cola URL do YouTube no frontend
2. Backend cria job e inicia pipeline assíncrono
3. **Downloader**: baixa vídeo e extrai áudio WAV
4. **Transcriber**: Whisper transcreve áudio EN → texto com timestamps
5. **Translator**: traduz segmentos para PT-BR
6. **Synthesizer**: ElevenLabs gera áudio PT para cada segmento
7. **Video Processor**: sincroniza áudio (FFmpeg atempo), gera .srt
8. Frontend faz polling de status
9. Usuário baixa vídeo dublado + legenda

## API Endpoints

- `POST /api/convert` → Criar job
- `GET /api/status/{job_id}` → Status do job
- `GET /api/download/video/{job_id}` → Download vídeo
- `GET /api/download/subtitle/{job_id}` → Download legenda
- `GET /api/history` → Histórico de jobs
- `DELETE /api/job/{job_id}` → Deletar job

## Notas Importantes

- **Sincronização de áudio**: O FFmpeg usa `atempo` para ajustar a velocidade do áudio dublado ao tempo original. Há limites (0.5x–2x).
- **Custo ElevenLabs**: Cobrado por caractere traduzido. Vídeos longos aumentam custo.
- **Whisper local vs API**: O modelo local é mais lento em CPU; considere usar a API para produção.
- **ToS YouTube**: yt-dlp pode violar termos de serviço. Uso pessoal/educacional apenas.

## Desenvolvimento

Cada serviço é independente e testável isoladamente. O `pipeline.py` orquestra a sequência.

Arquivos críticos:
- `backend/models.py` — Modelo de job
- `backend/services/pipeline.py` — Orquestração
- `backend/main.py` — Rotas FastAPI
- `frontend/app.js` — Polling e UI
