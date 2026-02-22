
# WAH_INNOFUSION
SRIB-PRISM Program

# Samsung-final Project Setup Guide

A comprehensive guide for setting up and running the Samsung-final multi-service application ecosystem.

## Demo Video

📹 **Watch the demo video and documentations are present here:** [Google Drive Demo Video](https://drive.google.com/drive/folders/1UHpucJ-Mwp4BdEAOETkDS2R6bQ7u1jiA?usp=sharing)

## Prerequisites

- **Python 3.10.x or 3.11.x** (Required - other versions may cause compatibility issues)
- **Node.js and npm** (Required for Digital Twin frontend)
- uv package manager
- Chrome/Edge browser (for extension)
- Git

## Verify Python Version

Before proceeding, verify your Python version:
```bash
python --version
```

**Expected output:** `Python 3.10.x` or `Python 3.11.x`

If you have a different version, please install Python 3.10 or 3.11 from [python.org](https://www.python.org/downloads/)

## Initial Setup

### 1. Clone and Navigate to Project
```bash
cd WAH
```

### 2. Create Virtual Environment

**Important:** Use Python 3.10.x or 3.11.x for the virtual environment
```bash
# If you have multiple Python versions, specify the correct one:
python3.10 -m venv venv
# or
python3.11 -m venv venv

# If Python 3.10/3.11 is your default:
python -m venv venv
```

### 3. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Verify the virtual environment is using the correct Python version:**
```bash
python --version
```

### 4. Install Python Dependencies
```bash
# Install CrewAI and tools
uv pip install crewai
uv pip install 'crewai[tools]'

# Verify uv tools
uv tool list

# Install FastAPI and Uvicorn
python -m pip install fastapi uvicorn

# Install PyYAML
pip install pyyaml

# Install LiteLLM
pip install litellm
```

## Project Structure

After completing the initial setup (virtual environment and dependencies), you'll need to configure the project structure:

```
WAH/
├── customer_intelligence/
│   ├── frontend/
│   ├── src/
│   └── .env          ← Place .env file here
├── digital_twin/
│   ├── frontend/
│   ├── twin/
│   │   ├── knowledge/
│   │   └── src/
│   └── .env          ← Place .env file here
├── self_feedback/
│   ├── frontend/
│   ├── knowledge/
│   ├── src/
│   └── .env          ← Place .env file here
├── war_simulation/
│   ├── frontend/
│   ├── knowledge/
│   ├── src/
│   └── .env          ← Place .env file here
├── competitor_analysis/
│   ├── frontend/
│   ├── knowledge/
│   ├── src/
│   └── .env          ← Place .env file here
├── chrome-extension/
├── rapidapi_agent/   ← NEW: Live Intelligence Backend
│   ├── main.py       ← FastAPI Server
│   ├── enrich.py     ← Classification & Tool Routing
│   ├── tools/        ← Individual API Handlers
│   └── .env          ← API Keys for Live Data
├── shared/
│   └── rapidapi_widget.js ← Frontend popup widget
├── run_all.py
└── README.md
```

---

## ⚡ RapidAPI Live Intelligence Agent

The Live Intelligence Agent is a specialized service that enriches every dashboard card with real-time signals from 14+ global APIs (Jobs, News, Reddit, GitHub, Patents, social sentiment, etc.).

### Key Features:
- **Card-Type Sensing:** Automatically classifies cards (Hiring, Strategy, Risk, Innovation, etc.) to fetch the most relevant data.
- **Smart Fallbacks:** If no RapidAPI key is provided, the agent uses free, keyless APIs (Wikipedia, HackerNews, Reddit, DuckDuckGo) to provide live results regardless.
- **Centered UI:** A sleek, centered popup UI with smooth animations and dark overlay.

### Integrated Tools:
| Category | Primary APIs | Free/No-Key Fallback |
|----------|--------------|----------------------|
| **Hiring** | JSearch, LinkedIn | HackerNews, Mock Jobs |
| **Social** | Reddit, Google Trends | DuckDuckGo News |
| **Innovation**| USPTO PatentsView | GitHub, HackerNews |
| **Strategy** | News, Ad Library | Google Trends, HN |
| **Market** | Alpha Vantage | Wikipedia, Web Traffic |
| **Dev Signal**| GitHub REST | Organic Repo Stats |
| **Traffic** | SimilarWeb | OpenPageRank |
| **Sentiment** | Reddit, Trends | DuckDuckGo Search |

---

## Environment Configuration

Each service requires its own `.env` file with specific configuration. Create a `.env` file in each directory as shown below.

### 1. Customer Service Environment

**Location:** `customer_intelligence/.env`

```env
MODEL=groq/llama-3.1-8b-instant
GROQ_API_KEY=your_groq_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

**How to place:**
- Navigate to the `customer_intelligence/` folder (same level as `frontend/` and `src/`)
- Create a new file named `.env`
- Copy and paste the above content
- Replace `your_groq_api_key_here` and `your_serper_api_key_here` with your actual API keys

---

### 2. Digital Twin Environment

**Location:** `digital_twin/.env`

```env
GROQ_API_KEY=your_groq_api_key_here
SERPER_API_KEY=your_serper_api_key_here
GROQ_API_BASE=https://api.groq.com/openai/v1
GROQ_MODEL_NAME=llama-3.1-8b-instant
```

**How to place:**
- Navigate to the `digital_twin/` folder (same level as `frontend/` and `twin/`)
- Create a new file named `.env`
- Copy and paste the above content
- Replace `your_groq_api_key_here` and `your_serper_api_key_here` with your actual API keys

---

### 3. Feedback Crew Environment

**Location:** `self_feedback/.env`

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL_NAME=llama-3.3-70b-versatile
GROQ_API_BASE=https://api.groq.com/openai/v1
SERPER_API_KEY=your_serper_api_key_here
```

**How to place:**
- Navigate to the `self_feedback/` folder (same level as `frontend/`, `knowledge/`, and `src/`)
- Create a new file named `.env`
- Copy and paste the above content
- Replace `your_groq_api_key_here` and `your_serper_api_key_here` with your actual API keys

---

### 4. war_simulation Environment

**Location:** `war_simulation/.env`

```env
MODEL=groq/llama-3.1-8b-instant
GROQ_API_KEY=your_groq_api_key_here
```

**How to place:**
- Navigate to the `war_simulation/` folder (same level as `frontend/`, `knowledge/`, and `src/`)
- Create a new file named `.env`
- Copy and paste the above content
- Replace `your_groq_api_key_here` with your actual API key

---

### 5. Samsung Prism Environment

**Location:** `competitor_analysis/.env`

```env
GROQ_API_KEY=your_groq_api_key_here
```

**How to place:**
### 6. RapidAPI Agent Environment

**Location:** `rapidapi_agent/.env`

```env
RAPIDAPI_KEY=your_rapidapi_key_here

```

**How to place:**
- Create a `.env` file inside `rapidapi_agent/`
- Get a **RapidAPI Key** from [RapidAPI.com](https://rapidapi.com/) (recommend "JSearch" and "Real-Time News Data" APIs).
- If keys are missing, the agent will gracefully fallback to free sources.

---

### API Keys Required

To run this project, you'll need at least:
1. **GROQ API Key**: [console.groq.com](https://console.groq.com)
2. **SERPER API Key**: [serper.dev](https://serper.dev)
3. **RapidAPI Key**: (Optional but Recommended) [rapidapi.com](https://rapidapi.com)

**Important:** Keep your API keys secure and never commit them to version control.

## Running the Application

### Method 1: Run All Services at Once (Recommended)

From the root directory (`WAH/`), run:

```bash
python run_all.py
```

This command will automatically start all five services on their respective ports:
- customer_intelligence: `http://localhost:8000`
- Digital Twin: `http://localhost:8001`
- Feedback Crew: `http://localhost:8002`
- war_simulation: `http://localhost:8003`
- Samsung Prism: `http://localhost:8004`
- RapidAPI Agent: `http://localhost:8010`

### Method 2: Run Services Individually (Alternative)

If you prefer to run services separately, open individual terminal windows for each:

#### Service 1: customer_intelligence (Port 8000)
```bash
cd customer_intelligence/src
uvicorn customer_intelligence.backend.app:app --reload --port 8000
```

#### Service 2: Digital Twin (Port 8001)
```bash
cd digital_twin/src/
uvicorn twin.backend.api:app --port 8001
```

#### Service 3: Feedback Crew (Port 8002)
```bash
cd self_feedback/src/
uvicorn new_crew.backend.app:app --port 8002
```

#### Service 4: war_simulation (Port 8003)
```bash
cd war_simulation/src
uvicorn backend.app:app --reload --port 8003
```

#### Service 5: Samsung Prism (Port 8004)
```bash
cd competitor_analysis/src/
uvicorn competitor_analysis.backend.app:app --reload --port 8004
```

## Digital Twin Frontend Setup

The Digital Twin service requires a separate Node.js frontend. Follow these steps:

### 1. Install Node Dependencies

Open a **new terminal window** (keep the Python services running) and navigate to the Digital Twin frontend:

```bash
cd digital_twin/frontend
```

Install dependencies:

```bash
npm install
```

### 2. Start the Frontend

After installation completes, start the development server:

```bash
npm start
```

The frontend should open automatically in your browser at `http://localhost:3000` (or another port if 3000 is occupied).

**Keep this terminal window open** to maintain the frontend server.

## Chrome Extension Setup

**Prerequisites:** Before setting up the Chrome extension, ensure:
1. All backend services are running (`python run_all.py`)
2. Digital Twin frontend is running (`npm start`)

### Installation Steps

1. Open Chrome or Edge browser
2. Navigate to `chrome://extensions/`
3. Enable **"Developer mode"** (toggle in the top right corner)
4. Click **"Load unpacked"** button
5. Navigate to and select the extension folder:
   ```
   WAH/chrome-extension
   ```

6. The Samsung extension icon should now appear in your browser toolbar

### Using the Extension

1. Ensure all services are running:
   - Backend services: `python run_all.py`
   - Digital Twin frontend: `npm start`
2. Click the Samsung extension icon in your browser toolbar
3. The extension will communicate with the backend services on ports 8000-8004

### Reloading the Extension

If you make changes to the extension:
1. Go to `chrome://extensions/`
2. Find the Samsung extension
3. Click the **reload icon** (circular arrow) to refresh the extension

## Complete Startup Checklist

Follow this order to start the entire application:

- [ ] **Step 1:** Verify Python 3.10/3.11 is installed (`python --version`)
- [ ] **Step 2:** Activate virtual environment (`venv\Scripts\activate` or `source venv/bin/activate`)
- [ ] **Step 3:** Verify all `.env` files are configured with API keys
- [ ] **Step 4:** Start all backend services (`python run_all.py`). This includes the RapidAPI Agent on port 8010.
- [ ] **Step 5:** Open new terminal, navigate to `digital_twin/frontend`
- [ ] **Step 6:** Install Node dependencies (`npm install`) - only needed first time
- [ ] **Step 7:** Start Digital Twin frontend (`npm start`)
- [ ] **Step 8:** Load Chrome extension (only needed first time, or click reload if already installed)
- [ ] **Step 9:** Click the ⚡ icon on any dashboard card to see Live Intelligence!

## Service Endpoints

| Service | Port | URL | Status Endpoint |
|---------|------|-----|----------------|
| customer_intelligence | 8000 | http://localhost:8000 | http://localhost:8000/docs |
| Digital Twin | 8001 | http://localhost:8001 | http://localhost:8001/docs |
| Feedback Crew | 8002 | http://localhost:8002 | http://localhost:8002/docs |
| war_simulation | 8003 | http://localhost:8003 | http://localhost:8003/docs |
| Samsung Prism | 8004 | http://localhost:8004 | http://localhost:8004/docs |
| RapidAPI Agent | 8010 | http://localhost:8010 | http://localhost:8010/docs |
| Digital Twin Frontend | 3000 | http://localhost:3000 | N/A |

## Troubleshooting

### Python Version Issues
- **Critical:** This project requires Python 3.10.x or 3.11.x
- If you have Python 3.12+ or 3.9-, some dependencies may fail
- To check your version: `python --version`
- To use a specific Python version for venv: `python3.10 -m venv venv`

### Environment Variable Issues
- Ensure `.env` files are created in the correct directories (root of each service folder)
- Verify API keys are correctly copied without extra spaces
- On Windows, ensure file is named `.env` not `.env.txt`
- Check that `.env` files are not committed to Git (should be in `.gitignore`)

### Virtual Environment Issues
- Ensure Python is added to your system PATH
- Try recreating the virtual environment if activation fails
- Verify the venv is using the correct Python version after activation

### Port Conflicts
- If ports are already in use, you'll see an error when running `python run_all.py`
- Check running processes: `netstat -ano | findstr :<PORT>` (Windows) or `lsof -i :<PORT>` (macOS/Linux)
- Kill conflicting processes or modify port numbers in the service configurations

### Module Not Found Errors
- Verify virtual environment is activated (you should see `(venv)` in your terminal prompt)
- Reinstall dependencies using the commands in the setup section
- Ensure you're using Python 3.10.x or 3.11.x

### Node.js/npm Issues
- Verify Node.js is installed: `node --version` and `npm --version`
- If `npm install` fails, try deleting `node_modules/` and `package-lock.json`, then run `npm install` again
- Ensure you're in the correct directory: `digital_twin/frontend`

### Extension Not Loading
- Ensure Developer mode is enabled in `chrome://extensions/`
- Check browser console for errors (Press F12)
- Verify the extension folder path is correct
- Ensure all backend services are running before using the extension
- Try removing and re-adding the extension if it's not working

### Services Not Starting
- Verify all `.env` files are present and correctly configured
- Check that no other applications are using ports 8000-8004
- Look at the terminal output for specific error messages
- Ensure all Python dependencies are installed in the virtual environment

## Development Notes

- All backend services use `--reload` flag for hot-reloading during development
- The `run_all.py` script starts all services simultaneously for convenience
- Keep separate terminal windows for backend services and frontend for better log visibility
- Monitor service logs for errors and debugging information
- **Always verify Python version before starting:** `python --version`
- The Digital Twin frontend hot-reloads automatically when you make changes
- API documentation is available at each service's `/docs` endpoint (FastAPI auto-generated)

## Project Architecture

### Backend Services
- **customer_intelligence Service:** Handles customer-related operations and queries
- **Digital Twin:** Creates and manages digital twin representations
- **Feedback Crew:** Processes and analyzes user feedback
- **war_simulation:** Handles final processing and validation
- **Samsung Prism:** Core Samsung-specific functionality

### Frontend
- **Digital Twin Frontend:** React-based interface for digital twin visualization and interaction

### Chrome Extension
- Browser-based interface for seamless integration with web browsing experience
- Communicates with all backend services for comprehensive functionality

## Security Best Practices

1. **Never commit `.env` files** to version control
2. **Keep API keys secure** and rotate them periodically
3. **Use environment-specific configurations** for development, staging, and production
4. **Limit API key permissions** to only what's necessary for each service
5. **Monitor API usage** to detect unusual activity

## Support and Contact

For issues, questions, or contributions:
- Check the troubleshooting section above
- Review service logs for specific error messages
- Contact the development team with detailed error descriptions
- Refer to individual service documentation for advanced configuration

---

**Last Updated:** January 2026  
**Python Version Required:** 3.10.x or 3.11.x  
**Node.js Required:** Latest LTS version recommended  
**Supported Browsers:** Chrome, Edge (Chromium-based)


