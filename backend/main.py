from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
import uuid
from elasticsearch import Elasticsearch 

app = FastAPI(title="Log Management API")

# ---------------------------------------------------------
# เชื่อมต่อฐานข้อมูล Elasticsearch ที่เรารันไว้ใน Docker
# ---------------------------------------------------------
es_client = Elasticsearch("http://localhost:9200")

# ---------------------------------------------------------
# Schema
# ---------------------------------------------------------
class LogSchema(BaseModel):
    timestamp: str = Field(alias="@timestamp", default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    tenant: str
    source: str
    vendor: Optional[str] = None
    product: Optional[str] = None
    event_type: str
    event_subtype: Optional[str] = None
    severity: Optional[int] = Field(None, ge=0, le=10)
    action: Optional[str] = None
    src_ip: Optional[str] = None
    dst_ip: Optional[str] = None
    user: Optional[str] = None
    host: Optional[str] = None
    raw: Optional[Any] = None
    tags: Optional[List[str]] = Field(alias="_tags", default=[])

@app.get("/")
async def root():
    return {"message": "Welcome to Log Management API!"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "API is running normally"}

# ---------------------------------------------------------
# Endpoint สำหรับ Ingest และบันทึกลง Database
# ---------------------------------------------------------
@app.post("/ingest")
async def ingest_log(log_data: LogSchema, authorization: Optional[str] = Header(None)):
    # ตรวจสอบ Auth (ตามที่คุณตั้งไว้คือ 1122)
    if not authorization or authorization != "1122":
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # ดึงข้อมูลที่ Validate ผ่านแล้วมาเตรียมไว้
    doc = log_data.dict(by_alias=True)
    log_id = str(uuid.uuid4())
    
    # สร้างชื่อ Index แยกตาม Tenant (Multi-tenant support)
    # เช่น ถ้ามาจาก tenant "demoA" ข้อมูลจะถูกเก็บในถังชื่อ "logs-demoa"
    index_name = f"logs-{log_data.tenant.lower()}"
    
    try:
        # โยนข้อมูลลงก้นหลุม Elasticsearch!
        es_client.index(index=index_name, id=log_id, document=doc)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save to database: {str(e)}")
    
    return {
        "status": "success", 
        "message": "Log ingested and saved to database successfully", 
        "log_id": log_id
    }