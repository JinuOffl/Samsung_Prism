// ===========================
// GLOBAL VARIABLES
// ===========================
const API_BASE_URL = 'http://localhost:8004';
let chartInstances = [];

// ===========================
// SOURCE LINK ICON HELPER
// ===========================
function createSourceIcon(sources) {
    if (!sources || sources.length === 0) return null;
    const wrap = document.createElement('div');
    wrap.style.cssText = 'position:absolute;top:10px;right:10px;z-index:10;';

    const btn = document.createElement('button');
    btn.title = 'View data sources';
    btn.textContent = '\uD83D\uDD17';
    btn.style.cssText = 'background:rgba(74,144,226,0.15);border:1px solid rgba(74,144,226,0.5);' +
        'border-radius:8px;padding:4px 9px;font-size:13px;cursor:pointer;color:#4a90e2;line-height:1;';

    let tip = null;
    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (tip) { document.body.removeChild(tip); tip = null; return; }
        // Use position:fixed so transform stacking context on .insight-card doesn't clip the tooltip
        const rect = btn.getBoundingClientRect();
        tip = document.createElement('div');
        tip.style.cssText = 'position:fixed;min-width:200px;max-width:320px;max-height:220px;' +
            'overflow-y:auto;background:rgba(10,14,26,0.97);' +
            'border:1px solid rgba(74,144,226,0.4);border-radius:12px;padding:12px 14px;' +
            'box-shadow:0 10px 40px rgba(0,0,0,0.7);z-index:9999;';
        // Position above button
        tip.style.right = (window.innerWidth - rect.right) + 'px';
        tip.style.top = (rect.top - 6 + window.scrollY) + 'px';
        tip.style.transform = 'translateY(-100%)';
        tip.innerHTML = '<div style="font-size:11px;font-weight:600;color:#94a3b8;margin-bottom:8px;' +
            'text-transform:uppercase;letter-spacing:0.5px">\uD83D\uDCCE Data sources</div>' +
            '<ul style="margin:0;padding-left:16px;list-style:disc">' +
            sources.map(s =>
                '<li style="margin-bottom:5px;font-size:12px">' +
                '<a href="' + s.url + '" target="_blank" rel="noopener" ' +
                'style="color:#4a90e2;text-decoration:none;word-break:break-all">' +
                (s.title || s.url) + '</a></li>'
            ).join('') + '</ul>';
        document.body.appendChild(tip);
    });
    document.addEventListener('click', () => { if (tip) { document.body.removeChild(tip); tip = null; } });
    wrap.appendChild(btn);
    return wrap;
}

// ===========================
// FORM SUBMISSION
// ===========================
document.getElementById('analysisForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const ourCompany = document.getElementById('ourCompany').value.trim();
    const competitorsInput = document.getElementById('competitors').value.trim();
    const competitors = competitorsInput.split(',').map(c => c.trim()).filter(c => c);

    if (!ourCompany || competitors.length === 0) {
        showError('Please provide company name and at least one competitor');
        return;
    }

    await runAnalysis(ourCompany, competitors);
});

// ===========================
// API CALL
// ===========================
async function runAnalysis(ourCompany, competitors) {
    showLoading();
    hideError();
    hideResults();

    try {
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                our_company: ourCompany,
                competitors: competitors
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Analysis failed');
        }

        const data = await response.json();
        displayResults(data);

    } catch (error) {
        console.error('Analysis error:', error);
        showError(error.message || 'Failed to connect to the analysis service. Please ensure the backend is running.');
    } finally {
        hideLoading();
    }
}

