import React, { useState, useEffect, useRef } from 'react';

const RapidAPILive = ({ company, context, cardType }) => {
    const [showPopup, setShowPopup] = useState(false);
    const [loading, setLoading] = useState(false);
    const [data, setData] = useState(null);
    const [error, setError] = useState(null);
    const popupRef = useRef(null);

    const fetchData = async () => {
        if (data) {
            setShowPopup(true);
            return;
        }

        setLoading(true);
        setShowPopup(true);
        setError(null);

        try {
            const response = await fetch('http://localhost:8010/enrich', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    card_type: cardType,
                    company: company,
                    context_text: String(context || '').slice(0, 300),
                    competitor: null,
                }),
            });
            const result = await response.json();
            // Format the response from /enrich into a readable string
            const lines = [
                ...(result.live_data || []),
                '',
                `💡 Insight: ${result.insight || ''}`,
                `📡 APIs: ${(result.apis_used || []).join(', ')}`,
            ];
            setData(lines.join('\n'));
        } catch (err) {
            setError('Cannot reach RapidAPI Agent on localhost:8010. Run: python main.py inside rapidapi_agent/');
        } finally {
            setLoading(false);
        }
    };

    const handleClickOutside = (e) => {
        if (popupRef.current && !popupRef.current.contains(e.target)) {
            setShowPopup(false);
        }
    };

    useEffect(() => {
        if (showPopup) {
            document.addEventListener('mousedown', handleClickOutside);
        } else {
            document.removeEventListener('mousedown', handleClickOutside);
        }
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, [showPopup]);

    return (
        <div style={{ position: 'relative', display: 'inline-block', marginLeft: '8px' }}>
            <button
                onClick={(e) => { e.stopPropagation(); fetchData(); }}
                style={iconButtonStyle}
                title="Trigger RapidAPI Live Enrichment"
            >
                ⚡
            </button>

            {showPopup && (
                <div ref={popupRef} style={popupStyle}>
                    <div style={headerStyle}>
                        <span style={{ fontSize: '18px' }}>🤖</span>
                        <span style={{ fontWeight: 'bold' }}>Live Intelligence Agent</span>
                        <button onClick={() => setShowPopup(false)} style={closeButtonStyle}>×</button>
                    </div>

                    <div style={contentStyle}>
                        {loading ? (
                            <div style={loadingContainer}>
                                <div style={spinnerStyle}></div>
                                <p>Agent is choosing the best API source...</p>
                            </div>
                        ) : error ? (
                            <div style={{ color: '#ef4444', padding: '10px' }}>
                                <strong>Error:</strong> {error}
                            </div>
                        ) : (
                            <div style={resultStyle}>
                                {/* We expect the agent to return Markdown-ish or structured text */}
                                <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit', fontSize: '14px', lineHeight: '1.6' }}>
                                    {data}
                                </pre>
                            </div>
                        )}
                    </div>
                    <div style={footerStyle}>
                        Powered by RapidAPI & CrewAI
                    </div>
                </div>
            )}
        </div>
    );
};

// Styles
const iconButtonStyle = {
    background: 'rgba(255, 230, 0, 0.1)',
    border: '1px solid rgba(255, 230, 0, 0.4)',
    borderRadius: '8px',
    padding: '4px 8px',
    cursor: 'pointer',
    fontSize: '14px',
    color: '#fbbf24',
    transition: 'all 0.2s',
};

const popupStyle = {
    position: 'fixed',
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)',
    width: '380px',
    maxWidth: 'calc(100vw - 40px)',
    maxHeight: '480px',
    background: 'rgba(15, 23, 42, 0.95)',
    backdropFilter: 'blur(16px)',
    border: '1px solid rgba(255, 230, 0, 0.3)',
    borderRadius: '16px',
    boxShadow: '0 20px 50px rgba(0,0,0,0.6), 0 0 20px rgba(251, 191, 36, 0.1)',
    zIndex: 1000,
    overflow: 'hidden',
    display: 'flex',
    flexDirection: 'column',
};

const headerStyle = {
    padding: '12px 16px',
    background: 'rgba(251, 191, 36, 0.1)',
    borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    color: '#fbbf24',
};

const closeButtonStyle = {
    marginLeft: 'auto',
    background: 'none',
    border: 'none',
    color: '#94a3b8',
    fontSize: '20px',
    cursor: 'pointer',
};

const contentStyle = {
    padding: '16px',
    overflowY: 'auto',
    flex: 1,
    color: '#e2e8f0',
};

const loadingContainer = {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '40px 0',
    gap: '16px',
    color: '#94a3b8',
};

const spinnerStyle = {
    width: '30px',
    height: '30px',
    border: '3px solid rgba(251, 191, 36, 0.1)',
    borderTop: '3px solid #fbbf24',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
};

const resultStyle = {
    animation: 'fadeIn 0.4s ease-out',
};

const footerStyle = {
    padding: '8px 16px',
    fontSize: '10px',
    color: '#64748b',
    textAlign: 'right',
    background: 'rgba(0,0,0,0.2)',
};

// Add keyframes via dynamic style tag if needed, or just assume global CSS
if (typeof document !== 'undefined') {
    const styleTag = document.createElement('style');
    styleTag.innerHTML = `
    @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
  `;
    document.head.appendChild(styleTag);
}

export default RapidAPILive;
