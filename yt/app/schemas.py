from pydantic import BaseModel, HttpUrl
from typing import Optional

class VideoRequest(BaseModel):
    url: HttpUrl

class VideoMetadata(BaseModel):
    title: Optional[str] = None
    uploader: Optional[str] = None
    uploader_id: Optional[str] = None
    uploader_url: Optional[HttpUrl] = None
    duration: Optional[int] = None
    view_count: Optional[int] = None
    description: Optional[str] = None
    thumbnail: Optional[HttpUrl] = None # url

class MusicMetadata(BaseModel):
    title: Optional[str] = None
    composer: Optional[str] = None
    conductor: Optional[str] = None
    orchestra: Optional[str] = None