// ===========================
// DISPLAY RESULTS
// ===========================
function displayResults(data) {
    const resultsContainer = document.getElementById('competitorResults');
    resultsContainer.innerHTML = '';

    // Clear previous chart instances
    chartInstances.forEach(chart => chart.destroy());
    chartInstances = [];

    try {
        // 🔍 DEBUG: Log the raw response
        console.log('Raw API Response:', data);
        console.log('final_output type:', typeof data.final_output);
        console.log('final_output content:', data.final_output);

        let finalOutput;

        // Try multiple parsing strategies
        if (typeof data.final_output === 'string') {
            // Clean the JSON string before parsing
            let cleanedJson = data.final_output;

            try {
                // Try direct parse first
                finalOutput = JSON.parse(cleanedJson);
                console.log('✅ Successfully parsed JSON directly');
            } catch (e) {
                console.error('❌ Direct parse failed:', e);
                console.log('🔧 JSON appears truncated at position:', e.message.match(/position (\d+)/)?.[1]);
                console.log('🔧 Attempting to fix truncated/malformed JSON...');

                // Try to fix truncated/malformed JSON
                try {
                    // Remove any text before/after the JSON object
                    const jsonMatch = cleanedJson.match(/\{[\s\S]*\}/);
                    if (jsonMatch) {
                        cleanedJson = jsonMatch[0];
                    }

                    // Fix common issues:
                    // 1. Remove trailing commas before closing braces/brackets
                    cleanedJson = cleanedJson.replace(/,(\s*[}\]])/g, '$1');

                    // 2. Count opening and closing braces
                    const openBraces = (cleanedJson.match(/\{/g) || []).length;
                    const closeBraces = (cleanedJson.match(/\}/g) || []).length;
                    const openBrackets = (cleanedJson.match(/\[/g) || []).length;
                    const closeBrackets = (cleanedJson.match(/\]/g) || []).length;

                    console.log(`🔍 Braces: ${openBraces} open, ${closeBraces} close (diff: ${openBraces - closeBraces})`);
                    console.log(`🔍 Brackets: ${openBrackets} open, ${closeBrackets} close (diff: ${openBrackets - closeBrackets})`);

                    // 3. Add missing closing braces/brackets
                    if (openBraces > closeBraces) {
                        const missing = openBraces - closeBraces;
                        console.log(`🔧 Adding ${missing} missing closing brace(s)`);
                        cleanedJson += '\n' + '}'.repeat(missing);
                    }
                    if (openBrackets > closeBrackets) {
                        const missing = openBrackets - closeBrackets;
                        console.log(`🔧 Adding ${missing} missing closing bracket(s)`);
                        cleanedJson += '\n' + ']'.repeat(missing);
                    }

                    // 4. Remove any trailing commas after adding braces
                    cleanedJson = cleanedJson.replace(/,(\s*[}\]])/g, '$1');

                    // 5. Try parsing again
                    finalOutput = JSON.parse(cleanedJson);
                    console.log('✅ Successfully parsed after fixing truncation');
                } catch (e2) {
                    console.error('❌ Fixing failed:', e2);
                    console.log('📄 Attempting partial JSON recovery...');

                    // Last resort: try to recover what we can
                    try {
                        // Try to at least get the competitors object
                        const competitorsMatch = cleanedJson.match(/"competitors"\s*:\s*\{[\s\S]*$/);
                        if (competitorsMatch) {
                            let partialJson = '{' + competitorsMatch[0];

                            // Add all missing closing braces
                            const openBraces = (partialJson.match(/\{/g) || []).length;
                            const closeBraces = (partialJson.match(/\}/g) || []).length;
                            const openBrackets = (partialJson.match(/\[/g) || []).length;
                            const closeBrackets = (partialJson.match(/\]/g) || []).length;

                            partialJson += ']'.repeat(Math.max(0, openBrackets - closeBrackets));
                            partialJson += '}'.repeat(Math.max(0, openBraces - closeBraces));
                            partialJson = partialJson.replace(/,(\s*[}\]])/g, '$1');

                            finalOutput = JSON.parse(partialJson);
                            console.log('⚠️ Recovered partial JSON data');
                        } else {
                            throw new Error('Could not recover any valid JSON structure');
                        }
                    } catch (e3) {
                        console.error('❌ All recovery attempts failed:', e3);
                        throw new Error('Unable to parse JSON after multiple attempts. The response may be truncated. Check backend logs.');
                    }
                }
            }
        } else if (typeof data.final_output === 'object') {
            finalOutput = data.final_output;
            console.log('✅ final_output is already an object');
        } else {
            throw new Error('Unexpected final_output format: ' + typeof data.final_output);
        }

        console.log('✅ Parsed finalOutput:', finalOutput);

        // Check if competitors data exists
        const competitors = finalOutput.competitors || {};

        if (Object.keys(competitors).length === 0) {
            console.warn('⚠️ No competitor data found in finalOutput');
            throw new Error('No competitor data found in response');
        }

        console.log(`📊 Found ${Object.keys(competitors).length} competitors`);

        Object.keys(competitors).forEach(competitorName => {
            const competitorData = competitors[competitorName];
            console.log(`🔨 Creating section for ${competitorName}:`, competitorData);
            const competitorElement = createCompetitorSection(
                competitorName,
                competitorData,
                data.sources_by_card || {}
            );
            resultsContainer.appendChild(competitorElement);
        });

        showResults();
        console.log('✅ Results displayed successfully');

    } catch (error) {
        console.error('❌ Error parsing results:', error);
        console.error('📚 Error stack:', error.stack);
        showError(`Failed to parse analysis results: ${error.message}. Check console for details.`);
    }
}

