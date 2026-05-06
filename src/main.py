from __init__ import logger
from config import CFG
from contextlib import asynccontextmanager
from datetime import datetime
import fastapi
from fastapi import FastAPI, HTTPException, Response
import io
import os
from pydantic import BaseModel
import scipy.io.wavfile as wavfile
from pocket_tts import TTSModel

class AudioRequest(BaseModel):
    text: str
    voice_name: str     = CFG.DEFAULT_VOICE
    sample_rate: int    = CFG.SAMPLE_RATE  # Default to standard for pocket_tts if not specified in model
    # save_audio:bool     = False
    language: str       = CFG.DEFAULT_LANG

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    logger.info("Loading Pocket TTS model...")
    try:
        # Load the model and store it in app.state
        app.state.tts_model = TTSModel.load_model(language=CFG.DEFAULT_LANG)
        logger.info(f"Model loaded. Sample rate: {app.state.tts_model.sample_rate}")
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        # Note: Exceptions here will prevent the server from starting
        raise e 
    
    yield

# Initialize FastAPI
app = FastAPI(title="PocketTTS API", lifespan=lifespan)

@app.post("/generate-audio")
async def generate_audio_endpoint(request: AudioRequest):
    if app.state.tts_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet (startup failed)")
    
    if request.language != CFG.DEFAULT_LANG:
        app.state.tts_model = TTSModel.load_model(language=request.language)
        
    try:

        # Get the voice state using the name provided by pocket_tts
        logger.info(f"Fetching voice: {request.voice_name}")
        voice_state = app.state.tts_model.get_state_for_audio_prompt(request.voice_name)

        if not voice_state:
            raise HTTPException(status_code=400, detail=f"Voice '{request.voice_name}' not found or invalid.")

        # Generate Audio (Tensor)
        # logger.info(f"Generating audio for text: {request.text[:50]}...")
        audio_tensor = app.state.tts_model.generate_audio(voice_state, request.text)

        # Convert Tensor to PCM Bytes directly without writing to disk
        pcm_data = audio_tensor.numpy()
        sample_rate = app.state.tts_model.sample_rate
        
        filename = f"output_{datetime.now().strftime('%Y%m%d_%H_%M_%S')}.wav"
        file_path = os.path.join(CFG.OUTPUT_DATA_DIR, filename)
    
        wavfile.write(file_path, sample_rate, pcm_data)

        logger.info("Successfully generated audio")

        out = fastapi.responses.FileResponse(
            path=file_path, 
            filename=filename,
            media_type="audio/wav", 
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
        return out          
    
    except Exception as e:
        logger.error(f"Error generation: {e}")
        raise HTTPException(status_code=500, detail=f"Error encoding audio: {str(e)}")

@app.get("/static/{path:path}")
async def serve_static(path: str):
    """Endpoint to serve files from the outputs directory directly."""
    file_path = os.path.join(CFG.OUTPUT_DATA_DIR, path)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
        
    with open(file_path, "rb") as f:
        return Response(content=f.read(), media_type="audio/wav")

# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Health check endpoint. 
    Returns 200 OK if the process is running and (optionally) if the model is loaded.
    """
    status = "healthy"
    model_status = "loading..."
    
    if app.state.tts_model is not None:
        model_status = "ready"
        status = "healthy"
    else:
        # If model hasn't loaded yet (first few seconds), we still return 200
        # so Docker doesn't restart the container, but the frontend might warn.
        status = "healthy" 

    return {
        "status": status, 
        "model_status": model_status,
        "timestamp": datetime.now().isoformat()
    }
if __name__ == "__main__":
    import uvicorn
    # Run locally for testing first
    uvicorn.run(app, host="0.0.0.0", port=CFG.API_PORT)
