from pydantic import BaseModel


class ImageDimensions(BaseModel):
    width: int
    height: int


class UploadResponse(BaseModel):
    url: str
    thumbnail_url: str
    file_size: int
    dimensions: ImageDimensions
