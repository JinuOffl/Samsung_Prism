/**
 * RapidAPI Enrichment Widget
 * Shared across all crew dashboards
 */

(function () {
    // Inject styles for the floating popup
    const style = document.createElement('style');
    style.textContent = `
        .rapid-overlay {
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.45);
            z-index: 9999;
            animation: rapid-fade-in 0.2s ease;
        }

        @keyframes rapid-fade-in {
            from { opacity: 0; }
            to   { opacity: 1; }
        }

        .rapid-popup {
            position: fixed;
            width: 380px;
            max-width: calc(100vw - 40px);
            background: rgba(15, 23, 42, 0.97);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(245, 158, 11, 0.5);
            border-radius: 20px;
            padding: 24px;
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.7), 0 0 30px rgba(245, 158, 11, 0.12);
            z-index: 10000;
            color: #f8fafc;
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            animation: rapid-slide-in 0.3s cubic-bezier(0.16, 1, 0.3, 1);
            pointer-events: auto;
        }

        @keyframes rapid-slide-in {
            from { opacity: 0; transform: translate(-50%, -48%) scale(0.95); }
            to   { opacity: 1; transform: translate(-50%, -50%) scale(1); }
        }

        .rapid-close {
            background: rgba(255,255,255,0.08);
            border: none;
            border-radius: 50%;
            width: 28px;
            height: 28px;
            cursor: pointer;
            color: #94a3b8;
            font-size: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background 0.2s, color 0.2s;
            flex-shrink: 0;
        }

        .rapid-close:hover { background: rgba(239,68,68,0.15); color: #f87171; }

        .rapid-divider {
            border: none;
            border-top: 1px solid rgba(245,158,11,0.15);
            margin: 14px 0;
        }

        .rapid-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 16px;
        }

        .rapid-title {
            font-size: 14px;
            font-weight: 700;
            color: #f59e0b;
            display: flex;
            align-items: center;
            gap: 6px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .rapid-badges {
            display: flex;
            gap: 4px;
        }

        .rapid-badge {
            background: rgba(245, 158, 11, 0.1);
            color: #fcd34d;
            font-size: 10px;
            padding: 2px 6px;
            border-radius: 4px;
            border: 1px solid rgba(245, 158, 11, 0.2);
        }

        .rapid-content {
            font-size: 13px;
            line-height: 1.6;
            margin-bottom: 16px;
            color: #cbd5e1;
        }

        .rapid-data-list {
            list-style: none;
            padding: 0;
            margin: 0;
        }

        .rapid-data-item {
            margin-bottom: 8px;
            padding-left: 4px;
        }

        .rapid-insight-box {
            background: rgba(245, 158, 11, 0.08);
            border-left: 3px solid #f59e0b;
            padding: 12px;
            border-radius: 4px;
        }

        .rapid-insight-label {
            font-size: 11px;
            font-weight: 700;
            color: #f59e0b;
            margin-bottom: 4px;
            text-transform: uppercase;
        }

        .rapid-insight-text {
            font-size: 13px;
            color: #fef3c7;
            font-style: italic;
        }

        .rapid-loading {
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 20px;
            color: #94a3b8;
        }

        .rapid-spinner {
            width: 24px;
            height: 24px;
            border: 2px solid rgba(245, 158, 11, 0.1);
            border-top: 2px solid #f59e0b;
            border-radius: 50%;
            animation: rapid-spin 0.8s linear infinite;
            margin-bottom: 12px;
        }

        @keyframes rapid-spin {
            to { transform: rotate(360deg); }
        }

        .rapid-btn-pulse {
            animation: rapid-pulse 2s infinite;
        }

        @keyframes rapid-pulse {
            0% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.4); }
            70% { box-shadow: 0 0 0 6px rgba(245, 158, 11, 0); }
            100% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
        }
    `;
    document.head.appendChild(style);

    let activePopup = null;

    // Close and cleanup helper
    function dismissPopup() {
        document.querySelector('.rapid-overlay')?.remove();
        activePopup?.remove();
        activePopup = null;
    }

    // Main interaction handler
    async function showEnrichment(btn, cardType, company, contextText, competitor) {
        dismissPopup();

        // Backdrop overlay — click it to close
        const overlay = document.createElement('div');
        overlay.className = 'rapid-overlay';
        overlay.addEventListener('click', dismissPopup);
        document.body.appendChild(overlay);

        const popup = document.createElement('div');
        popup.className = 'rapid-popup';
        // Centered via CSS top/left/transform (set in .rapid-popup class)
        popup.style.top = '50%';
        popup.style.left = '50%';
        popup.style.transform = 'translate(-50%, -50%)';

        popup.innerHTML = `
            <div class="rapid-header">
                <div class="rapid-title">⚡ Live Signal</div>
                <button class="rapid-close" id="rapid-close-btn">✕</button>
            </div>
            <div class="rapid-loading">
                <div class="rapid-spinner"></div>
                <span>Fetching live data...</span>
            </div>
        `;

        document.body.appendChild(popup);
        activePopup = popup;

        // Close button
        document.getElementById('rapid-close-btn').addEventListener('click', dismissPopup);

        // Escape key
        const escHandler = (e) => { if (e.key === 'Escape') { dismissPopup(); document.removeEventListener('keydown', escHandler); } };
        document.addEventListener('keydown', escHandler);

        try {
            const response = await fetch('http://localhost:8010/enrich', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    card_type: cardType,
                    company: company,
                    context_text: String(contextText || '').replace(/<[^>]*>/g, '').slice(0, 300),
                    competitor: competitor
                })
            });

            if (!response.ok) throw new Error('Server returned ' + response.status);

            const data = await response.json();

            popup.innerHTML = `
                <div class="rapid-header">
                    <div>
                        <div class="rapid-title">⚡ Live Signal</div>
                        <div class="rapid-badges" style="margin-top:6px;">
                            ${data.apis_used.map(api => `<span class="rapid-badge">${api}</span>`).join('')}
                        </div>
                    </div>
                    <button class="rapid-close" id="rapid-close-btn">✕</button>
                </div>
                <hr class="rapid-divider">
                <div class="rapid-content">
                    <ul class="rapid-data-list">
                        ${data.live_data.map(item => `<li class="rapid-data-item">${item}</li>`).join('')}
                    </ul>
                </div>
                <hr class="rapid-divider">
                <div class="rapid-insight-box">
                    <div class="rapid-insight-label">💡 Insight</div>
                    <div class="rapid-insight-text">${data.insight}</div>
                </div>
            `;
            document.getElementById('rapid-close-btn').addEventListener('click', dismissPopup);

        } catch (err) {
            popup.innerHTML = `
                <div class="rapid-header">
                    <div class="rapid-title" style="color:#ef4444">⚠️ Agent Offline</div>
                    <button class="rapid-close" id="rapid-close-btn">✕</button>
                </div>
                <hr class="rapid-divider">
                <div class="rapid-content" style="color:#94a3b8;">
                    Could not reach RapidAPI Agent on <code style="color:#f59e0b">localhost:8010</code>.<br><br>
                    Run: <code style="color:#f59e0b">python main.py</code> inside <code>rapidapi_agent/</code>
                </div>
            `;
            document.getElementById('rapid-close-btn').addEventListener('click', dismissPopup);
        }
    }

    // Global helper exposed to window
    window.createRapidAPIIcon = function (cardType, company, contextText, competitor) {
        const btn = document.createElement('button');
        btn.innerHTML = '⚡';
        btn.title = 'Fetch Live RapidAPI Data';
        btn.className = 'rapid-btn-pulse';
        btn.style.cssText = `
            background: rgba(245, 158, 11, 0.15);
            border: 1px solid rgba(245, 158, 11, 0.5);
            border-radius: 8px;
            padding: 4px 8px;
            font-size: 13px;
            cursor: pointer;
            color: #f59e0b;
            line-height: 1;
            margin-right: 5px;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            justify-content: center;
        `;

        btn.addEventListener('mouseenter', () => {
            btn.style.background = 'rgba(245, 158, 11, 0.3)';
            btn.style.transform = 'scale(1.1)';
        });
        btn.addEventListener('mouseleave', () => {
            btn.style.background = 'rgba(245, 158, 11, 0.15)';
            btn.style.transform = 'scale(1)';
        });

        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            showEnrichment(btn, cardType, company, contextText, competitor);
        });

        return btn;
    };
})();
