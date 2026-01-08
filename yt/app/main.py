from fastapi import FastAPI, HTTPException
import yt_dlp
from app.schemas import VideoRequest, VideoMetadata, MusicMetadata
import requests
import json


app = FastAPI(title="Youtube music meta data")

def get_yt_metadata(url: str):
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,  # Critical for speed/storage
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            # extract_info(url, download=False) returns a dict with metadata
            info = ydl.extract_info(url, download=False)
            return info
        except Exception as e:
            print(f"Error fetching metadata: {e}")
            return None


def analyze_metadata_with_llm (metadata: dict):
    # Construct prompt using dot notation (Pydantic style)
    prompt = f"""
    You are an expert musicologist. Extract the classical music details from the metadata below.
    
    RULES:
    1. Return strictly VALID JSON.
    2. Keys must be: "title", "composer", "conductor", "orchestra".
    3. If the conductor is not explicitly named, look for names like "Karajan", "Bernstein", "Rattle" in the title.
    4. As a title, return the name of the piece, not the title of the video. Do not include the name of the composer or colloqial bynames like 'The Tragic' or 'Pastorale' in the title. Use just the original title
    5. For names, always include the full name, including first and last.
    5. Use null if the information is absolutely missing.

    Title: {metadata.title}
    Description: {metadata.description}
    Uploader: {metadata.uploader}
    """

    try:
        response = requests.post(
            "http://llm:11434/api/generate",
            json={
                "model": "llama3",  # Matches your pulled model
                "prompt": prompt,
                "stream": False,
                "format": "json"
            },
            timeout=60  # Increased timeout for safety
        )
        response.raise_for_status()
        
        # 1. Get the raw string from Ollama
        llm_response_text = response.json().get('response', '{}')
        
        # 2. Parse that string into a real Python dict
        return json.loads(llm_response_text)
        
    except Exception as e:
        print(f"LLM Error: {e}")
        # Return a safe fallback dict so API doesn't 500
        return {"title": None, "composer": None, "conductor": None, "orchestra": None}

@app.post("/extract-metadata", response_model=MusicMetadata)
async def extract_metadata(request: VideoRequest):
    url_str = str(request.url)
    info = get_yt_metadata(url_str)
    
    if not info:
        raise HTTPException(status_code=400, detail="Could not fetch yt metadata.")

    # 1. Create the Intermediate Object (Raw Video Data)
    video_meta = VideoMetadata(
        title=info.get('title'), 
        uploader=info.get('uploader'),
        uploader_id=info.get('uploader_id'),
        uploader_url=info.get('uploader_url'),
        duration=info.get('duration'),
        view_count=info.get('view_count'),
        description=info.get('description', '')[:1000] or None,
        thumbnail=info.get('thumbnail')
    )
    
    # 2. Get LLM Analysis (Dict)
    llm_result = analyze_metadata_with_llm(video_meta)
    
    if not llm_result:
        raise HTTPException(status_code=500, detail="LLM analysis failed")

    # 3. Merge them? Or just return LLM result?
    # Since response_model=MusicMetadata, we just return the dict directly.
    # Pydantic will validate it against MusicMetadata automatically.
    return llm_result

