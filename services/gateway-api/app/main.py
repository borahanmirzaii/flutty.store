import os
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from google.cloud import firestore, pubsub_v1

app = FastAPI(title="flutty.store Gateway API")

# Configuration
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
TOPIC_ID = os.getenv("PUB_SUB_TOPIC", "flutty-store-dev-gen-jobs")

# Clients
db = firestore.Client()
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID) if PROJECT_ID else None

class UserIntent(BaseModel):
    intent: str
    app_name: Optional[str] = "my_flutter_app"

class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: float
    created_at: str
    updated_at: str
    zip_url: Optional[str] = None
    error: Optional[str] = None

@app.get("/")
async def health():
    return {"status": "ok"}

@app.post("/v1/jobs", status_code=201)
async def create_job(payload: UserIntent):
    if not PROJECT_ID:
        raise HTTPException(status_code=500, detail="Project ID not configured")

    job_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat() + "Z"

    # 1. Create Firestore Record
    job_data = {
        "job_id": job_id,
        "status": "QUEUED",
        "intent": payload.intent,
        "app_name": payload.app_name,
        "progress": 0.0,
        "created_at": now,
        "updated_at": now,
    }
    db.collection("jobs").document(job_id).set(job_data)

    # 2. Publish to Pub/Sub
    try:
        publisher.publish(topic_path, data=job_id.encode("utf-8"))
    except Exception as e:
        # Rollback or log
        db.collection("jobs").document(job_id).update({"status": "FAILED", "error": str(e)})
        raise HTTPException(status_code=500, detail=f"Failed to queue job: {str(e)}")

    return {"job_id": job_id}

@app.get("/v1/jobs/{job_id}", response_model=JobStatus)
async def get_job(job_id: str):
    doc = db.collection("jobs").document(job_id).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return doc.to_dict()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
