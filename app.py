import io
import tempfile

import uvicorn
from docx import Document
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from services.editor import edit_text
from services.image_gen import generate_image, list_images, IMAGE_DIR

app = FastAPI(title="Lorey: The Story Assistant")


class EditRequest(BaseModel):
    text: str
    mode: str  # "light", "heavy", or "extend"
    style: str = "fantasy"  # "fantasy", "professional", "casual", or "technical"


class ImageRequest(BaseModel):
    text: str


@app.post("/api/edit")
async def api_edit(req: EditRequest):
    if req.mode not in ("light", "heavy", "extend"):
        raise HTTPException(400, "mode must be light, heavy, or extend")
    if not req.text.strip():
        raise HTTPException(400, "text must not be empty")
    try:
        result = await edit_text(req.text, req.mode, req.style)
        return {"edited_text": result}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/api/generate-image")
async def api_generate_image(req: ImageRequest):
    if not req.text.strip():
        raise HTTPException(400, "text must not be empty")
    try:
        filename = await generate_image(req.text)
        return {"image_url": f"/images/{filename}"}
    except Exception as e:
        raise HTTPException(500, str(e))


class SaveRequest(BaseModel):
    text: str
    format: str  # "txt" or "docx"
    filename: str = "story"


@app.post("/api/save")
async def api_save(req: SaveRequest):
    if not req.text.strip():
        raise HTTPException(400, "text must not be empty")

    # Sanitize filename
    safe_name = "".join(c for c in req.filename if c.isalnum() or c in "._- ").strip() or "story"

    if req.format == "txt":
        buf = io.BytesIO(req.text.encode("utf-8"))
        return StreamingResponse(
            buf,
            media_type="text/plain",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.txt"'},
        )
    elif req.format == "docx":
        doc = Document()
        for paragraph in req.text.split("\n"):
            doc.add_paragraph(paragraph)
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.docx"'},
        )
    else:
        raise HTTPException(400, "format must be txt or docx")


@app.post("/api/upload")
async def api_upload(file: UploadFile):
    filename = file.filename or ""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if ext == "txt":
        content = await file.read()
        return {"text": content.decode("utf-8")}
    elif ext in ("docx", "doc"):
        content = await file.read()
        doc = Document(io.BytesIO(content))
        text = "\n".join(p.text for p in doc.paragraphs)
        return {"text": text}
    else:
        raise HTTPException(400, "Unsupported file type. Use .txt or .docx")


@app.get("/api/images")
async def api_list_images():
    images = list_images()
    return {"images": [f"/images/{name}" for name in images]}


@app.delete("/api/images/{filename}")
async def api_delete_image(filename: str):
    # Prevent path traversal
    if "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(400, "Invalid filename")
    filepath = IMAGE_DIR / filename
    if not filepath.exists():
        raise HTTPException(404, "Image not found")
    filepath.unlink()
    return {"deleted": filename}


app.mount("/images", StaticFiles(directory=str(IMAGE_DIR)), name="images")
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
