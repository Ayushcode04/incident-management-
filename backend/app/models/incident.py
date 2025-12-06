from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class SeverityLevel(str, Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class IncidentCategory(str, Enum):
    INFRASTRUCTURE = "infrastructure"
    APPLICATION = "application"
    NETWORK = "network"
    DATABASE = "database"
    SECURITY = "security"
    OTHER = "other"


class IncidentStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class AIClassification(BaseModel):
    severity: Optional[SeverityLevel] = None
    category: Optional[IncidentCategory] = None
    confidence: Optional[float] = None
    summary: Optional[str] = None
    recommended_actions: Optional[List[str]] = None
    similar_incidents: Optional[List[str]] = None


class IncidentCreate(BaseModel):
    title: str
    description: str
    service: str
    reporter: str
    tags: Optional[List[str]] = []
    metadata: Optional[dict] = {}


class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    service: Optional[str] = None
    status: Optional[IncidentStatus] = None
    severity: Optional[SeverityLevel] = None
    category: Optional[IncidentCategory] = None
    tags: Optional[List[str]] = None


class IncidentFeedback(BaseModel):
    severity: Optional[SeverityLevel] = None
    category: Optional[IncidentCategory] = None
    summary: Optional[str] = None
    feedback_notes: Optional[str] = None


class Incident(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    title: str
    description: str
    service: str
    reporter: str
    status: IncidentStatus = IncidentStatus.OPEN
    severity: Optional[SeverityLevel] = None
    category: Optional[IncidentCategory] = None
    tags: List[str] = []
    metadata: dict = {}
    ai_classification: Optional[AIClassification] = None
    human_feedback: Optional[IncidentFeedback] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}
