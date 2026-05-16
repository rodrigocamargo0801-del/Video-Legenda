const API_BASE = "/api";
let currentJobId = null;
let pollingInterval = null;

const elements = {
    youtubeUrl: document.getElementById("youtube-url"),
    convertBtn: document.getElementById("convert-btn"),
    errorMessage: document.getElementById("error-message"),
    converterSection: document.getElementById("converter"),
    progressSection: document.getElementById("progress-section"),
    downloadSection: document.getElementById("download-section"),
    historySection: document.getElementById("history-section"),
    jobIdDisplay: document.getElementById("job-id-display"),
    statusText: document.getElementById("status-text"),
    progressFill: document.getElementById("progress-fill"),
    currentStep: document.getElementById("current-step"),
    downloadVideoBtn: document.getElementById("download-video-btn"),
    downloadSubtitleBtn: document.getElementById("download-subtitle-btn"),
    historyList: document.getElementById("history-list"),
};

elements.convertBtn.addEventListener("click", handleConvert);
elements.downloadVideoBtn.addEventListener("click", handleDownloadVideo);
elements.downloadSubtitleBtn.addEventListener("click", handleDownloadSubtitle);

async function handleConvert() {
    const url = elements.youtubeUrl.value.trim();

    if (!url) {
        showError("Por favor, cole uma URL válida do YouTube.");
        return;
    }

    if (!url.includes("youtube.com") && !url.includes("youtu.be")) {
        showError("A URL deve ser do YouTube.");
        return;
    }

    elements.convertBtn.disabled = true;
    hideError();

    try {
        const params = new URLSearchParams({ youtube_url: url });
        const response = await fetch(`${API_BASE}/convert?${params}`, { method: "POST" });

        if (!response.ok) {
            throw new Error("Erro ao iniciar conversão");
        }

        const data = await response.json();
        currentJobId = data.job_id;

        showProgress();
        pollStatus();
    } catch (error) {
        showError(`Erro: ${error.message}`);
        elements.convertBtn.disabled = false;
    }
}

function showProgress() {
    elements.converterSection.style.display = "none";
    elements.progressSection.style.display = "block";
    elements.downloadSection.style.display = "none";
    elements.jobIdDisplay.textContent = currentJobId;
}

function pollStatus() {
    if (pollingInterval) clearInterval(pollingInterval);

    pollingInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE}/status/${currentJobId}`);

            if (!response.ok) {
                throw new Error("Erro ao buscar status");
            }

            const job = await response.json();
            updateProgress(job);

            if (job.status === "done" || job.status === "error") {
                clearInterval(pollingInterval);

                if (job.status === "done") {
                    showDownload();
                } else {
                    showError(`Erro na conversão: ${job.error_msg}`);
                    resetUI();
                }
            }
        } catch (error) {
            console.error("Erro ao polling status:", error);
        }
    }, 3000);
}

function updateProgress(job) {
    const steps = ["downloading", "extracting_audio", "transcribing", "translating", "synthesizing", "generating_subtitles", "merging_audio", "completed"];
    const stepIndex = Math.max(0, steps.indexOf(job.current_step));
    const progress = ((stepIndex + 1) / steps.length) * 100;

    elements.progressFill.style.width = progress + "%";

    const stepLabels = {
        downloading: "Baixando vídeo do YouTube...",
        extracting_audio: "Extraindo áudio...",
        transcribing: "Transcrevendo para inglês...",
        translating: "Traduzindo para português...",
        synthesizing: "Gerando áudio em português...",
        generating_subtitles: "Gerando legendas...",
        merging_audio: "Mesclando áudio com vídeo...",
        completed: "Concluído!",
    };

    elements.currentStep.textContent = stepLabels[job.current_step] || job.current_step;
    elements.statusText.textContent = `Status: ${job.status.toUpperCase()}`;
}

function showDownload() {
    elements.progressSection.style.display = "none";
    elements.downloadSection.style.display = "block";
    elements.statusText.textContent = "Status: CONCLUÍDO";
    loadHistory();
}

function resetUI() {
    elements.converterSection.style.display = "block";
    elements.progressSection.style.display = "none";
    elements.downloadSection.style.display = "none";
    elements.convertBtn.disabled = false;
    elements.youtubeUrl.value = "";
    currentJobId = null;
    if (pollingInterval) clearInterval(pollingInterval);
}

async function handleDownloadVideo() {
    if (!currentJobId) return;
    window.location.href = `${API_BASE}/download/video/${currentJobId}`;
}

async function handleDownloadSubtitle() {
    if (!currentJobId) return;
    window.location.href = `${API_BASE}/download/subtitle/${currentJobId}`;
}

function showError(message) {
    elements.errorMessage.textContent = message;
    elements.errorMessage.style.display = "block";
}

function hideError() {
    elements.errorMessage.style.display = "none";
}

async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);

        if (!response.ok) {
            throw new Error("Erro ao carregar histórico");
        }

        const jobs = await response.json();

        if (jobs.length === 0) {
            elements.historyList.innerHTML = "<p>Nenhuma conversão realizada ainda.</p>";
            return;
        }

        elements.historyList.innerHTML = jobs.map(job => `
            <div class="history-item">
                <div class="history-info">
                    <div class="history-title">${escapeHtml(job.title || "Sem título")}</div>
                    <div class="history-meta">
                        <strong>ID:</strong> ${job.id.substring(0, 8)}... |
                        <strong>Data:</strong> ${formatDate(job.created_at)}
                    </div>
                </div>
                <span class="history-status status-${job.status}">${job.status.toUpperCase()}</span>
                ${job.status === "done" ? `
                    <div class="history-actions">
                        <button class="btn btn-success" onclick="downloadJobVideo('${job.id}')">📥 Vídeo</button>
                        <button class="btn btn-success" onclick="downloadJobSubtitle('${job.id}')">📥 Legenda</button>
                    </div>
                ` : ""}
                ${job.status === "done" ? `
                    <button class="btn btn-danger" onclick="deleteJob('${job.id}')">🗑️ Deletar</button>
                ` : ""}
            </div>
        `).join("");
    } catch (error) {
        console.error("Erro ao carregar histórico:", error);
    }
}

function downloadJobVideo(jobId) {
    window.location.href = `${API_BASE}/download/video/${jobId}`;
}

function downloadJobSubtitle(jobId) {
    window.location.href = `${API_BASE}/download/subtitle/${jobId}`;
}

async function deleteJob(jobId) {
    if (!confirm("Tem certeza que deseja deletar este job?")) return;

    try {
        const response = await fetch(`${API_BASE}/job/${jobId}`, { method: "DELETE" });

        if (!response.ok) {
            throw new Error("Erro ao deletar job");
        }

        loadHistory();
    } catch (error) {
        showError(`Erro ao deletar: ${error.message}`);
    }
}

function formatDate(isoString) {
    if (!isoString) return "N/A";
    const date = new Date(isoString);
    return date.toLocaleString("pt-BR");
}

function escapeHtml(text) {
    const map = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;",
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

loadHistory();
