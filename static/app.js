// ==========================================================================
// TEMPUS - CLIENT SIDE LOGIC & TIMELINE ENGINE
// ==========================================================================

// Global state
let state = {
    usuario: "Alexandre",
    data: "",
    tarefas: []
};

// DOM Elements
const inputUser = document.getElementById("input-user");
const inputDate = document.getElementById("input-date");
const formAddTask = document.getElementById("form-add-task");
const taskTitle = document.getElementById("task-title");
const taskStart = document.getElementById("task-start");
const taskEnd = document.getElementById("task-end");
const tasksListContainer = document.getElementById("tasks-list");
const taskCountBadge = document.getElementById("task-count");
const timelineTrack = document.getElementById("timeline-track");
const btnAnalyze = document.getElementById("btn-analyze");
const btnAnalyzeSpinner = document.getElementById("analyze-spinner");
const emptyStateMsg = document.getElementById("empty-state-msg");
const errorBanner = document.getElementById("error-banner");
const errorTitle = document.getElementById("error-title");
const errorDesc = document.getElementById("error-desc");
const analysisReport = document.getElementById("analysis-report");

// Report Elements
const reportSummary = document.getElementById("report-summary");
const reportPositives = document.getElementById("report-positives");
const reportAttentions = document.getElementById("report-attentions");
const reportSuggestions = document.getElementById("report-suggestions");
const reportChatMessage = document.getElementById("report-chat-message");

// Mock Data Sets
const mockDataSets = {
    healthy: {
        usuario: "Alexandre",
        tarefas: [
            { titulo: "Alinhamento de Equipe", inicio: "09:00", fim: "10:00" },
            { titulo: "Foco no Artigo/TCC", inicio: "10:30", fim: "12:30" },
            { titulo: "Almoço & Descanso", inicio: "12:30", fim: "13:45" },
            { titulo: "Desenvolvimento Backend", inicio: "14:00", fim: "17:00" },
            { titulo: "Atividade Física", inicio: "18:35", fim: "19:45" }
        ]
    },
    conflict: {
        usuario: "Alexandre",
        tarefas: [
            { titulo: "Orientação de TCC", inicio: "14:00", fim: "15:30" },
            { titulo: "Reunião de Trabalho", inicio: "15:00", fim: "16:30" },
            { titulo: "Estudar para Prova", inicio: "16:00", fim: "17:30" },
            { titulo: "Treino Funcional", inicio: "18:00", fim: "19:15" }
        ]
    },
    burnout: {
        usuario: "Alexandre",
        tarefas: [
            { titulo: "Trabalho - Desenvolvimento", inicio: "08:00", fim: "12:00" },
            { titulo: "Reunião de Sprints", inicio: "12:00", fim: "13:00" },
            { titulo: "Trabalho - Deploy & Refatorar", inicio: "13:00", fim: "17:30" },
            { titulo: "Faculdade - Aulas Presenciais", inicio: "18:00", fim: "22:30" },
            { titulo: "Estudos de TCC Avançados", inicio: "22:30", fim: "23:55" }
        ]
    }
};

// Initialize Application
window.addEventListener("DOMContentLoaded", () => {
    // Set default date to today
    const today = new Date().toISOString().split("T")[0];
    inputDate.value = today;
    state.data = today;
    
    // Bind global inputs to state
    inputUser.addEventListener("input", (e) => {
        state.usuario = e.target.value;
    });
    inputDate.addEventListener("input", (e) => {
        state.data = e.target.value;
    });

    // Mock buttons handlers
    document.getElementById("btn-load-healthy").addEventListener("click", () => loadMockScenario("healthy"));
    document.getElementById("btn-load-conflict").addEventListener("click", () => loadMockScenario("conflict"));
    document.getElementById("btn-load-burnout").addEventListener("click", () => loadMockScenario("burnout"));

    // Add Task Form Handler
    formAddTask.addEventListener("submit", handleAddTask);

    // Analyze CTA Button Handler
    btnAnalyze.addEventListener("click", performAgendaAnalysis);

    updateUI();
});

