from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from services.downloader import DownloaderService
from services.gemini_service import GeminiService
from services.video_processor import VideoProcessor
import os
import json

app = FastAPI(title="ViralCut API")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

gemini_service = GeminiService()
video_processor = VideoProcessor()

@app.get("/")
async def health_check():
    return {"status": "online", "message": "ViralCut API is running"}

class AnalyzeRequest(BaseModel):
    url: str

@app.post("/analyze")
async def analyze_video(request: AnalyzeRequest):
    try:
        # 1. Download Video
        video_info = DownloaderService.download_video(request.url)
        
        # 2. Analyze with Gemini 2.0
        analysis_raw = await gemini_service.analyze_video(video_info["path"])
        
        # 3. Parse Analysis (Gemini returns text, we need to handle potential JSON formatting)
        # Note: In a production app, we'd use a more robust parser or structured output.
        
        return {
            "video_info": video_info,
            "analysis": analysis_raw
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ProcessRequest(BaseModel):
    video_path: str
    clips: list  # List of clips from the analysis

@app.post("/process-clips")
async def process_clips(request: ProcessRequest):
    try:
        processed_clips = []
        for i, clip in enumerate(request.clips):
            output_name = f"clip_{i}_{os.path.basename(request.video_path)}"
            output_path = os.path.join("downloads", output_name)
            
            video_processor.process_clip(
                request.video_path,
                output_path,
                clip["start"],
                clip["duration"]
            )
            processed_clips.append({
                "title": clip.get("title", f"Clip {i}"),
                "path": output_path
            })
            
        return {"processed_clips": processed_clips}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
