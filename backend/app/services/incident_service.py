from app.db import get_database
from app.models import Incident, IncidentCreate, IncidentUpdate, IncidentFeedback
from app.services.rag_service import rag_service
from app.rag import vector_store
from bson import ObjectId
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class IncidentService:
    def __init__(self):
        self.collection_name = "incidents"
    
    async def create_incident(self, incident_data: IncidentCreate) -> Incident:
        db = get_database()
        
        incident_dict = incident_data.model_dump()
        incident_dict["status"] = "open"
        incident_dict["created_at"] = datetime.utcnow()
        incident_dict["updated_at"] = datetime.utcnow()
        
        result = await db[self.collection_name].insert_one(incident_dict)
        incident_dict["_id"] = str(result.inserted_id)
        
        incident = Incident(**incident_dict)
        logger.info(f"Created incident {incident.id}")
        
        return incident
    
    async def process_incident_with_ai(self, incident_id: str):
        incident = await self.get_incident(incident_id)
        if not incident:
            logger.error(f"Incident {incident_id} not found")
            return
        
        logger.info(f"Processing incident {incident_id} with AI")
        
        ai_classification = await rag_service.classify_and_summarize(
            incident.title,
            incident.description,
            incident.service
        )
        
        await self.update_incident(
            incident_id,
            IncidentUpdate(
                severity=ai_classification.severity,
                category=ai_classification.category
            )
        )
        
        db = get_database()
        await db[self.collection_name].update_one(
            {"_id": ObjectId(incident_id)},
            {
                "$set": {
                    "ai_classification": ai_classification.model_dump(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        incident_text = f"{incident.title}\n{incident.description}"
        vector_store.add_documents(
            texts=[incident_text],
            metadatas=[{
                "incident_id": incident_id,
                "service": incident.service,
                "severity": ai_classification.severity.value,
                "type": "incident"
            }],
            ids=[f"incident_{incident_id}"]
        )
        
        logger.info(f"Processed incident {incident_id} with AI")
    
    async def get_incident(self, incident_id: str) -> Incident | None:
        db = get_database()
        incident_dict = await db[self.collection_name].find_one({"_id": ObjectId(incident_id)})
        
        if not incident_dict:
            return None
        
        incident_dict["_id"] = str(incident_dict["_id"])
        return Incident(**incident_dict)
    
    async def list_incidents(
        self,
        skip: int = 0,
        limit: int = 50,
        severity: str | None = None,
        status: str | None = None,
        service: str | None = None
    ) -> list[Incident]:
        db = get_database()
        
        query = {}
        if severity:
            query["severity"] = severity
        if status:
            query["status"] = status
        if service:
            query["service"] = service
        
        cursor = db[self.collection_name].find(query).sort("created_at", -1).skip(skip).limit(limit)
        incidents = []
        
        async for incident_dict in cursor:
            incident_dict["_id"] = str(incident_dict["_id"])
            incidents.append(Incident(**incident_dict))
        
        return incidents
    
    async def update_incident(self, incident_id: str, update_data: IncidentUpdate) -> Incident | None:
        db = get_database()
        
        update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
        if not update_dict:
            return await self.get_incident(incident_id)
        
        update_dict["updated_at"] = datetime.utcnow()
        
        await db[self.collection_name].update_one(
            {"_id": ObjectId(incident_id)},
            {"$set": update_dict}
        )
        
        return await self.get_incident(incident_id)
    
    async def add_feedback(self, incident_id: str, feedback: IncidentFeedback) -> Incident | None:
        db = get_database()
        
        await db[self.collection_name].update_one(
            {"_id": ObjectId(incident_id)},
            {
                "$set": {
                    "human_feedback": feedback.model_dump(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        logger.info(f"Added feedback to incident {incident_id}")
        return await self.get_incident(incident_id)


incident_service = IncidentService()
