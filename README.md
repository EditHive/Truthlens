# TruthLens: Real-Time Multi-Modal AI Fact-Check Engine

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95%2B-00k96.svg)
![Chrome](https://img.shields.io/badge/Chrome-Extension-orange.svg)

> **Verify anything. Instantly. Source-backed.**

TruthLens is a professional-grade browser extension engineered to restore trust in the digital age. Unlike generic AI wrappers, TruthLens utilizes a sophisticated **5-stage "Search-Before-Talk" pipeline** that cross-references viral claims, social media posts, and news headlines against global fact-check archives and live investigative results in real-time.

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

- **Backend**: FastAPI (Python), WebSockets, Pydantic (Modular Architecture).
- **AI Models**: Groq (Llama 3.3 70B), Llama 3.2 Vision, Whisper-large-v3.
- **Search Engines**: Tavily AI, Exa Neural Search, Google Fact Check API.
- **Frontend**: JavaScript (Manifest V3), Chrome Context Menus, Tab Capture.

---

## 📂 Project Structure

```text
.
├── backend/                # FastAPI Modular Backend
│   ├── app/
│   │   ├── main.py         # API Routes & WebSockets
│   │   ├── engine.py       # Core Verification Logic
│   │   └── models.py       # Pydantic Schemas
│   ├── Dockerfile          # Containerization
│   ├── pyproject.toml      # Build Configuration
│   └── requirements.txt    # Python Dependencies
├── extension/              # Chrome Extension (Manifest V3)
│   ├── utils/              # Helper Scripts (Readability.js)
│   ├── manifest.json       # Extension Configuration
│   └── [UI/Logic Files]    # popup.js, background.js, etc.
├── docs/                   # Documentation & Backups
└── LICENSE                 # MIT License
```

---

## 🚀 Installation & Setup

### 1. Backend Setup (Local)
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure API Keys**: Set the following environment variables:
   `GROQ_API_KEY`, `EXA_API_KEY`, `GOOGLE_API_KEY`, `TAVILY_API_KEY`.
4. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### 2. Backend Setup (Docker)
```bash
docker build -t truthlens-backend .
docker run -p 8000:8000 --env-file .env truthlens-backend
```

### 3. Extension Setup
1. Open Chrome and go to `chrome://extensions`.
2. Enable **Developer Mode**.
3. Click **Load Unpacked** and select the `extension/` folder in this repository.

---

## 📽️ Live Demo & Presentation

### 1. Working Video Demo
*[Insert Link to Loom/YouTube Demo Here]*

---

## ⚖️ License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