// ===========================
// CREATE COMPETITOR SECTION
// ===========================
function createCompetitorSection(name, data, sourcesByCard) {
    sourcesByCard = sourcesByCard || {};
    const container = document.createElement('div');
    container.className = 'competitor-container';

    // Header
    const header = document.createElement('div');
    header.className = 'competitor-header';
    header.innerHTML = `<h2>${name.toUpperCase()}</h2>`;
    container.appendChild(header);

    // Cards Grid
    const cardsGrid = document.createElement('div');
    cardsGrid.className = 'cards-grid';

    // Key Moves Card
    cardsGrid.appendChild(createCard(
        '🎯 Key Moves',
        formatArrayContent(data.web_recon_summary),
        sourcesByCard.web_recon,
        name
    ));

    // Social Insight Card
    cardsGrid.appendChild(createCard(
        '💬 Social Insight',
        formatArrayContent(data.social_summary),
        sourcesByCard.social,
        name
    ));

    // Hiring Insight Card
    cardsGrid.appendChild(createCard(
        '👥 Hiring Insight',
        formatArrayContent(data.hiring_summary),
        sourcesByCard.hiring,
        name
    ));

    // Innovation Insight Card
    cardsGrid.appendChild(createCard(
        '💡 Innovation Insight',
        formatArrayContent(data.innovation_summary),
        sourcesByCard.patents,
        name
    ));

    // Pricing Insight Card
    cardsGrid.appendChild(createCard(
        '💰 Pricing Insight',
        formatArrayContent(data.pricing_summary),
        sourcesByCard.pricing,
        name
    ));

    // Pricing Risk Card
    const riskLevel = data.pricing_signal?.risk_level || 'Unknown';
    const strategy = data.pricing_signal?.strategy || 'Unknown';
    cardsGrid.appendChild(createCard(
        '⚠️ Pricing Risk',
        `<strong>Risk Level:</strong> ${riskLevel}<br><strong>Strategy:</strong> ${strategy}`,
        sourcesByCard.synthesis,
        name
    ));

    container.appendChild(cardsGrid);

    // Charts Grid
    const chartsGrid = document.createElement('div');
    chartsGrid.className = 'charts-grid';

    // Sentiment Pie Chart
    if (data.social_metrics) {
        chartsGrid.appendChild(createSentimentChart(name, data.social_metrics));
    }

    // Hiring Focus Bar Chart
    if (data.hiring_focus) {
        chartsGrid.appendChild(createHiringFocusChart(name, data.hiring_focus));
    }

    // Innovation Horizon Bar Chart
    if (data.innovation_horizon) {
        chartsGrid.appendChild(createInnovationHorizonChart(name, data.innovation_horizon));
    }

    // Pricing Risk Badge
    if (data.pricing_signal) {
        chartsGrid.appendChild(createPricingRiskBadge(data.pricing_signal));
    }

    container.appendChild(chartsGrid);

    return container;
}

// ===========================
// CREATE CARD
// ===========================
function createCard(title, content, sources, competitorName) {
    const card = document.createElement('div');
    card.className = 'insight-card';
    card.style.position = 'relative';

    card.innerHTML = `
        <div class="card-title">${title}</div>
        <div class="card-content">${content}</div>
    `;

    // Icon row — always shown at top-right
    const iconRow = document.createElement('div');
    iconRow.style.cssText = 'position:absolute;top:10px;right:10px;z-index:10;display:flex;align-items:center;gap:4px;';

    // ⚡ RapidAPI icon — ALWAYS present
    const rapidIcon = window.createRapidAPIIcon(title, competitorName || '', content);
    iconRow.appendChild(rapidIcon);

    // 🔗 Source icon — only if sources exist
    const sourceBtn = createSourceIconBtn(sources);
    if (sourceBtn) iconRow.appendChild(sourceBtn);

    card.appendChild(iconRow);
    return card;
}

