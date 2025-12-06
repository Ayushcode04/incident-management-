CLASSIFICATION_PROMPT = """You are an expert incident management system. Analyze the following incident and classify it.

Incident Title: {title}
Incident Description: {description}
Service: {service}

Retrieved Context from Similar Incidents:
{context}

Based on the incident details and similar past incidents, provide a classification in strict JSON format:

{{
  "severity": "P0|P1|P2|P3|P4",
  "category": "infrastructure|application|network|database|security|other",
  "confidence": 0.0-1.0
}}

Severity Levels:
- P0: Critical system outage, major customer impact
- P1: Significant degradation, partial outage
- P2: Minor service impact, workaround available
- P3: Low impact, cosmetic issues
- P4: Informational, no immediate action needed

Return ONLY valid JSON, no additional text."""


SUMMARIZATION_PROMPT = """You are an expert incident responder. Create a concise summary and action plan for this incident.

Incident Title: {title}
Incident Description: {description}
Service: {service}
Classified Severity: {severity}
Classified Category: {category}

Retrieved Similar Incidents and Runbooks:
{context}

Provide a response in strict JSON format:

{{
  "summary": "2-3 sentence concise summary of the incident",
  "recommended_actions": [
    "Specific action step 1",
    "Specific action step 2",
    "Specific action step 3"
  ],
  "similar_incident_ids": ["id1", "id2"]
}}

Return ONLY valid JSON, no additional text."""


def get_classification_prompt(title: str, description: str, service: str, context: str) -> str:
    return CLASSIFICATION_PROMPT.format(
        title=title,
        description=description,
        service=service,
        context=context
    )


def get_summarization_prompt(
    title: str,
    description: str,
    service: str,
    severity: str,
    category: str,
    context: str
) -> str:
    return SUMMARIZATION_PROMPT.format(
        title=title,
        description=description,
        service=service,
        severity=severity,
        category=category,
        context=context
    )
