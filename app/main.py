
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from app.tasks import process_compliance_audit  # <-- Must have app.
from celery.result import AsyncResult
from app.celery_app import celery_instance      # <-- Must have app.
import shutil
import os
import uuid

app = FastAPI(title="Asynchronous Enterprise Compliance Architecture")
# Ensure an upload directory exists locally
UPLOAD_DIR = "./temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/analyze-compliance",status_code=status.HTTP_202_ACCEPTED)
async def analyze_document_async(file: UploadFile = File(...)):
    """
    Ingests a document, writes it to local disk, and passes the path 
    off to the asynchronous Celery background task queue.
    """
    # Create a completely unique filename identifier to prevent collisions

    unique_id = str(uuid.uuid4())
    safe_filename = f"{unique_id}_{file.filename}"
    saved_file_path = os.path.join(UPLOAD_DIR, safe_filename)
    # Save incoming stream bytes down to shared local volume
    with open(saved_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Trigger the Celery task asynchronously using .delay()
    task = process_compliance_audit.delay(saved_file_path, file.filename)
    
    # Return 202 Accepted status with the tracking token immediately
    return {
        "task_id": task.id,
        "status": "QUEUED",
        "message": "Document uploaded successfully. Processing running in background worker."
    }
    
@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    """
    Polling endpoint used by clients to check the real-time processing execution state
    and retrieve the final structured audit schema report.
    """
    task_result = AsyncResult(task_id, app=celery_instance)
    
    if task_result.state == "PENDING":
        return {"task_id": task_id, "state": "PENDING", "info": "Task waiting in queue..."}
        
    elif task_result.state == "PROCESSING":
        # Extract custom live step notes passed during execution updates
        return {"task_id": task_id, "state": "PROCESSING", "info": task_result.info}
        
    elif task_result.state == "SUCCESS":
        return {"task_id": task_id, "state": "SUCCESS", "result": task_result.result}
        
    elif task_result.state == "FAILURE":
        return {"task_id": task_id, "state": "FAILURE", "error": str(task_result.info)}
        
    return {"task_id": task_id, "state": task_result.state, "info": str(task_result.info)}