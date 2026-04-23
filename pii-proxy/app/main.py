from fastapi import FastAPI
from app.routers.pii import router as pii_router

app = FastAPI(
    title="PII Proxy",
    description="A microservice for proxying requests with PII anonymization",
    version="1.0.0"
)

app.include_router(pii_router, prefix="/pii", tags=["PII"])

@app.get("/")
def read_root():
    return {"message": "PII Proxy microservice is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}