// Load a predefined scenario
function loadMockScenario(type) {
    const scenario = mockDataSets[type];
    if (!scenario) return;

    inputUser.value = scenario.usuario;
    state.usuario = scenario.usuario;
    
    // Generate unique local IDs
    state.tarefas = scenario.tarefas.map(t => ({
        id: Date.now() + Math.random().toString(36).substr(2, 5),
        titulo: t.titulo,
        inicio: t.inicio,
        fim: t.fim
    }));

    hideReport();
    updateUI();
}

// Convert HH:MM time string to total minutes from midnight
function timeToMinutes(timeStr) {
    const [hours, minutes] = timeStr.split(":").map(Number);
    return hours * 60 + minutes;
}

// Helper to determine if two intervals overlap
function isOverlapping(t1, t2) {
    const start1 = timeToMinutes(t1.inicio);
    const end1 = timeToMinutes(t1.fim);
    const start2 = timeToMinutes(t2.inicio);
    const end2 = timeToMinutes(t2.fim);
    
    return start1 < end2 && start2 < end1;
}

// Process task list and mark local conflicts
function findLocalConflicts() {
    const conflicts = new Set();
    const len = state.tarefas.length;
    
    for (let i = 0; i < len; i++) {
        for (let j = i + 1; j < len; j++) {
            if (isOverlapping(state.tarefas[i], state.tarefas[j])) {
                conflicts.add(state.tarefas[i].id);
                conflicts.add(state.tarefas[j].id);
            }
        }
    }
    return conflicts;
}

// Form submit handler to add new tasks
function handleAddTask(e) {
    e.preventDefault();

    const titulo = taskTitle.value.trim();
    const inicio = taskStart.value;
    const fim = taskEnd.value;

    if (!titulo || !inicio || !fim) return;

    const startMins = timeToMinutes(inicio);
    const endMins = timeToMinutes(fim);

    if (endMins <= startMins) {
        alert("O horário de término deve ser posterior ao horário de início.");
        return;
    }

    // Add to state
    const newTask = {
        id: Date.now() + Math.random().toString(36).substr(2, 5),
        titulo,
        inicio,
        fim
    };

    state.tarefas.push(newTask);
    
    // Reset inputs
    taskTitle.value = "";
    taskStart.value = "";
    taskEnd.value = "";
    taskTitle.focus();

    hideReport();
    updateUI();
}

// Delete task from list
function deleteTask(id) {
    state.tarefas = state.tarefas.filter(t => t.id !== id);
    hideReport();
    updateUI();
}

// Reset report display
function hideReport() {
    analysisReport.style.display = "none";
    errorBanner.style.display = "none";
}

// Core rendering function
function updateUI() {
    // 1. Sort tasks chronologically
    state.tarefas.sort((a, b) => timeToMinutes(a.inicio) - timeToMinutes(b.inicio));
    
    // 2. Identify local conflicts
    const conflictIds = findLocalConflicts();

    // 3. Render list cards
    tasksListContainer.innerHTML = "";
    taskCountBadge.innerText = `${state.tarefas.length} ${state.tarefas.length === 1 ? 'tarefa' : 'tarefas'}`;

    if (state.tarefas.length === 0) {
        emptyStateMsg.style.display = "block";
        tasksListContainer.appendChild(emptyStateMsg);
        btnAnalyze.disabled = true;
    } else {
        emptyStateMsg.style.display = "none";
        btnAnalyze.disabled = false;

        state.tarefas.forEach(task => {
            const taskEl = document.createElement("div");
            taskEl.className = `task-item ${conflictIds.has(task.id) ? 'has-conflict' : ''}`;
            
            const hasConflictBadge = conflictIds.has(task.id) 
                ? `<span class="task-badge-conflict">Sobreposição</span>` 
                : "";

            taskEl.innerHTML = `
                <div class="task-item-info">
                    <span class="task-item-title">${escapeHTML(task.titulo)}</span>
                    <span class="task-item-time">
                        🕒 ${task.inicio} - ${task.fim}
                        ${hasConflictBadge}
                    </span>
                </div>
                <div class="task-actions">
                    <button type="button" class="btn btn-delete" onclick="deleteTask('${task.id}')" title="Excluir tarefa">
                        🗑️
                    </button>
                </div>
            `;
            tasksListContainer.appendChild(taskEl);
        });
    }

    // 4. Render timeline bar
    timelineTrack.innerHTML = "";
    state.tarefas.forEach(task => {
        const startMins = timeToMinutes(task.inicio);
        const endMins = timeToMinutes(task.fim);
        const duration = endMins - startMins;

        // Convert to percentage values
        const leftPercent = (startMins / 1440) * 100;
        const widthPercent = (duration / 1440) * 100;

        const block = document.createElement("div");
        block.className = `timeline-block ${conflictIds.has(task.id) ? 'block-conflict' : ''}`;
        block.style.left = `${leftPercent}%`;
        block.style.width = `${widthPercent}%`;
        block.innerText = task.titulo;
        block.title = `${task.titulo} (${task.inicio} - ${task.fim})`;

        timelineTrack.appendChild(block);
    });
}

