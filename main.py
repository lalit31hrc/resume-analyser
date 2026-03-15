from fastapi import FastAPI, HTTPException, UploadFile, File, Form
import os
import json
import shutil

from resume_extractor import process_resumes
from resume_analyzer import analyzing_pipeline

app = FastAPI(title="Resume Analyzer API")

OUTPUT_FILE = "resume_data.json"
UPLOAD_DIR = "./Uploaded_Resumes"

os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/analyze-resume-v-jd")
async def analyze_with_jd(
    file: UploadFile = File(...), 
    job_description: str = Form(...)
):
    # 1. Capture the filename
    filename = file.filename

    # 2. Fix the Pylance Error: Check if filename exists
    if not filename:
        raise HTTPException(
            status_code=400, 
            detail="File has no name. Please upload a valid document."
        )

    # 3. Now it is safe to use .lower()
    ext = filename.lower().split(".")[-1]
    
    if ext not in ["pdf", "docx", "doc"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported format: .{ext}. Please use PDF or DOCX."
        )

    # 3. Save the Resume File
    for old_file in os.listdir(UPLOAD_DIR):
        os.remove(os.path.join(UPLOAD_DIR, old_file))

    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 4. Extract Resume Text
    md_list = process_resumes(UPLOAD_DIR)
    if not md_list:
        raise HTTPException(status_code=400, detail="Extraction failed.")

    # 5. Pass JD to the pipeline 
    # (We need to update analyzing_pipeline in the next step to accept this JD)
    analyzing_pipeline(md_list, job_description)

    # 6. Return Result
    try:
        with open(OUTPUT_FILE, "r") as f:
            resume_data = json.load(f)

        return {
            "status": "success",
            "received_jd_length": len(job_description),
            "analysis": resume_data[0] if resume_data else {}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading results: {e}")