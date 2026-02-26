# TruthLens: Real-Time Multi-Modal AI Fact-Check Engine
> **Verify anything. Instantly. Source-backed.**

TruthLens is a professional-grade browser extension engineered to restore trust in the digital age. Unlike static AI models, TruthLens utilizes a sophisticated **5-stage "Search-Before-Talk" pipeline** that cross-references viral claims, social media posts, and news headlines against global fact-check archives and live investigative results in real-time.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[User Input: Text/Screenshot/Audio] --> B{Stage 0: The Atomizer}
    B -->|Extract Atomic Claims| C[Stage 1: The Gatekeeper]
    C -->|Blacklist/Satire Check| D[Stage 2: The Archives]
    D -->|Google Fact Check API| E[Stage 3: The Newsroom]
    E -->|Tavily/Exa Live Search| F[Stage 4: The Judge]
    F -->|Temporal Synthesis| G[Final Verdict UI]
```

---

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python), WebSockets, Pydantic.
- **AI Models**: Groq (Llama 3.3 70B), Llama 3.2 Vision, Whisper-large-v3.
- **Search Engines**: Tavily AI, Exa Neural Search, Google Fact Check API.
- **Frontend**: JavaScript (Manifest V3), Chrome Context Menus, Tab Capture.

---

## 🚀 Installation & Setup

### 1. Backend Setup
```bash
cd TruthLens-Extention
pip install -r requirements.txt
```

**Configure API Keys**:
Create or update your environment variables:
- `GROQ_API_KEY`
- `EXA_API_KEY`
- `GOOGLE_API_KEY`
- `TAVILY_API_KEY`

Run the server:
```bash
python server.py
```

### 2. Extension Setup
1.  Open Chrome and go to `chrome://extensions`.
2.  Enable **Developer Mode**.
3.  Click **Load Unpacked** and select the `TruthLens-Extention` folder.

---

## 📽️ Live Demo & Presentation

### 1. Working Video Demo
*[Insert Link to Loom/YouTube Demo Here]*  
> [!TIP]
> **What to look for in the demo**:
> - **Smart Screenshot**: Verifying a headline from an image.
> - **Social Lens**: The "Verify" icon appearing on Twitter posts.
> - **Direct Selection**: Highlighting text and verifying via context menu.

### 2. Live Backend API
If you have the extension installed, you can point it to our live backend:
`https://your-deployed-backend-url.com`

---

## 🚀 Key Features

- **🔍 Smart Context Menu**: Right-click any text or link to instantly verify it.
- **🐦 Social Media Integration**: Adds a "Verify" lens icon directly to Twitter/X posts and WhatsApp messages.
- **📸 Smart Screenshot**: Capture and crop specific areas of the screen (e.g., news headlines in images) for analysis.
- **🧠 "Search-Before-Talk" Architecture**: Does not rely solely on LLM training data. It searches the ground truth first.

---

## 🏗️ The 5-Stage Verification Pipeline

TruthLens runs a sophisticated Python backend (`TruthLensEngine`) that isolates every request to prevent data contamination.

1.  **Stage 0: "The Atomizer" (Claim Extraction)**
    *   Uses Groq (Llama 3) to convert raw text into "Atomic Checkable Claims".
    *   *Example*: "He died today" -> "Ajit Pawar died in Baramati on Jan 28, 2026."
    
2.  **Stage 1: "The Gatekeeper" (Credibility Check)**
    *   Instantly flags known satire sites (*The Onion, The Fauxy*) or blacklisted domains using `sources.json`.
    
3.  **Stage 2: "The Archives" (Google Fact Check)**
    *   Queries the **Google Fact Check Tools API** for existing expert verifications.
    
4.  **Stage 3: "The Newsroom" (Live Triangulation)**
    *   Uses **Tavily API** (Advanced Search) to fetch real-time news from reputable sources (Reuters, PIB, etc.) to handle breaking news.
    
5.  **Stage 4: "The Judge" (Temporal Synthesis)**
    *   Comparing Archive vs. Live evidence.
    *   **Temporal Grounding**: If an old fact-check says "False" but new live reporting confirms the event, the "True" verdict wins.

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.9+
- Google Chrome (or Chromium-based browser)

### 1. Backend Setup
Navigate to the extension directory:
```bash
cd TruthLens-Extention
```

Install dependencies:
```bash
pip install fastapi uvicorn groq requests
```

**Configure API Keys**:
Open `server.py` and ensure the keys are set (or set them as Environment Variables):
- `GROQ_API_KEY`: For Llama 3 intelligence.
- `GOOGLE_API_KEY`: For Google Fact Check Tools.
- `TAVILY_API_KEY`: For Live Web Search.

Run the server:
```bash
python server.py
# Server runs on http://localhost:8000
```

### 2. Extension Setup
1.  Open Chrome and go to `chrome://extensions`.
2.  Enable **Developer Mode** (top right toggle).
3.  Click **Load Unpacked**.
4.  Select the `TruthLens-Extention` folder.

---

## 📂 Project Structure

- `manifest.json`: Extension configuration (Manifest V3).
- `popup.html/.js`: The extension UI.
- `content.js`: Handles page interaction.
- `social_overlay.js`: Injects icons into Twitter/WhatsApp.
- `server.py`: The FastAPI Backend (The Brain).
- `sources.json`: Dictionary of Trusted, Blacklisted, and Satire domains.

## 🤝 Contributing
Feel free to open issues or PRs.