// Separate source-only button (no wrapping div, used inside iconRow)
function createSourceIconBtn(sources) {
    if (!sources || sources.length === 0) return null;
    const btn = document.createElement('button');
    btn.title = 'View data sources';
    btn.textContent = '\uD83D\uDD17';
    btn.style.cssText = 'background:rgba(74,144,226,0.15);border:1px solid rgba(74,144,226,0.5);' +
        'border-radius:8px;padding:4px 9px;font-size:13px;cursor:pointer;color:#4a90e2;line-height:1;';

    let tip = null;
    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (tip) { document.body.removeChild(tip); tip = null; return; }
        const rect = btn.getBoundingClientRect();
        tip = document.createElement('div');
        tip.style.cssText = 'position:fixed;min-width:200px;max-width:320px;max-height:220px;' +
            'overflow-y:auto;background:rgba(10,14,26,0.97);' +
            'border:1px solid rgba(74,144,226,0.4);border-radius:12px;padding:12px 14px;' +
            'box-shadow:0 10px 40px rgba(0,0,0,0.7);z-index:9999;';
        tip.style.right = (window.innerWidth - rect.right) + 'px';
        tip.style.top = (rect.top - 6 + window.scrollY) + 'px';
        tip.style.transform = 'translateY(-100%)';
        tip.innerHTML = '<div style="font-size:11px;font-weight:600;color:#94a3b8;margin-bottom:8px;' +
            'text-transform:uppercase;letter-spacing:0.5px">\uD83D\uDCCE Data sources</div>' +
            '<ul style="margin:0;padding-left:16px;list-style:disc">' +
            sources.map(s =>
                '<li style="margin-bottom:5px;font-size:12px">' +
                '<a href="' + s.url + '" target="_blank" rel="noopener" ' +
                'style="color:#4a90e2;text-decoration:none;word-break:break-all">' +
                (s.title || s.url) + '</a></li>'
            ).join('') + '</ul>';
        document.body.appendChild(tip);
    });
    document.addEventListener('click', () => { if (tip) { document.body.removeChild(tip); tip = null; } });
    return btn;
}

// ===========================
// FORMAT ARRAY CONTENT
// ===========================
function formatArrayContent(arr) {
    if (!arr || !Array.isArray(arr) || arr.length === 0) {
        return '<p style="color: #6b7280;">No data available</p>';
    }

    return '<ul>' + arr.map(item => `<li>${item}</li>`).join('') + '</ul>';
}

// ===========================
// CREATE SENTIMENT PIE CHART
// ===========================
function createSentimentChart(competitorName, metrics) {
    const chartCard = document.createElement('div');
    chartCard.className = 'chart-card';

    const canvasId = `sentiment-${competitorName}-${Date.now()}`;

    chartCard.innerHTML = `
        <div class="chart-title">📊 Sentiment Analysis</div>
        <div class="chart-container">
            <canvas id="${canvasId}"></canvas>
        </div>
    `;

    setTimeout(() => {
        const ctx = document.getElementById(canvasId);
        if (ctx) {
            const chart = new Chart(ctx, {
                type: 'pie',
                data: {
                    labels: ['Positive', 'Negative'],
                    datasets: [{
                        data: [metrics.positive || 0, metrics.negative || 0],
                        backgroundColor: ['#10b981', '#ef4444'],
                        borderColor: ['#6ee7b7', '#fca5a5'],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: '#e8eaf6',
                                font: { size: 14 },
                                padding: 20
                            }
                        },
                        tooltip: {
                            callbacks: {
                                label: function (context) {
                                    return context.label + ': ' + context.parsed + '%';
                                }
                            }
                        }
                    }
                }
            });
            chartInstances.push(chart);
        }
    }, 100);

    return chartCard;
}

