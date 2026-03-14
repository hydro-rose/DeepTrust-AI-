const files = { img: null, vid: null, aud: null };
const API_BASE = "http://127.0.0.1:8000";
const USER_EMAIL = "demo_investigator@deeptrust.ai";

function fileChosen(type, input) {
    if (!input.files[0]) return;
    files[type] = input.files[0];
    const nameEl = document.getElementById(type + 'Name');
    nameEl.textContent = '✓ ' + input.files[0].name;
    nameEl.style.display = 'block';
    document.getElementById(type + 'Card').classList.add('has-file');
}

async function runAnalysis() {
    const hasFile = files.img || files.vid || files.aud;
    if (!hasFile) {
        alert('Please upload at least one media file first.');
        return;
    }

    const analyzeBtn = document.getElementById('analyzeBtn');
    analyzeBtn.disabled = true;
    analyzeBtn.style.opacity = '0.5';

    document.getElementById('progressSection').classList.add('active');
    document.getElementById('resultsSection').classList.remove('active');

    const mediaList = [
        files.img && { type: 'image', label: 'image', file: files.img },
        files.vid && { type: 'video', label: 'video', file: files.vid },
        files.aud && { type: 'audio', label: 'audio', file: files.aud }
    ].filter(Boolean);

    const steps = [
        'Initializing secure investigation pipeline…',
        ...mediaList.map(m => `Analyzing ${m.label} provenance & signals…`),
        'Generating authenticity report…'
    ];

    document.getElementById('progressSteps').innerHTML = steps.map((s, i) => `
        <div class="step-item" id="step${i}">
            <div class="step-dot"></div>
            <span>${s}</span>
        </div>
    `).join('');

    const advanceStep = (i) => {
        document.getElementById('progressStatus').textContent = steps[i];
        document.getElementById(`step${i}`).classList.add('active');
        if (i > 0) document.getElementById(`step${i - 1}`).classList.replace('active', 'done');
        document.getElementById('progressFill').style.width = Math.round((i + 1) / steps.length * 100) + '%';
    };

    advanceStep(0);
    await sleep(600);

    const allReports = [];
    let stepIdx = 1;

    try {
        for (const media of mediaList) {
            advanceStep(stepIdx);
            
            const formData = new FormData();
            formData.append('media_type', media.type);
            formData.append('file', media.file);
            formData.append('user_email', USER_EMAIL);

            const response = await fetch(`${API_BASE}/analyze`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Analysis failed');
            }

            const data = await response.json();
            allReports.push({ ...data, type: media.type });
            stepIdx++;
        }

        advanceStep(stepIdx);
        await sleep(500);

        document.getElementById(`step${steps.length - 1}`).classList.replace('active', 'done');
        document.getElementById('progressFill').style.width = '100%';
        await sleep(400);
        
        document.getElementById('progressSection').classList.remove('active');
        displayReports(allReports);

    } catch (err) {
        document.getElementById('progressSection').classList.remove('active');
        console.error('DeepTrust Investigation Error:', err);
        alert('Investigation Failed: ' + err.message);
    } finally {
        analyzeBtn.disabled = false;
        analyzeBtn.style.opacity = '1';
    }
}

