import os
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from services.pdf_extractor import extract_text_from_pdf
from services.chapter_splitter import split_into_chapters
from services.ai_generator import generate_student_copy

# Load environment variables
load_dotenv()

app = FastAPI(title="Teacher Note Maker API")

# Enable CORS for all origins (useful if you ever split frontend and backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (HTML, CSS, JS)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChapterGenerateRequest(BaseModel):
    content: str

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/analyze-document")
async def analyze_document(
    file: Optional[UploadFile] = File(None),
    raw_text: Optional[str] = Form(None),
    document_type: str = Form("full_book"),
    chapter_name: str = Form("Single Chapter")
):
    """Extracts text and splits into chapters."""
    text = ""
    if file and file.filename:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        file_bytes = await file.read()
        text = extract_text_from_pdf(file_bytes)
    elif raw_text:
        text = raw_text
    else:
        raise HTTPException(status_code=400, detail="Please provide either a PDF file or text content.")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in the document.")

    # Split into chapters based on document type
    if document_type == "single_chapter":
        chapters = [{"id": 1, "title": chapter_name, "content": text}]
    else:
        chapters = split_into_chapters(text)
    
    return {
        "status": "success",
        "total_chapters": len(chapters),
        "chapters": chapters
    }

@app.post("/api/generate-chapter")
async def generate_chapter(request: ChapterGenerateRequest):
    """Generates the smart PDF content for a single chapter."""
    if not request.content.strip():
        raise HTTPException(status_code=400, detail="Chapter content is empty.")
        
    generated_html = generate_student_copy(request.content)
    
    return {"status": "success", "html_content": generated_html}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
