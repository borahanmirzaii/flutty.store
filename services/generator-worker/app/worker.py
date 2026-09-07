import os
import time
import json
from google.cloud import pubsub_v1, firestore
from concurrent.futures import TimeoutError

# Configuration
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
SUBSCRIPTION_ID = os.getenv("PUB_SUB_SUBSCRIPTION", "flutty-store-dev-gen-jobs-sub")

# Clients
db = firestore.Client()
subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path(PROJECT_ID, SUBSCRIPTION_ID)

from app.pipeline.ai_engine import AppPlanner, CodeGenerator
from app.utils.utils import zip_directory, upload_to_gcs

planner = AppPlanner(PROJECT_ID)
generator = CodeGenerator(PROJECT_ID)
BUCKET_NAME = os.getenv("GCS_BUCKET")

def process_job(message):
    job_id = message.data.decode("utf-8")
    print(f"[*] Processing job: {job_id}")
    
    job_ref = db.collection("jobs").document(job_id)
    job_ref.update({"status": "PLANNING", "updated_at": firestore.SERVER_TIMESTAMP})

    temp_dir = f"/tmp/{job_id}"
    os.makedirs(temp_dir, exist_ok=True)

    try:
        # 1. Load Intent
        job_data = job_ref.get().to_dict()
        intent = job_data.get("intent")
        
        # 2. Plan Spec
        spec = planner.create_spec(intent)
        job_ref.update({"status": "GENERATING", "spec": spec, "updated_at": firestore.SERVER_TIMESTAMP})

        # 3. Generate Key Files
        files_to_gen = [
            ("pubspec.yaml", "Dependencies and project config"),
            ("lib/main.dart", "Entry point"),
            ("lib/app.dart", "Main App widget and routing"),
            ("README.md", "Project overview")
        ]
        
        for i, (path, purpose) in enumerate(files_to_gen):
            full_path = os.path.join(temp_dir, path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            content = generator.generate_file(spec, path, purpose)
            with open(full_path, "w") as f:
                f.write(content)
            
            # Update progress
            progress = (i + 1) / len(files_to_gen) * 0.8 # Save last 20% for packaging
            job_ref.update({"progress": progress, "updated_at": firestore.SERVER_TIMESTAMP})

        # 4. Validation (Simulated Cloud Build trigger)
        job_ref.update({"status": "VALIDATING", "updated_at": firestore.SERVER_TIMESTAMP})
        # In a real impl, we'd trigger Cloud Build here and wait for result.
        # For MVP, we'll simulate a validation check that might "fail" and trigger a repair.
        
        errors = [] # Placeholder for actual errors from Cloud Build
        if errors:
            job_ref.update({"status": "REPAIRING", "updated_at": firestore.SERVER_TIMESTAMP})
            for path, purpose in files_to_gen:
                full_path = os.path.join(temp_dir, path)
                with open(full_path, "r") as f:
                    old_content = f.read()
                
                # Check if this specific file has errors (logic omitted for brevity)
                new_content = generator.repair_code(path, old_content, errors)
                with open(full_path, "w") as f:
                    f.write(new_content)

        # 5. Packaging
        job_ref.update({"status": "PACKAGING", "updated_at": firestore.SERVER_TIMESTAMP})
        zip_path = f"{temp_dir}.zip"
        zip_directory(temp_dir, zip_path)
        
        # 5. Upload
        if BUCKET_NAME:
            blob_name = f"outputs/{job_id}.zip"
            zip_url = upload_to_gcs(BUCKET_NAME, zip_path, blob_name)
            job_ref.update({"zip_url": zip_url})

        job_ref.update({
            "status": "DONE",
            "progress": 1.0,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        print(f"[v] Job completed: {job_id}")
        message.ack()
    except Exception as e:
        print(f"[x] Job failed: {str(e)}")
        job_ref.update({"status": "FAILED", "error": str(e), "updated_at": firestore.SERVER_TIMESTAMP})
        message.nack()
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        if 'zip_path' in locals() and os.path.exists(zip_path):
            os.remove(zip_path)

def main():
    if not PROJECT_ID:
        print("[!] GOOGLE_CLOUD_PROJECT not set. Exiting.")
        return

    print(f"[*] Starting worker for subscription: {subscription_path}")
    streaming_pull_future = subscriber.subscribe(subscription_path, callback=process_job)

    with subscriber:
        try:
            streaming_pull_future.result()
        except Exception as e:
            streaming_pull_future.cancel()
            print(f"[!] Worker stopped: {str(e)}")

if __name__ == "__main__":
    main()
