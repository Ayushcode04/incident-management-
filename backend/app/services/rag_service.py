from openai import AsyncOpenAI
from app.config import settings
from app.rag import vector_store, get_classification_prompt, get_summarization_prompt
from app.models import AIClassification, SeverityLevel, IncidentCategory
import json
import logging

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    async def classify_and_summarize(
        self,
        title: str,
        description: str,
        service: str
    ) -> AIClassification:
        try:
            query = f"{title} {description}"
            similar_docs = vector_store.similarity_search(query, k=settings.TOP_K_RETRIEVAL)
            
            context = self._format_context(similar_docs)
            
            classification = await self._classify_incident(title, description, service, context)
            
            summary_data = await self._summarize_incident(
                title,
                description,
                service,
                classification["severity"],
                classification["category"],
                context
            )
            
            return AIClassification(
                severity=SeverityLevel(classification["severity"]),
                category=IncidentCategory(classification["category"]),
                confidence=classification["confidence"],
                summary=summary_data["summary"],
                recommended_actions=summary_data["recommended_actions"],
                similar_incidents=summary_data.get("similar_incident_ids", [])
            )
        
        except Exception as e:
            logger.error(f"Error in RAG pipeline: {e}", exc_info=True)
            return AIClassification(
                severity=SeverityLevel.P3,
                category=IncidentCategory.OTHER,
                confidence=0.0,
                summary="Error processing incident",
                recommended_actions=["Manual review required"]
            )
    
    def _format_context(self, similar_docs: list) -> str:
        if not similar_docs:
            return "No similar incidents found."
        
        context_parts = []
        for i, (doc, score) in enumerate(similar_docs, 1):
            context_parts.append(f"[{i}] (similarity: {score:.2f})\n{doc.page_content[:500]}")
        
        return "\n\n".join(context_parts)
    
    async def _classify_incident(
        self,
        title: str,
        description: str,
        service: str,
        context: str
    ) -> dict:
        prompt = get_classification_prompt(title, description, service, context)
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an incident classification expert. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        logger.info(f"Classification result: {result}")
        return result
    
    async def _summarize_incident(
        self,
        title: str,
        description: str,
        service: str,
        severity: str,
        category: str,
        context: str
    ) -> dict:
        prompt = get_summarization_prompt(title, description, service, severity, category, context)
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an incident response expert. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        logger.info(f"Summarization result: {result}")
        return result


rag_service = RAGService()