function displayReports(reports) {
    const section = document.getElementById('resultsSection');
    section.classList.add('active');

    // Display Signal Cards
    const grid = document.getElementById('resultsGrid');
    const icons = { image: '🖼️', video: '🎬', audio: '🎙️' };
    
    grid.innerHTML = reports.map((r, i) => `
        <div class="result-card" style="animation-delay:${i * 0.1}s">
            <div class="rc-header">
                <div class="rc-type">${icons[r.type]} ${r.type.toUpperCase()}</div>
                <span class="badge ${getBadgeClass(r.risk_level)}">${r.risk_level}</span>
            </div>
            <div class="rc-confidence" style="color:${getRiskColor(r.risk_level)}">${r.trust_score}%</div>
            <div class="rc-conf-label">Authenticity Index</div>
            <div class="conf-track">
                <div class="conf-fill" style="width:0%; background:${getRiskColor(r.risk_level)}" data-w="${r.trust_score}"></div>
            </div>
            
            <div class="rc-anomalies">
                ${r.signals.length > 0 ? r.signals.map(s => `
                    <div class="anomaly-item fake">
                        ⚠ [${s.type}] ${s.desc} 
                        <div style="font-size:0.5rem; opacity:0.6; margin-left:1rem;">Severity: ${Math.round(s.severity * 100)}% | Conf: ${s.confidence}%</div>
                    </div>
                `).join('') : '<div class="anomaly-item real">✓ No significant manipulation signals detected.</div>'}
            </div>
            
            <div class="rc-model">
                Provenance: ${r.metadata.provenance_strength}% Strength<br>
                Device: ${r.metadata.capture_device || 'Unknown'}
            </div>
        </div>
    `).join('');

    // Update Overall Trust Score (based on average or minimum)
    const avgTrust = reports.reduce((s, r) => s + r.trust_score, 0) / reports.length;
    const finalTrust = Math.round(avgTrust);
    const worstRisk = reports.reduce((prev, curr) => {
        const levels = { 'Critical': 4, 'High Risk': 3, 'Medium Risk': 2, 'Low Risk': 1 };
        return levels[curr.risk_level] > levels[prev.risk_level] ? curr : prev;
    }).risk_level;

    const riskColor = getRiskColor(worstRisk);

    document.getElementById('trustNumber').textContent = finalTrust;
    document.getElementById('trustNumber').style.color = riskColor;
    document.getElementById('trustRisk').textContent = worstRisk.toUpperCase();
    document.getElementById('trustRisk').style.color = riskColor;
    
    // Summary Recommendation
    document.getElementById('trustRec').textContent = reports.length > 1 ? 
        `Investigation averaged across ${reports.length} files. Primary concern: ${worstRisk}.` : 
        reports[0].summary;

    const ring = document.getElementById('ringFill');
    ring.style.stroke = riskColor;
    const offset = 364.4 * (1 - finalTrust / 100);
    setTimeout(() => { ring.style.strokeDashoffset = offset; }, 300);

    // Summary Table
    document.getElementById('summaryRows').innerHTML = reports.map(r => `
        <div class="st-row">
            <span>${icons[r.type]} ${r.type.charAt(0).toUpperCase() + r.type.slice(1)}</span>
            <span style="color:${getRiskColor(r.risk_level)}; font-weight:600;">${r.risk_level}</span>
            <span class="conf-mono">${r.trust_score}%</span>
            <span class="model-small">PROVENANCE: ${r.metadata.provenance_strength}%</span>
        </div>
    `).join('');

    // Animate bars
    requestAnimationFrame(() => {
        document.querySelectorAll('.conf-fill[data-w]').forEach(el => {
            setTimeout(() => { el.style.width = el.dataset.w + '%'; }, 200);
        });
    });

    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function getBadgeClass(risk) {
    if (risk === "Low Risk") return "badge-real";
    if (risk === "Medium Risk") return "badge-ai";
    return "badge-fake";
}

function getRiskColor(risk) {
    if (risk === "Low Risk") return "var(--green)";
    if (risk === "Medium Risk") return "var(--yellow)";
    return "var(--red)";
}

function resetAll() {
    files.img = files.vid = files.aud = null;
    ['img', 'vid', 'aud'].forEach(t => {
        document.getElementById(t + 'Name').style.display = 'none';
        document.getElementById(t + 'Card').classList.remove('has-file');
        document.getElementById(t + 'File').value = '';
    });
    document.getElementById('resultsSection').classList.remove('active');
    document.getElementById('progressSection').classList.remove('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

// Load history on start
async function loadHistory() {
    const grid = document.getElementById('historyGrid');
    try {
        const resp = await fetch(`${API_BASE}/history?email=${USER_EMAIL}`);
        if (!resp.ok) return;
        
        const history = await resp.json();
        if (!history || history.length === 0) {
            grid.innerHTML = '<div class="history-empty">No investigation archives found yet. Start an analysis to begin syncing.</div>';
            return;
        }

        grid.innerHTML = history.map(h => {
            const date = new Date(h.created_at).toLocaleDateString('en-US', {
                month: 'short', day: 'numeric', year: 'numeric'
            });
            const color = getRiskColor(h.risk_level);
            
            return `
                <div class="history-card">
                    <div class="hc-top">
                        <span class="hc-date">${date}</span>
                        <span class="hc-score" style="color:${color}">${h.trust_score}%</span>
                    </div>
                    <div class="hc-summary">${h.summary}</div>
                    <div style="margin-top:1rem; font-size:0.6rem; color:var(--muted); letter-spacing:1px; text-transform:uppercase;">
                        RISK: <span style="color:${color}">${h.risk_level}</span>
                    </div>
                </div>
            `;
        }).join('');

    } catch (e) {
        console.warn("Failed to load investigation history.");
        grid.innerHTML = '<div class="history-empty">Investigation archives temporarily unavailable.</div>';
    }
}
loadHistory();
