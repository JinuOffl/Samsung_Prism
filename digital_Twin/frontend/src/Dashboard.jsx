import { useState, useEffect, useRef } from "react"

import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts"

// Source links tooltip - small link icon, click to show data sources
function SourceLinkIcon({ sources }) {
  const [showTooltip, setShowTooltip] = useState(false)
  const containerRef = useRef(null)
  const handleClickOutside = (e) => {
    if (containerRef.current && !containerRef.current.contains(e.target)) {
      setShowTooltip(false)
    }
  }

  useEffect(() => {
    if (showTooltip) {
      document.addEventListener("click", handleClickOutside)
      return () => document.removeEventListener("click", handleClickOutside)
    }
  }, [showTooltip])

  if (!sources || sources.length === 0) return null

  return (
    <div ref={containerRef} style={sourceIconWrapper}>
      <button
        type="button"
        onClick={(e) => { e.stopPropagation(); setShowTooltip(v => !v) }}
        style={sourceIconButton}
        title="View data sources"
        aria-label="View data sources"
      >
        🔗
      </button>
      {showTooltip && (
        <div style={sourceTooltip}>
          <div style={sourceTooltipTitle}>📎 Data sources</div>
          <ul style={sourceTooltipList}>
            {sources.map((s, i) => (
              <li key={i} style={sourceTooltipItem}>
                <a href={s.url} target="_blank" rel="noopener noreferrer" style={sourceTooltipLink}>
                  {s.title || s.url}
                </a>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

// API function
async function getTwinData(companies) {
  const res = await fetch("http://127.0.0.1:8001/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ companies })
  })
  return res.json()
}

// LaunchChart Component
const probToNum = {
  "High": 90,
  "Medium-High": 75,
  "Medium": 60,
  "Medium-Low": 45,
  "Low": 30
}


const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const item = payload[0].payload

    return (
      <div style={tooltipStyle}>
        <div style={tooltipTitle}>{item.name}</div>

        <div style={tooltipValue}>
          <span style={tooltipLabel}>Launch Window:</span>
          <span style={tooltipNumber}>{item.window}</span>
        </div>

        <div style={tooltipValue}>
          <span style={tooltipLabel}>Probability:</span>
          <span style={tooltipNumber}>{item.rawProb}</span>
        </div>
      </div>
    )
  }
  return null
}


function LaunchChart({ launches }) {
  if (!launches) return null

  const data = launches.map(l => ({
    name: l.product,
    probability: probToNum[l.probability] || 50,
    rawProb: l.probability,
    window: l.window        // 👈 add launch window
  }))


  const getBarColor = (value) => {
    if (value >= 80) return "#22c55e"
    if (value >= 60) return "#38bdf8"
    if (value >= 40) return "#f59e0b"
    return "#ef4444"
  }

  return (
    <div style={chartContainer}>
      <div style={legendContainer}>
        <div style={legendItem}>
          <div style={{ ...legendDot, background: "#22c55e" }} />
          <span style={legendText}>High (90%)</span>
        </div>
        <div style={legendItem}>
          <div style={{ ...legendDot, background: "#38bdf8" }} />
          <span style={legendText}>Medium-High (75%)</span>
        </div>
        <div style={legendItem}>
          <div style={{ ...legendDot, background: "#f59e0b" }} />
          <span style={legendText}>Medium (60%)</span>



        </div>
        <div style={legendItem}>
          <div style={{ ...legendDot, background: "#ef4444" }} />
          <span style={legendText}>Low (30%)</span>
        </div>

      </div>

      <div style={{ width: "100%", height: 320, marginTop: 16 }}>
        <ResponsiveContainer>
          <BarChart
            data={data}
            margin={{ top: 20, right: 30, left: 20, bottom: 20 }}
          >
            <XAxis
              dataKey="name"
              stroke="#64748b"
              tick={{ fill: '#94a3b8', fontSize: 13, fontWeight: 500 }}
              tickLine={{ stroke: '#334155' }}
            />
            <YAxis
              stroke="#64748b"
              tick={{ fill: '#94a3b8', fontSize: 13, fontWeight: 500 }}
              tickLine={{ stroke: '#334155' }}
              domain={[0, 100]}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(56, 189, 248, 0.1)' }} />
            <Bar
              dataKey="probability"
              radius={[12, 12, 0, 0]}
              maxBarSize={80}
            >
              {data.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={getBarColor(entry.probability)}
                  style={{
                    filter: 'drop-shadow(0 4px 12px rgba(0, 0, 0, 0.3))'
                  }}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

// Roadmap Component
const colors = {
  flagship: "#22c55e",
  midrange: "#38bdf8",
  foldable: "#f97316",
  software: "#a855f7"
}

const categoryIcons = {
  flagship: "👑",
  midrange: "📱",
  foldable: "📲",
  software: "💻"
}

function Roadmap({ products }) {
  if (!products) return null

  return (
    <div style={roadmapContainer}>
      {products.map((p, index) => {
        const cat = p.category.toLowerCase()      // normalize
        const color = colors[cat] || "#38bdf8"
        const icon = categoryIcons[cat] || "📦"

        return (
          <div
            key={p.name}
            style={{
              ...productCard,
              animationDelay: `${index * 0.1}s`
            }}
          >
            <div
              style={{
                ...colorBar,
                background: `linear-gradient(135deg, ${color}, ${color}88)`
              }}
            ></div>

            <div style={productContent}>
              <div style={productHeader}>
                <div style={categoryBadge}>
                  <span style={categoryIcon}>{icon}</span>
                  <span style={{ ...categoryTag, color: color }}>
                    {p.category}
                  </span>
                </div>

                <div style={{ ...launchWindow, borderColor: color }}>
                  <span style={calendarIcon}>📅</span>
                  <span style={{ ...launchDate, color: color }}>
                    {p.launch_window}
                  </span>
                </div>
              </div>

              <div style={productName}>{p.name}</div>

              <div
                style={{
                  ...progressBar,
                }}
              >
                <div
                  style={{
                    ...progressFill,
                    background: `linear-gradient(90deg, ${color}88, ${color})`,
                    boxShadow: `0 0 20px ${color}44`
                  }}
                ></div>
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}

// Pricing Component
function Pricing({ pricing }) {
  if (!pricing) return null

  return (
    <div>
      <p style={summaryText}>{pricing.summary}</p>

      <div style={sectionDivider}></div>

      <div style={strategiesGrid}>
        {/* Price Hikes */}
        <div style={strategyCard}>
          <div style={strategyHeader}>
            <div style={iconBadgeGreen}>
              <span style={iconLarge}>📈</span>
            </div>
            <h4 style={strategyTitle}>Price Increases</h4>
          </div>
          <div style={priceList}>
            {Object.entries(pricing.price_hikes || {}).map(([k, v]) => (
              <div key={k} style={priceItem}>
                <div style={priceItemLabel}>{k}</div>
                <div style={priceItemValueGreen}>{v}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Price Cuts */}
        <div style={strategyCard}>
          <div style={strategyHeader}>
            <div style={iconBadgeRed}>
              <span style={iconLarge}>📉</span>
            </div>
            <h4 style={strategyTitle}>Price Reductions</h4>
          </div>
          <div style={priceList}>
            {Object.entries(pricing.price_cuts || {}).map(([k, v]) => (
              <div key={k} style={priceItem}>
                <div style={priceItemLabel}>{k}</div>
                <div style={priceItemValueRed}>{v}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Discount Windows */}
      <div style={discountSection}>
        <div style={discountHeader}>
          <div style={iconBadgeBlue}>
            <span style={iconMedium}>🕒</span>
          </div>
          <h4 style={discountTitle}>Discount Windows</h4>
        </div>

        <div style={discountGrid}>
          {pricing.discount_windows?.map((d, i) => (
            <div key={i} style={discountCard}>
              <div style={discountPeriod}>{d.period}</div>
              <div style={discountDetails}>
                <span style={discountType}>{d.type}</span>
                <span style={discountImpact}>{d.impact}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}




// Main Dashboard Component
export default function Dashboard({ initialCompany = "vivo", shouldAutoRun = false }) {

  const [data, setData] = useState(null)
  const [company, setCompany] = useState(initialCompany)
  const [loading, setLoading] = useState(false)
  const [hasRun, setHasRun] = useState(false)

  const runTwin = async () => {
    if (!company.trim()) return
    setLoading(true)
    const result = await getTwinData([company])
    setData(result)
    setHasRun(true)
    setLoading(false)
  }

  // Auto-run if triggered from Chrome extension
  useEffect(() => {
    if (shouldAutoRun && initialCompany && !hasRun) {
      runTwin()
    }
  }, [shouldAutoRun, initialCompany, hasRun, runTwin])





  if (loading) return (
    <div style={loadingContainer}>
      <div style={loadingSpinner}></div>
      <div style={loadingText}>Loading AI Intelligence...</div>
    </div>
  )

  if (!hasRun && !loading) {
    return (
      <div style={loadingContainer}>
        <h1 style={{ color: "#38bdf8", fontSize: "32px", marginBottom: "12px" }}>
          Enter a company to analyze
        </h1>

        <p style={{ color: "#94a3b8", marginBottom: "32px" }}>
          Example: Vivo, Samsung, Xiaomi, Apple
        </p>

        <div style={{ display: "flex", gap: "12px" }}>
          <input
            value={company}
            onChange={e => setCompany(e.target.value)}
            placeholder="Company name"
            style={{
              padding: "14px 18px",
              width: "320px",
              borderRadius: "12px",
              background: "rgba(0,0,0,0.4)",
              border: "1px solid rgba(56,189,248,0.4)",
              color: "white",
              fontSize: "15px",
              outline: "none"
            }}
          />

          <button
            onClick={runTwin}
            style={{
              padding: "14px 28px",
              borderRadius: "12px",
              background: "linear-gradient(135deg, #38bdf8, #818cf8)",
              color: "#020617",
              fontWeight: "700",
              border: "none",
              cursor: "pointer"
            }}
          >
            Analyze
          </button>
        </div>
      </div>
    )
  }




  const companyKey = company.toLowerCase()
  const vivo = data?.results?.[companyKey]?.agents
  const sourcesByCard = data?.results?.[companyKey]?.sources_by_card || {}

  const behaviorSummary = vivo?.["Competitor Behavior Modeler"]?.summary || ""
  const behaviorPoints = behaviorSummary.split("\n\n")
  if (!vivo) return (
    <div style={loadingContainer}>
      <div style={loadingSpinner}></div>
      <div style={loadingText}>Initializing Digital Twin...</div>
    </div>
  )

  return (
    <div style={mainContainer}>
      <div style={backgroundGradient}></div>

      <div style={contentWrapper}>
        {/* Header */}
        <div style={headerSection}>
          <div style={headerContent}>
            <div style={badge}>AI-Powered Intelligence</div>

            <h1 style={mainTitle}>
              <span style={titleGradient}>{company}</span> Digital Twin
            </h1>

            <p style={subtitle}>
              Advanced competitor analysis powered by multi-agent AI system
            </p>

            {/* 👇 ADD THIS */}
            {!hasRun && (
              <div style={{ marginTop: "32px", display: "flex", justifyContent: "center", gap: "12px" }}>
                <input
                  value={company}
                  onChange={e => setCompany(e.target.value)}
                  placeholder="Enter competitor (e.g. Vivo, Samsung, Xiaomi)"
                  style={{
                    padding: "14px 18px",
                    width: "320px",
                    borderRadius: "12px",
                    background: "rgba(0,0,0,0.4)",
                    border: "1px solid rgba(56,189,248,0.4)",
                    color: "white",
                    fontSize: "15px",
                    outline: "none"
                  }}
                />

                <button
                  onClick={runTwin}
                  style={{
                    padding: "14px 28px",
                    borderRadius: "12px",
                    background: "linear-gradient(135deg, #38bdf8, #818cf8)",
                    color: "#020617",
                    fontWeight: "700",
                    fontSize: "15px",
                    border: "none",
                    cursor: "pointer"
                  }}
                >
                  Analyze
                </button>
              </div>
            )}

          </div>
        </div>

        {/* Executive AI Verdict */}
        <div style={{ marginBottom: "48px" }}>
          <div style={enhancedCard}>
            <div style={cardHeader}>
              <div style={iconWrapper}>
                <span style={icon}>🎯</span>
              </div>
              <h3 style={cardTitle}>Executive AI Verdict</h3>
            </div>

            <div style={cardContent}>
              <p style={{
                fontSize: "18px",
                lineHeight: "1.8",
                color: "#e5e7eb",
                fontWeight: "500"
              }}>
                {data.results[companyKey].final_decision.summary}

              </p>
            </div>
            <SourceLinkIcon sources={sourcesByCard.executive} />
          </div>
        </div>


        {/* Cards Grid */}
        <div style={cardsGrid}>
          {/* Behavior Model */}
          <div style={enhancedCard}>
            <div style={cardHeader}>
              <div style={iconWrapper}>
                <span style={icon}>🧠</span>
              </div>
              <h3 style={cardTitle}>Behavior Model</h3>
            </div>
            <div style={cardContent}>
              <ul style={{ paddingLeft: "20px", display: "flex", flexDirection: "column", gap: "14px" }}>
                {behaviorPoints.map((point, i) => (
                  <li key={i} style={{
                    color: "#cbd5e1",
                    fontSize: "15px",
                    lineHeight: "1.7"
                  }}>
                    {point}
                  </li>
                ))}
              </ul>

            </div>
            <SourceLinkIcon sources={sourcesByCard.behavior} />
          </div>

          {/* Launch Probability */}
          <div style={enhancedCard}>
            <div style={cardHeader}>
              <div style={iconWrapper}>
                <span style={icon}>🚀</span>
              </div>
              <h3 style={cardTitle}>Launch Probability</h3>
            </div>
            <div style={cardContent}>
              <p style={cardText}>{vivo["Launch Probability Engine"]?.summary}</p>
              <div style={chartWrapper}>
                <LaunchChart launches={vivo["Launch Probability Engine"]?.launches} />
              </div>
            </div>
            <SourceLinkIcon sources={sourcesByCard.launch} />
          </div>

          {/* Product Roadmap */}
          <div style={enhancedCard}>
            <div style={cardHeader}>
              <div style={iconWrapper}>
                <span style={icon}>🗺</span>
              </div>
              <h3 style={cardTitle}>Product Roadmap</h3>
            </div>
            <div style={cardContent}>
              <p style={cardText}>{vivo["Product Roadmap Predictor"]?.summary}</p>
              <Roadmap products={vivo["Product Roadmap Predictor"]?.products} />
            </div>
            <SourceLinkIcon sources={sourcesByCard.roadmap} />
          </div>

          {/* Pricing Strategy */}
          <div style={enhancedCard}>
            <div style={cardHeader}>
              <div style={iconWrapper}>
                <span style={icon}>💎</span>
              </div>
              <h3 style={cardTitle}>Pricing Strategy</h3>
            </div>
            <div style={cardContent}>
              <Pricing pricing={vivo["Pricing Strategy Predictor"]} />
            </div>
            <SourceLinkIcon sources={sourcesByCard.pricing} />
          </div>
        </div>
      </div>
    </div>
  )
}

// Styles for Dashboard
const mainContainer = {
  minHeight: "100vh",
  background: "linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)",
  position: "relative",
  overflow: "hidden"
}

const backgroundGradient = {
  position: "absolute",
  top: 0,
  left: 0,
  right: 0,
  height: "600px",
  background: "radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.15), transparent 70%)",
  pointerEvents: "none"
}

const contentWrapper = {
  position: "relative",
  zIndex: 1,
  padding: "48px 32px",
  maxWidth: "1400px",
  margin: "0 auto"
}

const headerSection = {
  marginBottom: "48px",
  textAlign: "center"
}

const headerContent = {
  display: "inline-block"
}

const badge = {
  display: "inline-block",
  padding: "8px 20px",
  background: "rgba(56, 189, 248, 0.1)",
  border: "1px solid rgba(56, 189, 248, 0.3)",
  borderRadius: "50px",
  color: "#38bdf8",
  fontSize: "13px",
  fontWeight: "600",
  letterSpacing: "0.5px",
  marginBottom: "16px",
  textTransform: "uppercase"
}

const mainTitle = {
  fontSize: "56px",
  fontWeight: "800",
  margin: "0 0 12px 0",
  letterSpacing: "-1px",
  color: "#ffffff"
}

const titleGradient = {
  background: "linear-gradient(135deg, #38bdf8 0%, #818cf8 100%)",
  WebkitBackgroundClip: "text",
  WebkitTextFillColor: "transparent",
  backgroundClip: "text"
}

const subtitle = {
  fontSize: "18px",
  color: "#94a3b8",
  margin: 0,
  fontWeight: "400"
}

const cardsGrid = {
  display: "grid",
  gridTemplateColumns: "repeat(auto-fit, minmax(500px, 1fr))",
  gap: "32px"
}

const enhancedCard = {
  background: "rgba(15, 23, 42, 0.6)",
  backdropFilter: "blur(20px)",
  border: "1px solid rgba(255, 255, 255, 0.1)",
  borderRadius: "24px",
  padding: "32px",
  boxShadow: "0 20px 60px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(255, 255, 255, 0.05)",
  transition: "all 0.3s ease",
  position: "relative",
  overflow: "visible"
}

// Source link icon + tooltip styles
const sourceIconWrapper = {
  position: "absolute",
  bottom: "16px",
  right: "16px",
}

const sourceIconButton = {
  background: "rgba(56, 189, 248, 0.15)",
  border: "1px solid rgba(56, 189, 248, 0.4)",
  borderRadius: "8px",
  padding: "4px 8px",
  cursor: "pointer",
  fontSize: "14px",
  color: "#38bdf8",
  lineHeight: 1,
}

const sourceTooltip = {
  position: "absolute",
  bottom: "100%",
  right: 0,
  marginBottom: "6px",
  minWidth: "200px",
  maxWidth: "320px",
  maxHeight: "200px",
  overflowY: "auto",
  background: "rgba(15, 23, 42, 0.98)",
  border: "1px solid rgba(56, 189, 248, 0.4)",
  borderRadius: "12px",
  padding: "12px 14px",
  boxShadow: "0 10px 40px rgba(0, 0, 0, 0.5)",
  zIndex: 100,
}

const sourceTooltipTitle = {
  fontSize: "12px",
  fontWeight: "600",
  color: "#94a3b8",
  marginBottom: "8px",
}

const sourceTooltipList = {
  margin: 0,
  paddingLeft: "16px",
  listStyle: "disc",
}

const sourceTooltipItem = {
  marginBottom: "6px",
  fontSize: "12px",
}

const sourceTooltipLink = {
  color: "#38bdf8",
  textDecoration: "none",
  wordBreak: "break-all",
}

const cardHeader = {
  display: "flex",
  alignItems: "center",
  gap: "16px",
  marginBottom: "24px"
}

const iconWrapper = {
  width: "56px",
  height: "56px",
  background: "linear-gradient(135deg, rgba(56, 189, 248, 0.2), rgba(129, 140, 248, 0.2))",
  borderRadius: "16px",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  border: "1px solid rgba(56, 189, 248, 0.3)"
}

const icon = {
  fontSize: "28px"
}

const cardTitle = {
  fontSize: "24px",
  fontWeight: "700",
  margin: 0,
  color: "#ffffff",
  letterSpacing: "-0.5px"
}

const cardContent = {
  color: "#e2e8f0"
}

const cardText = {
  fontSize: "15px",
  lineHeight: "1.7",
  color: "#cbd5e1",
  marginBottom: "24px"
}

const chartWrapper = {
  marginTop: "24px",
  padding: "20px",
  background: "rgba(0, 0, 0, 0.2)",
  borderRadius: "16px",
  border: "1px solid rgba(255, 255, 255, 0.05)"
}

const loadingContainer = {
  display: "flex",
  flexDirection: "column",
  alignItems: "center",
  justifyContent: "center",
  minHeight: "100vh",
  background: "linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)",
  gap: "24px"
}

const loadingSpinner = {
  width: "60px",
  height: "60px",
  border: "4px solid rgba(56, 189, 248, 0.1)",
  borderTop: "4px solid #38bdf8",
  borderRadius: "50%",
  animation: "spin 1s linear infinite"
}

const loadingText = {
  fontSize: "18px",
  color: "#94a3b8",
  fontWeight: "500"
}

// Styles for LaunchChart
const chartContainer = {
  position: "relative"
}

const legendContainer = {
  display: "flex",
  gap: "24px",
  justifyContent: "center",
  flexWrap: "wrap"
}

const legendItem = {
  display: "flex",
  alignItems: "center",
  gap: "8px"
}

const legendDot = {
  width: "12px",
  height: "12px",
  borderRadius: "50%",
  boxShadow: "0 0 10px currentColor"
}

const legendText = {
  fontSize: "13px",
  color: "#cbd5e1",
  fontWeight: "500"
}

const tooltipStyle = {
  background: "rgba(15, 23, 42, 0.95)",
  border: "1px solid rgba(56, 189, 248, 0.3)",
  borderRadius: "12px",
  padding: "12px 16px",
  boxShadow: "0 10px 40px rgba(0, 0, 0, 0.5)",
  backdropFilter: "blur(10px)"
}

const tooltipTitle = {
  fontSize: "14px",
  fontWeight: "700",
  color: "#ffffff",
  marginBottom: "6px"
}

const tooltipValue = {
  display: "flex",
  alignItems: "center",
  gap: "8px",
  fontSize: "13px"
}

const tooltipLabel = {
  color: "#94a3b8"
}

const tooltipNumber = {
  color: "#38bdf8",
  fontWeight: "700",
  fontSize: "15px"
}

// Styles for Roadmap
const roadmapContainer = {
  display: "flex",
  flexDirection: "column",
  gap: "16px"
}

const productCard = {
  display: "flex",
  background: "rgba(0, 0, 0, 0.2)",
  border: "1px solid rgba(255, 255, 255, 0.08)",
  borderRadius: "16px",
  overflow: "hidden",
  transition: "all 0.3s ease",
  position: "relative"
}

const colorBar = {
  width: "6px",
  minWidth: "6px",
  position: "relative"
}

const productContent = {
  flex: 1,
  padding: "20px 24px"
}

const productHeader = {
  display: "flex",
  justifyContent: "space-between",
  alignItems: "center",
  marginBottom: "12px",
  flexWrap: "wrap",
  gap: "12px"
}

const categoryBadge = {
  display: "flex",
  alignItems: "center",
  gap: "8px",
  padding: "6px 14px",
  background: "rgba(255, 255, 255, 0.05)",
  borderRadius: "8px",
  border: "1px solid rgba(255, 255, 255, 0.1)"
}

const categoryIcon = {
  fontSize: "18px"
}

const categoryTag = {
  fontSize: "13px",
  fontWeight: "700",
  textTransform: "uppercase",
  letterSpacing: "0.5px"
}

const launchWindow = {
  display: "flex",
  alignItems: "center",
  gap: "6px",
  padding: "6px 14px",
  background: "rgba(0, 0, 0, 0.3)",
  borderRadius: "8px",
  border: "1px solid",
  borderColor: "#38bdf8"
}

const calendarIcon = {
  fontSize: "14px"
}

const launchDate = {
  fontSize: "13px",
  fontWeight: "700",
  color: "#38bdf8"
}

const productName = {
  fontSize: "18px",
  fontWeight: "700",
  color: "#ffffff",
  marginBottom: "12px",
  letterSpacing: "-0.3px"
}

const progressBar = {
  height: "6px",
  background: "rgba(255, 255, 255, 0.05)",
  borderRadius: "10px",
  overflow: "hidden",
  position: "relative"
}

const progressFill = {
  height: "100%",
  width: "70%",
  borderRadius: "10px",
  transition: "width 1s ease",
  position: "relative"
}

// Styles for Pricing
const summaryText = {
  fontSize: "15px",
  lineHeight: "1.7",
  color: "#cbd5e1",
  marginBottom: "32px",
  padding: "16px 20px",
  background: "rgba(56, 189, 248, 0.05)",
  borderRadius: "12px",
  borderLeft: "3px solid #38bdf8"
}

const sectionDivider = {
  height: "1px",
  background: "linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent)",
  margin: "32px 0"
}

const strategiesGrid = {
  display: "grid",
  gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
  gap: "24px",
  marginBottom: "32px"
}

const strategyCard = {
  background: "rgba(0, 0, 0, 0.2)",
  border: "1px solid rgba(255, 255, 255, 0.08)",
  borderRadius: "16px",
  padding: "24px",
  transition: "all 0.3s ease"
}

const strategyHeader = {
  display: "flex",
  alignItems: "center",
  gap: "12px",
  marginBottom: "20px"
}

const iconBadgeGreen = {
  width: "44px",
  height: "44px",
  background: "linear-gradient(135deg, rgba(34, 197, 94, 0.2), rgba(34, 197, 94, 0.1))",
  borderRadius: "12px",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  border: "1px solid rgba(34, 197, 94, 0.3)"
}

const iconBadgeRed = {
  width: "44px",
  height: "44px",
  background: "linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(239, 68, 68, 0.1))",
  borderRadius: "12px",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  border: "1px solid rgba(239, 68, 68, 0.3)"
}

const iconBadgeBlue = {
  width: "44px",
  height: "44px",
  background: "linear-gradient(135deg, rgba(56, 189, 248, 0.2), rgba(56, 189, 248, 0.1))",
  borderRadius: "12px",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  border: "1px solid rgba(56, 189, 248, 0.3)"
}

const iconLarge = {
  fontSize: "22px"
}

const iconMedium = {
  fontSize: "20px"
}

const strategyTitle = {
  margin: 0,
  fontSize: "18px",
  fontWeight: "700",
  color: "#ffffff",
  letterSpacing: "-0.3px"
}

const priceList = {
  display: "flex",
  flexDirection: "column",
  gap: "12px"
}

const priceItem = {
  display: "flex",
  justifyContent: "space-between",
  alignItems: "center",
  padding: "12px 16px",
  background: "rgba(255, 255, 255, 0.03)",
  borderRadius: "10px",
  border: "1px solid rgba(255, 255, 255, 0.05)",
  transition: "all 0.2s ease"
}

const priceItemLabel = {
  fontSize: "14px",
  fontWeight: "600",
  color: "#e2e8f0"
}

const priceItemValueGreen = {
  fontSize: "14px",
  fontWeight: "700",
  color: "#22c55e",
  padding: "4px 12px",
  background: "rgba(34, 197, 94, 0.1)",
  borderRadius: "6px"
}

const priceItemValueRed = {
  fontSize: "14px",
  fontWeight: "700",
  color: "#ef4444",
  padding: "4px 12px",
  background: "rgba(239, 68, 68, 0.1)",
  borderRadius: "6px"
}

const discountSection = {
  marginTop: "32px"
}

const discountHeader = {
  display: "flex",
  alignItems: "center",
  gap: "12px",
  marginBottom: "20px"
}

const discountTitle = {
  margin: 0,
  fontSize: "18px",
  fontWeight: "700",
  color: "#ffffff",
  letterSpacing: "-0.3px"
}

const discountGrid = {
  display: "grid",
  gap: "12px"
}

const discountCard = {
  background: "rgba(0, 0, 0, 0.2)",
  border: "1px solid rgba(56, 189, 248, 0.2)",
  borderRadius: "12px",
  padding: "16px 20px",
  transition: "all 0.2s ease",
  borderLeft: "3px solid #38bdf8"
}

const discountPeriod = {
  fontSize: "16px",
  fontWeight: "700",
  color: "#ffffff",
  marginBottom: "8px"
}

const discountDetails = {
  display: "flex",
  gap: "12px",
  flexWrap: "wrap"
}

const discountType = {
  fontSize: "13px",
  color: "#38bdf8",
  padding: "4px 12px",
  background: "rgba(56, 189, 248, 0.1)",
  borderRadius: "6px",
  fontWeight: "600"
}

const discountImpact = {
  fontSize: "13px",
  color: "#cbd5e1",
  padding: "4px 12px",
  background: "rgba(255, 255, 255, 0.05)",
  borderRadius: "6px",
  fontWeight: "500"
}