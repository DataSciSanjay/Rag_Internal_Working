from fastapi import FastAPI, UploadFile
import uuid, shutil
from app.ingestion.graph import build_graph
from langsmith import traceable

app = FastAPI()

@app.post("/ingest")
@traceable(name="layer1_ingestion")
async def ingest(file: UploadFile):

    path = f"temp_{uuid.uuid4()}.pdf"

    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    doc_id = str(uuid.uuid4())
    version_id = str(uuid.uuid4())

    graph = build_graph()

    graph.invoke({
        "path": path,
        "doc_id": doc_id,
        "version_id": version_id,
        "title": file.filename
    })

    return {
        "status": "success",
        "doc_id": doc_id
    }


