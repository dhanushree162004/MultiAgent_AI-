const API_BASE = 'http://localhost:8000';
let currentSession = null;
let pollInterval = null;

const taskInput = document.getElementById('task-input');
const submitBtn = document.getElementById('submit-task');
const timelineList = document.getElementById('timeline-list');
const agentCards = document.getElementById('agent-cards-container');
const resultPanel = document.getElementById('result-panel');
const planPanel = document.getElementById('plan-panel');
const findingsPanel = document.getElementById('findings-panel');
const planSteps = document.getElementById('plan-steps');
const finalAnswer = document.getElementById('final-answer-content');
const researchBox = document.getElementById('research-content');
const retrievalBox = document.getElementById('retrieval-content');
const downloadBtn = document.getElementById('download-report');

function updateTimeline(traces) {
    if (!traces) return;
    timelineList.innerHTML = '';
    traces.slice().reverse().forEach(t => {
        const item = document.createElement('div');
        item.className = 'timeline-item';
        item.innerHTML = `<span class="time">${t.time || 'NOW'}</span> <span class="event">${t.event}</span>`;
        timelineList.appendChild(item);
    });
}

function updatePlan(plan) {
    if (!plan || plan.length === 0) return;
    planPanel.classList.remove('hidden');
    planSteps.innerHTML = '';
    plan.forEach((step, idx) => {
        const card = document.createElement('div');
        card.className = 'step-card';
        card.innerHTML = `<strong>Phase ${idx + 1}</strong><br>${step}`;
        planSteps.appendChild(card);
    });
}

function updateFindings(research, retrieval) {
    if ((research && research.length > 0) || (retrieval && retrieval.length > 0)) {
        findingsPanel.classList.remove('hidden');
        if (researchBox) researchBox.innerText = research.join('\n\n') || 'Scanning...';
        if (retrievalBox) retrievalBox.innerText = retrieval.join('\n\n') || 'Searching internal docs...';
    }
}

function updateMetrics(state) {
    document.getElementById('metric-tokens').innerText = state.total_tokens || 0;
    document.getElementById('metric-latency').innerText = `${state.latency_ms || 0}s`;
    document.getElementById('metric-cost').innerText = state.estimated_cost === 0 ? '$0.00 (Local)' : `$${(state.estimated_cost || 0).toFixed(4)}`;
    document.getElementById('metric-confidence').innerText = `${((state.confidence_score || 0) * 100).toFixed(0)}%`;
}

function updateAgentCards(agentStatus) {
    const agents = ['Supervisor', 'Planner', 'Research', 'Retrieval', 'Execution', 'Critic', 'Memory'];
    agentCards.innerHTML = '';
    agents.forEach(a => {
        const status = agentStatus ? agentStatus[a.toLowerCase()] : 'idle';
        const card = document.createElement('div');
        card.className = `agent-card ${status}`;
        
        let statusText = status.toUpperCase();
        if (status === 'complete') statusText = '✓ COMPLETE';
        if (status === 'working') statusText = 'WORKING...';
        
        card.style.opacity = status === 'idle' ? '0.4' : '1';
        if (status === 'working') card.style.boxShadow = '0 0 15px var(--accent)';

        card.innerHTML = `<span class="name">${a}</span><span class="status">${statusText}</span>`;
        agentCards.appendChild(card);
    });
}

async function startWorkflow() {
    const task = taskInput.value.trim();
    if (!task) return;

    // Check if we are in APPROVE mode
    if (submitBtn.innerText === 'Approve Mission') {
        try {
            submitBtn.innerText = 'Mission Authorized ✓';
            submitBtn.disabled = true;
            await fetch(`${API_BASE}/task/approve/${currentSession}`, { method: 'POST' });
            return;
        } catch (err) {
            console.error(err);
            submitBtn.disabled = false;
            submitBtn.innerText = 'Approve Mission';
            return;
        }
    }

    // UI Reset
    timelineList.innerHTML = '';
    resultPanel.classList.add('hidden');
    planPanel.classList.add('hidden');
    findingsPanel.classList.add('hidden');
    submitBtn.innerText = 'Initializing Cluster...';
    submitBtn.disabled = true;
    document.getElementById('display-task').innerText = task;
    document.getElementById('task-status-badge').innerText = 'RUNNING';
    document.getElementById('task-status-badge').style.background = '#3b82f6';

    try {
        const response = await fetch(`${API_BASE}/task/submit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: 'aegis_user', task: task })
        });
        
        const data = await response.json();
        currentSession = data.session_id;
        pollInterval = setInterval(pollAegisStatus, 1500);
    } catch (err) {
        console.error(err);
        submitBtn.disabled = false;
        submitBtn.innerText = 'Launch Workflow';
    }
}

async function pollAegisStatus() {
    if (!currentSession) return;

    try {
        const response = await fetch(`${API_BASE}/task/status/${currentSession}`);
        const state = await response.json();

        updateTimeline(state.traces);
        updatePlan(state.plan);
        updateFindings(state.research_results, state.retrieved_docs);
        updateMetrics(state);
        updateAgentCards(state.agent_status);

        // Update status badge
        const badge = document.getElementById('task-status-badge');
        if (state.is_complete) {
            if (state.confidence_score < 0.6) {
                badge.innerText = 'PARTIAL SUCCESS: CONSTRAINT VIOLATION';
                badge.style.background = '#f59e0b'; // Gold themed
            } else {
                badge.innerText = 'SUCCESS';
                badge.style.background = '#22c55e';
            }
            
            // Show Final Result
            resultPanel.classList.remove('hidden');
            finalAnswer.innerHTML = state.final_answer ? marked.parse(state.final_answer) : 'Analysis complete.';
            
            // Enable Download only on completion
            downloadBtn.disabled = false;
            downloadBtn.style.opacity = '1';
            
            clearInterval(pollInterval);
            submitBtn.disabled = false;
            submitBtn.innerText = 'Launch Workflow';
        } else if (state.need_human_approval) {
            badge.innerText = 'AGENT ALERT: WAITING FOR APPROVAL';
            badge.style.background = '#ef4444';
            submitBtn.disabled = false;
            submitBtn.innerText = 'Approve Mission';
        } else {
            badge.innerText = 'MISSION IN PROGRESS...';
            badge.style.background = '#3b82f6';
            downloadBtn.disabled = true;
            downloadBtn.style.opacity = '0.5';
        }
    } catch (err) {
        console.error("Polling error:", err);
    }
}

downloadBtn.addEventListener('click', () => {
    if (currentSession) {
        window.location.href = `${API_BASE}/task/report/${currentSession}`;
    }
});

submitBtn.addEventListener('click', startWorkflow);
taskInput.addEventListener('keypress', (e) => { if (e.key === 'Enter') startWorkflow(); });