// ===========================
// CREATE HIRING FOCUS BAR CHART
// ===========================
function createHiringFocusChart(competitorName, focus) {
    const chartCard = document.createElement('div');
    chartCard.className = 'chart-card';

    const canvasId = `hiring-${competitorName}-${Date.now()}`;

    chartCard.innerHTML = `
        <div class="chart-title">👥 Hiring Focus Distribution</div>
        <div class="chart-container">
            <canvas id="${canvasId}"></canvas>
        </div>
    `;

    setTimeout(() => {
        const ctx = document.getElementById(canvasId);
        if (ctx) {
            const chart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['AI', 'Cloud', 'Silicon', 'Enterprise', 'Consumer', 'Other'],
                    datasets: [{
                        label: 'Hiring Focus (%)',
                        data: [
                            focus.AI || 0,
                            focus.Cloud || 0,
                            focus.Silicon || 0,
                            focus.Enterprise || 0,
                            focus.Consumer || 0,
                            focus.Other || 0
                        ],
                        backgroundColor: [
                            'rgba(74, 144, 226, 0.8)',
                            'rgba(16, 185, 129, 0.8)',
                            'rgba(245, 158, 11, 0.8)',
                            'rgba(139, 92, 246, 0.8)',
                            'rgba(236, 72, 153, 0.8)',
                            'rgba(156, 163, 175, 0.8)'
                        ],
                        borderColor: [
                            '#4a90e2',
                            '#10b981',
                            '#f59e0b',
                            '#8b5cf6',
                            '#ec4899',
                            '#9ca3af'
                        ],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: function (context) {
                                    return context.parsed.y + '%';
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: {
                                color: '#e8eaf6',
                                callback: function (value) {
                                    return value + '%';
                                }
                            },
                            grid: {
                                color: 'rgba(74, 144, 226, 0.1)'
                            }
                        },
                        x: {
                            ticks: { color: '#e8eaf6' },
                            grid: {
                                color: 'rgba(74, 144, 226, 0.1)'
                            }
                        }
                    }
                }
            });
            chartInstances.push(chart);
        }
    }, 100);

    return chartCard;
}

// ===========================
// CREATE INNOVATION HORIZON BAR CHART
// ===========================
function createInnovationHorizonChart(competitorName, horizon) {
    const chartCard = document.createElement('div');
    chartCard.className = 'chart-card';

    const canvasId = `innovation-${competitorName}-${Date.now()}`;

    chartCard.innerHTML = `
        <div class="chart-title">🚀 Innovation Horizon</div>
        <div class="chart-container">
            <canvas id="${canvasId}"></canvas>
        </div>
    `;

    setTimeout(() => {
        const ctx = document.getElementById(canvasId);
        if (ctx) {
            const chart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['Short Term', 'Mid Term', 'Long Term'],
                    datasets: [{
                        label: 'Innovation Count',
                        data: [
                            horizon.short_term || 0,
                            horizon.mid_term || 0,
                            horizon.long_term || 0
                        ],
                        backgroundColor: [
                            'rgba(16, 185, 129, 0.8)',
                            'rgba(245, 158, 11, 0.8)',
                            'rgba(239, 68, 68, 0.8)'
                        ],
                        borderColor: [
                            '#10b981',
                            '#f59e0b',
                            '#ef4444'
                        ],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: function (context) {
                                    return 'Count: ' + context.parsed.y;
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                color: '#e8eaf6',
                                stepSize: 1
                            },
                            grid: {
                                color: 'rgba(74, 144, 226, 0.1)'
                            }
                        },
                        x: {
                            ticks: { color: '#e8eaf6' },
                            grid: {
                                color: 'rgba(74, 144, 226, 0.1)'
                            }
                        }
                    }
                }
            });
            chartInstances.push(chart);
        }
    }, 100);

    return chartCard;
}

// ===========================
// CREATE PRICING RISK BADGE
// ===========================
function createPricingRiskBadge(pricingSignal) {
    const chartCard = document.createElement('div');
    chartCard.className = 'chart-card';

    const riskLevel = pricingSignal.risk_level || 'Unknown';
    const strategy = pricingSignal.strategy || 'Unknown';

    let riskClass = 'risk-medium';
    if (riskLevel.toLowerCase() === 'high') riskClass = 'risk-high';
    if (riskLevel.toLowerCase() === 'low') riskClass = 'risk-low';

    chartCard.innerHTML = `
        <div class="chart-title">⚠️ Pricing Risk Assessment</div>
        <div class="pricing-risk-container">
            <div class="risk-badge ${riskClass}">
                ${riskLevel} Risk
            </div>
            <div class="strategy-label">Strategy:</div>
            <div class="strategy-value">${strategy}</div>
        </div>
    `;

    return chartCard;
}

// ===========================
// UI STATE MANAGEMENT
// ===========================
function showLoading() {
    document.getElementById('loadingState').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loadingState').classList.add('hidden');
}

function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    document.getElementById('errorState').classList.remove('hidden');
}

function hideError() {
    document.getElementById('errorState').classList.add('hidden');
}

function showResults() {
    document.getElementById('resultsSection').classList.remove('hidden');
    // Smooth scroll to results
    document.getElementById('resultsSection').scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });
}

function hideResults() {
    document.getElementById('resultsSection').classList.add('hidden');
}