// Simple HTML escaping helper for safety
function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
        tag => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            "'": '&#39;',
            '"': '&quot;'
        }[tag] || tag)
    );
}

// Send payload to backend for analysis
async function performAgendaAnalysis() {
    if (state.tarefas.length === 0) return;

    // Show loading spinner and disable button
    btnAnalyze.disabled = true;
    btnAnalyzeSpinner.style.display = "inline-block";
    hideReport();

    // Prepare payload
    const payload = {
        usuario: state.usuario.trim() || "Usuário",
        data: state.data || new Date().toISOString().split("T")[0],
        tarefas: state.tarefas.map(t => ({
            titulo: t.titulo,
            inicio: t.inicio,
            fim: t.fim
        }))
    };

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok) {
            // Render Report on Success
            renderAnalysisReport(data);
        } else {
            // Render structured validation error if returned in the required schema
            if (data && data.mensagem_chatgpt) {
                renderAnalysisReport(data);
            } else {
                showError("Erro na Solicitação", `Ocorreu um erro no servidor (Status: ${response.status}).`);
            }
        }
    } catch (err) {
        showError("Falha na Rede", "Não foi possível conectar ao microserviço. Certifique-se de que o servidor FastAPI está em execução.");
    } finally {
        btnAnalyze.disabled = false;
        btnAnalyzeSpinner.style.display = "none";
    }
}

// Display error banner
function showError(title, desc) {
    errorTitle.innerText = title;
    errorDesc.innerText = desc;
    errorBanner.style.display = "flex";
    errorBanner.scrollIntoView({ behavior: "smooth" });
}

// Render dynamic results report
function renderAnalysisReport(data) {
    // 1. Summary
    reportSummary.innerText = data.resumo || "Análise concluída.";

    // 2. Pontos Positivos
    reportPositives.innerHTML = "";
    if (data.pontos_positivos && data.pontos_positivos.length > 0) {
        data.pontos_positivos.forEach(p => {
            const li = document.createElement("li");
            li.innerText = p;
            reportPositives.appendChild(li);
        });
    } else {
        const li = document.createElement("li");
        li.innerText = "Nenhum ponto positivo destacado.";
        reportPositives.appendChild(li);
    }

    // 3. Pontos de Atenção
    reportAttentions.innerHTML = "";
    if (data.pontos_de_atencao && data.pontos_de_atencao.length > 0) {
        data.pontos_de_atencao.forEach(a => {
            const li = document.createElement("li");
            li.innerText = a;
            reportAttentions.appendChild(li);
        });
    } else {
        const li = document.createElement("li");
        li.innerText = "Nenhum alerta de atenção detectado.";
        reportAttentions.appendChild(li);
    }

    // 4. Sugestões
    reportSuggestions.innerHTML = "";
    if (data.sugestoes && data.sugestoes.length > 0) {
        data.sugestoes.forEach(s => {
            const li = document.createElement("li");
            li.innerText = s;
            reportSuggestions.appendChild(li);
        });
    } else {
        const li = document.createElement("li");
        li.innerText = "Nenhuma sugestão enviada.";
        reportSuggestions.appendChild(li);
    }

    // 5. ChatGPT conversational message
    reportChatMessage.innerText = data.mensagem_chatgpt || "Olá! Desculpe, não consegui gerar uma mensagem conversacional agora.";

    // Show panel
    analysisReport.style.display = "flex";
    
    // Smooth scroll into the report
    setTimeout(() => {
        analysisReport.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 100);
}
