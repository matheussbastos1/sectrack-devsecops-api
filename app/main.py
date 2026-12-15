from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query, Request, status

from app.config import get_app_env
from app.database import create_incident, delete_incident, init_db, list_incidents
from app.schemas import IncidentCreate, IncidentResponse
from app.security import verify_api_key

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    
is_prod = get_app_env() == "production"

app = FastAPI(
    title="SecTrack API",
    version="0.1.0",
    lifespan=lifespan,
    docs_url=None if is_prod else "/docs",
    redoc_url=None if is_prod else "/redoc",
    openapi_url=None if is_prod else "/openapi.json",
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/incidents", dependencies=[Depends(verify_api_key)], status_code=status.HTTP_201_CREATED, response_model=IncidentResponse)
def create_incident_endpoint(payload: IncidentCreate):
    return create_incident(payload.title, payload.description, payload.severity)

@app.get("/incidents", dependencies=[Depends(verify_api_key)], response_model=list[IncidentResponse])
def incident_check(limit: int = Query(default=50, ge=1, le=100)):
    incidents = list_incidents(limit)
    return incidents

@app.delete("/incidents/{incident_id}", dependencies=[Depends(verify_api_key)], status_code=status.HTTP_204_NO_CONTENT)
def incident_delete(incident_id: int):
    deleted = delete_incident(incident_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")