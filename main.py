import os
import uuid
import shutil
import subprocess
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp

from fastapi.staticfiles import StaticFiles

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DOWNLOADS_DIR = "downloads"
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

# ... (API routes remain unchanged) ...



class UrlRequest(BaseModel):
    url: str
    format: str = "mp3"
    quality: str = "best" # best, 1080p, 720p, 480p, 360p

def cleanup_file(path: str):
    """Deletes a file after a delay or task completion."""
    try:
        if os.path.exists(path):
            os.remove(path)
            print(f"Deleted temporary file: {path}")
    except Exception as e:
        print(f"Error deleting file {path}: {e}")

def get_ffmpeg_path():
    """Checks if ffmpeg is available in system PATH."""
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return "ffmpeg"
    except (FileNotFoundError, subprocess.CalledProcessError):
        # You might want to handle this more gracefully or return None
        return None

@app.post("/extract-from-url")
def extract_from_url(request: UrlRequest):
    try:
        url = request.url
        requested_format = request.format.lower()
        quality_setting = request.quality
        
        if requested_format not in ["mp3", "wav", "m4a", "flac", "mp4"]:
            requested_format = "mp3"

        file_id = str(uuid.uuid4())
        output_template = os.path.join(DOWNLOADS_DIR, f"{file_id}.%(ext)s")
        
        ydl_opts = {
            'outtmpl': output_template,
            'quiet': True,
            'no_warnings': True,
            'socket_timeout': 15,
            'retries': 10,
        }

        if requested_format == "mp4":
            # Video Download Logic
            # Map simplified quality to yt-dlp format strings
            if quality_setting == "best":
                format_str = "bestvideo+bestaudio/best"
            elif quality_setting == "1080p":
                format_str = "bestvideo[height<=1080]+bestaudio/best[height<=1080]"
            elif quality_setting == "720p":
                format_str = "bestvideo[height<=720]+bestaudio/best[height<=720]"
            elif quality_setting == "480p":
                format_str = "bestvideo[height<=480]+bestaudio/best[height<=480]"
            elif quality_setting == "360p":
                format_str = "bestvideo[height<=360]+bestaudio/best[height<=360]"
            else:
                format_str = "bestvideo+bestaudio/best" # Default fall back
            
            ydl_opts.update({
                'format': format_str,
                'merge_output_format': 'mp4', # Ensure final container is mp4
            })
        else:
            # Audio Extraction Logic
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': requested_format,
                    'preferredquality': '192',
                }],
            })

        # Check if ffmpeg is available (yt-dlp needs it for post-processing and merging)
        if not get_ffmpeg_path():
             return JSONResponse(status_code=500, content={"error": "FFmpeg serverda yüklü değil. Lütfen yönetici ile iletişime geçin."})

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # yt-dlp automatically changes extension based on the result
        # For audio conversions, it uses the codec extension
        # For video merges, it uses the merge_output_format (mp4)
        output_filename = f"{file_id}.{requested_format}"
        output_path = os.path.join(DOWNLOADS_DIR, output_filename)

        if not os.path.exists(output_path):
             # Try checking if yt-dlp saved it differently (sometimes happens with containers)
             # But with outtmpl and postprocessors it should be predictable
             return JSONResponse(status_code=500, content={"error": "Dosya dönüştürme başarısız oldu veya desteklenmeyen format."})

        return {"download_url": f"/downloads/{output_filename}", "filename": output_filename}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/extract-from-file")
def extract_from_file(file: UploadFile = File(...), format: str = "mp3"):
    try:
        if not get_ffmpeg_path():
             return JSONResponse(status_code=500, content={"error": "FFmpeg serverda yüklü değil."})

        requested_format = format.lower()
        if requested_format not in ["mp3", "wav", "m4a", "flac"]:
            requested_format = "mp3"

        file_id = str(uuid.uuid4())
        input_ext = file.filename.split(".")[-1]
        input_filename = f"{file_id}_input.{input_ext}"
        input_path = os.path.join(DOWNLOADS_DIR, input_filename)
        
        output_filename = f"{file_id}.{requested_format}"
        output_path = os.path.join(DOWNLOADS_DIR, output_filename)

        # Save uploaded file
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Build FFmpeg command based on format
        command = ["ffmpeg", "-i", input_path, "-vn"] # -vn disable video

        if requested_format == "mp3":
            command.extend(["-acodec", "libmp3lame", "-q:a", "2"])
        elif requested_format == "wav":
            command.extend(["-acodec", "pcm_s16le"])
        elif requested_format == "m4a":
             # aac is standard for m4a
             command.extend(["-acodec", "aac", "-b:a", "192k"])
        elif requested_format == "flac":
            command.extend(["-acodec", "flac"])
        
        command.append(output_path)
        
        process = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Clean up input file immediately
        os.remove(input_path)

        if process.returncode != 0:
            return JSONResponse(status_code=500, content={"error": f"Dönüştürme hatası: {process.stderr.decode()}"})

        return {"download_url": f"/downloads/{output_filename}", "filename": output_filename}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/downloads/{filename}")
async def download_file(filename: str, background_tasks: BackgroundTasks):
    file_path = os.path.join(DOWNLOADS_DIR, filename)
    if os.path.exists(file_path):
        # Determine media type based on extension
        ext = filename.split(".")[-1].lower()
        media_type = "application/octet-stream"
        if ext == "mp3": media_type = "audio/mpeg"
        elif ext == "wav": media_type = "audio/wav"
        elif ext == "m4a": media_type = "audio/mp4"
        elif ext == "flac": media_type = "audio/flac"
        elif ext == "mp4": media_type = "video/mp4"

        return FileResponse(file_path, media_type=media_type, filename=filename)
    raise HTTPException(status_code=404, detail="File not found")

# Mount static files (Frontend) - MUST BE LAST because it matches everything
# Serve specific static files
@app.get("/")
async def read_index():
    return FileResponse("index.html")

@app.get("/style.css")
async def read_css():
    return FileResponse("style.css")

@app.get("/script.js")
async def read_js():
    return FileResponse("script.js")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
