// ===========================
// SOURCE LINK ICON HELPER — defined at bottom of file
// ===========================

// Check if running as Chrome extension and load data
window.addEventListener('DOMContentLoaded', () => {
    if (typeof chrome !== 'undefined' && chrome.storage) {
        chrome.storage.local.get(['one_last_time_data'], (result) => {
            if (result.one_last_time_data) {
                const data = result.one_last_time_data;
                document.getElementById('company').value = data.company || '';
                document.getElementById('competitors').value = data.competitors ? data.competitors.join(', ') : '';

                // Remove API key field since it's now in .env
                const apiKeyGroup = document.querySelector('input#apiKey')?.closest('.form-group');
                if (apiKeyGroup) {
                    apiKeyGroup.style.display = 'none';
                }
            }
        });
    } else {
        // Remove API key field for regular web access too
        const apiKeyGroup = document.querySelector('input#apiKey')?.closest('.form-group');
        if (apiKeyGroup) {
            apiKeyGroup.style.display = 'none';
        }
    }
});

async function runAnalysis() {
    const company = document.getElementById('company').value;
    const competitors = document.getElementById('competitors').value;

    if (!company || !competitors) {
        alert('Please fill in all required fields');
        return;
    }

    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';

    try {
        const response = await fetch('http://127.0.0.1:8003/run', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                our_company: company,
                competitors: competitors.split(',').map(c => c.trim()),
                market_segment: 'Technology'
            })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        console.log('Received data:', data);
        displayResults(data);
    } catch (error) {
        console.error('Full error:', error);
        alert('Error: ' + error.message + '\n\nMake sure:\n1. Backend is running on http://127.0.0.1:8003\n2. CORS is enabled\n3. GROQ_API_KEY is set in .env file');
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

function displayResults(data) {
    const resultsDiv = document.getElementById('results');

    let html = '';

    // Risk Overview
    if (data.final_output && data.final_output.top_risks) {
        html += `
            <div class="risk-overview">
                <h2>🚨 Top Risks Identified</h2>
                <div class="risk-cards">
        `;

        data.final_output.top_risks.forEach(risk => {
            html += `
                <div class="risk-card">
                    <h3>${risk.risk}</h3>
                    <div class="risk-badge">Severity: ${risk.severity}</div>
                    <div class="risk-badge">Probability: ${Math.round(risk.probability * 100)}%</div>
                    <div class="probability-bar">
                        <div class="probability-fill" style="width: ${risk.probability * 100}%"></div>
                    </div>
                    <p><strong>Impact:</strong> ${risk.business_impact}</p>
                    <p style="margin-top: 15px;"><strong>Mitigation:</strong> ${risk.mitigation}</p>
                    ${risk.early_warnings ? `
                        <div class="early-warnings">
                            ${risk.early_warnings.map(w => `<div class="warning-badge">⚠️ ${w}</div>`).join('')}
                        </div>
                    ` : ''}
                </div>
            `;
        });

        html += `</div></div>`;
    }

    // Strategic Recommendations
    if (data.final_output && data.final_output.strategic_recommendations) {
        html += `
            <div class="section" data-source-key="pricing_war">
                <h2>💡 Strategic Recommendations</h2>
                <ul class="recommendations">
                    ${data.final_output.strategic_recommendations.map(rec =>
            `<li>${rec}</li>`
        ).join('')}
                </ul>
            </div>
        `;
    }

    // Response Options
    if (data.agent_outputs && data.agent_outputs['Focal Company Game Theory Strategist\n']) {
        const strategist = data.agent_outputs['Focal Company Game Theory Strategist\n'];

        if (strategist.samsung_responses) {
            html += `
                <div class="section" data-source-key="product_strategy">
                    <h2>🎮 Response Options</h2>
                    <div class="strategy-grid">
            `;

            strategist.samsung_responses.forEach((response, idx) => {
                html += `
                    <div class="strategy-card">
                        <h4>Option ${idx + 1}</h4>
                        <p><strong>${response.option}</strong></p>
                        <p style="margin-top: 10px;">${response.description}</p>
                    </div>
                `;
            });

            html += `</div></div>`;
        }

        // Counter Moves
        if (strategist.likely_counter_moves) {
            html += `
                <div class="section" data-source-key="go_to_market">
                    <h2>⚔️ Likely Counter Moves</h2>
                    <div class="counter-moves">
            `;

            strategist.likely_counter_moves.forEach(move => {
                html += `
                    <div class="counter-move">
                        <strong>${move.competitor}</strong>
                        <p>${move.action}</p>
                    </div>
                `;
            });

            html += `</div></div>`;
        }

        // Game Theory Analysis
        if (strategist.game_theory_analysis) {
            html += `
                <div class="section">
                    <h2>🎯 Game Theory Analysis</h2>
                    <div class="impact-grid">
                        <div class="impact-item">
                            <strong>Dominant Strategy</strong>
                            <p>${strategist.game_theory_analysis.dominant_strategy}</p>
                        </div>
                        <div class="impact-item">
                            <strong>Nash Equilibrium</strong>
                            <p>${strategist.game_theory_analysis.nash_equilibrium}</p>
                        </div>
                    </div>
                </div>
            `;
        }

        // Timing Strategy
        if (strategist.timing) {
            html += `
                <div class="section">
                    <h2>⏱️ Timing Strategy</h2>
                    <div class="impact-item">
                        <strong>Strategy Type: ${strategist.timing.strategy}</strong>
                        <p>${strategist.timing.window}</p>
                    </div>
                </div>
            `;
        }
    }

    // Market Impact
    if (data.agent_outputs && data.agent_outputs['Market Impact & Business Analyst\n']) {
        const analyst = data.agent_outputs['Market Impact & Business Analyst\n'];

        html += `
            <div class="section" data-source-key="market_response">
                <h2>📊 Market Impact Analysis</h2>
                <div class="impact-grid">
        `;

        if (analyst.revenue_impact) {
            html += `
                <div class="impact-item">
                    <strong>Short-term Revenue Impact</strong>
                    <p>${analyst.revenue_impact.short_term.percentage}</p>
                    <p style="margin-top: 5px; font-size: 0.9em;">Range: ${analyst.revenue_impact.short_term.range_inr}</p>
                </div>
                <div class="impact-item">
                    <strong>Medium-term Revenue Impact</strong>
                    <p>${analyst.revenue_impact.medium_term.percentage}</p>
                    <p style="margin-top: 5px; font-size: 0.9em;">Range: ${analyst.revenue_impact.medium_term.range_inr}</p>
                </div>
            `;
        }

        if (analyst.adoption_impact) {
            html += `
                <div class="impact-item">
                    <strong>Flagship Adoption</strong>
                    <p>${analyst.adoption_impact.flagship}</p>
                </div>
                <div class="impact-item">
                    <strong>Mid-range Adoption</strong>
                    <p>${analyst.adoption_impact.midrange}</p>
                </div>
            `;
        }

        if (analyst.market_share_shift) {
            html += `
                <div class="impact-item">
                    <strong>Premium Segment Shift</strong>
                    <p>${analyst.market_share_shift.premium}</p>
                </div>
                <div class="impact-item">
                    <strong>Mid-range Segment Shift</strong>
                    <p>${analyst.market_share_shift.midrange}</p>
                </div>
            `;
        }

        html += `</div>`;

        // Impact Timeline
        if (analyst.impact_timeline) {
            html += `
                <div style="margin-top: 20px;">
                    <h3 style="color: #6366f1; margin-bottom: 15px;">Impact Timeline</h3>
                    <div class="early-warnings">
                        ${analyst.impact_timeline.map(time =>
                `<div class="warning-badge">📅 ${time}</div>`
            ).join('')}
                    </div>
                </div>
            `;
        }

        html += `</div>`;
    }

    // Overall Risk Posture
    if (data.final_output && data.final_output.overall_risk_posture) {
        const riskColor = data.final_output.overall_risk_posture.toLowerCase() === 'high' ? '#dc2626' :
            data.final_output.overall_risk_posture.toLowerCase() === 'medium' ? '#f59e0b' : '#10b981';

        html += `
            <div class="section" style="text-align: center;">
                <h2>📈 Overall Risk Posture</h2>
                <div style="display: inline-block; padding: 20px 40px; background: ${riskColor}; border-radius: 50px; margin-top: 20px; font-size: 1.5em; font-weight: bold;">
                    ${data.final_output.overall_risk_posture}
                </div>
            </div>
        `;
    }

    resultsDiv.innerHTML = html;
    resultsDiv.style.display = 'block';
    resultsDiv.scrollIntoView({ behavior: 'smooth' });

    const sources = data.sources_by_card || {};
    const company = document.getElementById('company').value;

    // ⚡ RapidAPI icon on ALL [data-source-key] sections
    resultsDiv.querySelectorAll('[data-source-key]').forEach(sec => {
        const key = sec.getAttribute('data-source-key');
        sec.style.position = 'relative';

        const iconRow = document.createElement('div');
        iconRow.style.cssText = 'position:absolute;top:12px;right:14px;z-index:10;display:flex;align-items:center;gap:4px;';

        // ⚡ always
        const rapidBtn = window.createRapidAPIIcon(key, company, '');
        iconRow.appendChild(rapidBtn);

        // 🔗 only if sources exist for this key
        const src = sources[key];
        if (src && src.length > 0) {
            const linkIcon = createSourceIconEl(src);
            if (linkIcon) iconRow.appendChild(linkIcon);
        }

        sec.appendChild(iconRow);
    });
}

// Standalone source link icon (returns just the button, not an absolute-positioned wrapper)
function createSourceIconEl(sources) {
    if (!sources || sources.length === 0) return null;
    const btn = document.createElement('button');
    btn.textContent = '\uD83D\uDD17';
    btn.title = 'View data sources';
    btn.style.cssText = 'background:rgba(99,102,241,0.15);border:1px solid rgba(99,102,241,0.4);' +
        'border-radius:8px;padding:4px 9px;font-size:13px;cursor:pointer;color:#818cf8;line-height:1;';

    let tip = null;
    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (tip) { tip.remove(); tip = null; return; }
        tip = document.createElement('div');
        tip.style.cssText = 'position:fixed;min-width:200px;max-width:320px;max-height:220px;overflow-y:auto;' +
            'background:rgba(10,14,26,0.97);border:1px solid rgba(99,102,241,0.4);border-radius:12px;' +
            'padding:12px 14px;box-shadow:0 10px 40px rgba(0,0,0,0.7);z-index:9998;';
        const rect = btn.getBoundingClientRect();
        tip.style.top = (rect.top - 6) + 'px';
        tip.style.right = (window.innerWidth - rect.right) + 'px';
        tip.style.transform = 'translateY(-100%)';
        tip.innerHTML = '<div style="font-size:11px;font-weight:600;color:#94a3b8;margin-bottom:8px;' +
            'text-transform:uppercase;letter-spacing:0.5px">📎 Data sources</div>' +
            '<ul style="margin:0;padding-left:16px;list-style:disc">' +
            sources.map(s =>
                '<li style="margin-bottom:5px;font-size:12px">' +
                '<a href="' + s.url + '" target="_blank" rel="noopener" ' +
                'style="color:#6366f1;text-decoration:none;word-break:break-all">' +
                (s.title || s.url) + '</a></li>'
            ).join('') + '</ul>';
        document.body.appendChild(tip);
    });
    document.addEventListener('click', () => { if (tip) { tip.remove(); tip = null; } });
    return btn;
}
