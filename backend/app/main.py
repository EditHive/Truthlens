import os
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
from exa_py import Exa
from .models import AnalyzeRequest
from .engine import TruthLensEngine

# API Keys
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
EXA_API_KEY = os.environ.get("EXA_API_KEY")

app = FastAPI(title="TruthLens API", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Clients
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
exa = Exa(api_key=EXA_API_KEY) if EXA_API_KEY else None

@app.post("/analyze")
async def analyze_text(request: AnalyzeRequest):
    engine = TruthLensEngine(client, exa)
    return await engine.run_pipeline(request.text, request.source_url)

@app.post("/analyze-image")
async def analyze_image(request: Request):
    data = await request.json()
    image_data = data.get("image")
    if not image_data: raise HTTPException(status_code=400, detail="No image provided")
    engine = TruthLensEngine(client, exa)
    return await engine.analyze_image(image_data)

@app.post("/analyze-audio")
async def analyze_audio(file: UploadFile = File(...)):
    engine = TruthLensEngine(client, exa)
    audio_content = await file.read()
    transcription = await engine.transcribe_audio(audio_content)
    result = await engine.run_pipeline(transcription, source_url="Audio Transcription")
    result["transcription_snippet"] = transcription[:200]
    return result

@app.websocket("/ws/live-monitor")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    engine = TruthLensEngine(client, exa)
    try:
        while True:
            data = await websocket.receive_bytes()
            temp_file = f"live_chunk_{id(websocket)}.webm"
            transcription = await engine.transcribe_audio(data, temp_file)
            if len(transcription.strip()) > 5:
                await websocket.send_json({"status": "processing", "text": transcription})
                result = await engine.run_pipeline(transcription, source_url="Live Stream")
                await websocket.send_json({
                    "status": "complete", "text": transcription,
                    "verdict": result.get("verdict"), "score": result.get("score"),
                    "reasoning": result.get("reasoning")
                })
    except WebSocketDisconnect: pass
    except Exception as e: print(f"WS Error: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
