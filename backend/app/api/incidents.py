from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from app.models import Incident, IncidentCreate, IncidentUpdate, IncidentFeedback
from app.services import incident_service
from typing import Optional

router = APIRouter()


@router.post("/incidents", response_model=Incident, status_code=201)
async def create_incident(
    incident: IncidentCreate,
    background_tasks: BackgroundTasks
):
    created_incident = await incident_service.create_incident(incident)
    background_tasks.add_task(
        incident_service.process_incident_with_ai,
        created_incident.id
    )
    return created_incident


@router.get("/incidents/{incident_id}", response_model=Incident)
async def get_incident(incident_id: str):
    incident = await incident_service.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.get("/incidents", response_model=list[Incident])
async def list_incidents(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    severity: Optional[str] = None,
    status: Optional[str] = None,
    service: Optional[str] = None
):
    incidents = await incident_service.list_incidents(
        skip=skip,
        limit=limit,
        severity=severity,
        status=status,
        service=service
    )
    return incidents


@router.patch("/incidents/{incident_id}", response_model=Incident)
async def update_incident(incident_id: str, update: IncidentUpdate):
    incident = await incident_service.update_incident(incident_id, update)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.post("/incidents/{incident_id}/feedback", response_model=Incident)
async def add_feedback(incident_id: str, feedback: IncidentFeedback):
    incident = await incident_service.add_feedback(incident_id, feedback)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident
