import pytest
from unittest.mock import AsyncMock, patch
from app.services.rag_service import RAGService
from app.models import SeverityLevel, IncidentCategory


@pytest.mark.asyncio
async def test_rag_service_classification():
    rag_service = RAGService()
    
    with patch.object(rag_service.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
        mock_create.return_value.choices = [
            type('obj', (object,), {
                'message': type('obj', (object,), {
                    'content': '{"severity": "P1", "category": "infrastructure", "confidence": 0.9}'
                })()
            })()
        ]
        
        result = await rag_service._classify_incident(
            "Database Down",
            "Production database is not responding",
            "database-service",
            "No context"
        )
        
        assert result["severity"] == "P1"
        assert result["category"] == "infrastructure"
        assert result["confidence"] == 0.9
