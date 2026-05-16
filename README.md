# VideoLegenda 🎬

Converta vídeos do YouTube do inglês para português automaticamente com dublagem e legendas.

## Características

- ✅ Baixa vídeos do YouTube automaticamente
- ✅ Transcreve áudio em inglês com Whisper
- ✅ Traduz para português com Google Translate
- ✅ Sintetiza voz em português com ElevenLabs
- ✅ Gera legendas em `.srt`
- ✅ Sincroniza áudio com vídeo original
- ✅ Histórico de conversões

## Pré-requisitos

- Python 3.11+
- FFmpeg instalado e no PATH
- Chave de API ElevenLabs
- Chave de API OpenAI (opcional, para Whisper)

## Instalação

### 1. Clonar o repositório

```bash
git clone <seu-repo>
cd videolegenda
```

### 2. Criar ambiente virtual

```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente

Copie `.env.example` para `.env` e adicione suas chaves de API:

```bash
cp .env.example .env
```

Edite o arquivo `.env`:

```
ELEVENLABS_API_KEY=your_key_here
ELEVENLABS_VOICE_ID=your_voice_id
OPENAI_API_KEY=your_openai_key
OUTPUT_DIR=./output
MAX_VIDEO_DURATION=1800
```

### 5. Instalar FFmpeg

**Windows (Chocolatey):**
```bash
choco install ffmpeg
```

**macOS (Homebrew):**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install ffmpeg
```

## Uso

### Iniciar o servidor

```bash
uvicorn backend.main:app --reload
```

O app estará disponível em `http://localhost:8000`

### Interface Web

1. Abra `http://localhost:8000`
2. Cole a URL do vídeo do YouTube
3. Clique em "Dublar Vídeo"
4. Aguarde o processamento (pode levar alguns minutos)
5. Baixe o vídeo dublado e legendas

## API Endpoints

- `POST /api/convert?youtube_url=<url>` — Inicia conversão
- `GET /api/status/{job_id}` — Status de um job
- `GET /api/download/video/{job_id}` — Baixa vídeo
- `GET /api/download/subtitle/{job_id}` — Baixa legenda
- `GET /api/history` — Lista histórico
- `DELETE /api/job/{job_id}` — Deleta job

## Arquitetura

```
videolegenda/
├── backend/
│   ├── main.py               # FastAPI app
│   ├── models.py             # Modelos de banco
│   ├── database.py           # Sessão SQLAlchemy
│   ├── config.py             # Configuração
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

## Fluxo de Conversão

1. **Download** → yt-dlp baixa vídeo do YouTube
2. **Extração de áudio** → FFmpeg extrai áudio como WAV
3. **Transcrição** → Whisper transcreve em inglês com timestamps
4. **Tradução** → Google Translate traduz para português
5. **Síntese de voz** → ElevenLabs gera áudio em português
6. **Legendas** → Gera arquivo `.srt` com legendas PT
7. **Remuxagem** → FFmpeg sincroniza novo áudio com vídeo original

## Limitações

- **Direitos autorais**: Respeite os direitos do YouTube (uso pessoal/educacional)
- **Custo ElevenLabs**: Cobrado por caractere traduzido
- **Duração máxima**: 30 minutos (configurável)
- **Sincronização**: Limitada ao range 0.5x–2x do FFmpeg atempo

## Troubleshooting

### FFmpeg não encontrado
```bash
# Verifique a instalação
ffmpeg -version

# Se não estiver no PATH, adicione manualmente
```

### Erro de chave de API
```
Certifique-se que as variáveis de ambiente estão corretas no .env
```

### Vídeo muito longo
Reduza `MAX_VIDEO_DURATION` no `.env` ou use um vídeo mais curto para testes.

## Desenvolvimento

Cada serviço é independente. Para testar isoladamente:

```python
from backend.services import downloader
result = await downloader.download_youtube_video(url, job_id)
```

## Licença

MIT License

## Autor

Rodrigo Camargo
