const statusDiv = document.getElementById("status");

/**
 * Show status message
 */
function showStatus(message, type = 'info') {
  statusDiv.className = `status ${type}`;
  statusDiv.innerHTML = message;
}

/**
 * Frontend paths for each crew
 */
const CREW_FRONTENDS = {
  customer: "file:///D:/SAMSUNG/WAH/customer_intelligence/frontend/index.html",
  feedback: "file:///D:/SAMSUNG/WAH/self_feedback/frontend/index.html",
  one_last_time: "file:///D:/SAMSUNG/WAH/war_simulation/frontend/index.html",
  samsung: "file:///D:/SAMSUNG/WAH/competitor_analysis/frontend/index.html",
  digital_twin: "http://localhost:3000" // React app
};

/**
 * Button click handlers
 */
document.querySelectorAll(".crew-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const crew = btn.dataset.crew;
    const frontendPath = CREW_FRONTENDS[crew];
    
    if (!frontendPath) {
      showStatus(`❌ No frontend available for ${crew}`, "error");
      return;
    }

    showStatus('<span class="spinner"></span>Opening ' + crew.replace(/_/g, ' ') + '...', "loading");
    
    // Open the frontend in a new tab
    chrome.tabs.create({ url: frontendPath }, (tab) => {
      if (chrome.runtime.lastError) {
        showStatus("❌ Error: Enable 'Allow access to file URLs' in extension settings", "error");
      } else {
        showStatus("✅ " + crew.replace(/_/g, ' ') + " opened!", "success");
      }
    });
  });
});

// Initialize status
showStatus("Ready to launch crews!", "success");
