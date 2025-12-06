# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              Internet                                    │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    Azure Load Balancer / Ingress                        │
│                         (NGINX Ingress Controller)                       │
└────────────┬────────────────────────────────────┬────────────────────────┘
             │                                    │
             │ /                                  │ /api
             ▼                                    ▼
    ┌─────────────────┐                 ┌─────────────────┐
    │   Frontend      │                 │   Backend       │
    │   Service       │                 │   Service       │
    │   (ClusterIP)   │                 │   (ClusterIP)   │
    └────────┬────────┘                 └────────┬────────┘
             │                                    │
             ▼                                    ▼
    ┌─────────────────┐                 ┌─────────────────┐
    │   Frontend      │                 │   Backend       │
    │   Deployment    │                 │   Deployment    │
    │   (2-10 pods)   │                 │   (2-10 pods)   │
    │                 │                 │   + HPA         │
    └─────────────────┘                 └────────┬────────┘
                                                 │
                        ┌────────────────────────┴────────────────────────┐
                        │                                                 │
                        ▼                                                 ▼
               ┌─────────────────┐                              ┌─────────────────┐
               │   MongoDB       │                              │   ChromaDB      │
               │   Service       │                              │   Service       │
               └────────┬────────┘                              └────────┬────────┘
                        │                                                │
                        ▼                                                ▼
               ┌─────────────────┐                              ┌─────────────────┐
               │   MongoDB       │                              │   ChromaDB      │
               │   Deployment    │                              │   Deployment    │
               │   + PVC (10Gi)  │                              │   + PVC (5Gi)   │
               └─────────────────┘                              └─────────────────┘
```

## Component Details

### Frontend Layer
- **Technology**: React 18 + TypeScript + Vite
- **Container**: NGINX Alpine serving static files
- **Replicas**: 2 (fixed)
- **Resources**: 128Mi-256Mi RAM, 100m-200m CPU
- **Responsibilities**:
  - User interface for incident management
  - Form submission and validation
  - Real-time polling for AI results
  - Feedback submission

### Backend Layer
- **Technology**: FastAPI + Python 3.11
- **Container**: Python slim with uvicorn
- **Replicas**: 2-10 (HPA controlled)
- **Resources**: 512Mi-1Gi RAM, 250m-1000m CPU
- **Scaling Triggers**:
  - CPU > 70%
  - Memory > 80%
- **Responsibilities**:
  - REST API endpoints
  - Incident CRUD operations
  - Background task orchestration
  - RAG pipeline execution
  - LLM interaction

### Data Layer

#### MongoDB
- **Purpose**: Primary data store
- **Storage**: 10Gi persistent volume
- **Collections**:
  - `incidents`: Main incident records
  - Indexes on: status, severity, service, created_at
- **Resources**: 512Mi-1Gi RAM, 250m-500m CPU

#### ChromaDB
- **Purpose**: Vector database for RAG
- **Storage**: 5Gi persistent volume
- **Collections**:
  - `incidents_kb`: Embeddings for incidents and KB docs
- **Resources**: 512Mi-2Gi RAM, 250m-1000m CPU

## Data Flow

### Incident Creation Flow

```
User → Frontend → Backend API → MongoDB
                      ↓
                Background Task
                      ↓
              ┌───────┴────────┐
              ▼                ▼
         ChromaDB          OpenAI API
         (Retrieve)        (Classify)
              │                │
              └────────┬───────┘
                       ▼
                  Update MongoDB
                       ↓
                  Frontend Poll
                       ↓
                  Display Results
```

### RAG Pipeline Detail

```
1. New Incident
   ↓
2. Embed Description (OpenAI Embeddings)
   ↓
3. Vector Search (ChromaDB)
   ↓ (Top-K similar docs)
4. Format Context
   ↓
5. LLM Classification Prompt
   ↓
6. OpenAI API Call → JSON Response
   ↓
7. LLM Summarization Prompt
   ↓
8. OpenAI API Call → JSON Response
   ↓
9. Store Results in MongoDB
   ↓
10. Add Incident to Vector Store
```

## Network Architecture

### Kubernetes Services

```
┌─────────────────────────────────────────────────────────────┐
│  Namespace: incident-management                             │
│                                                              │
│  Services:                                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │ frontend-service (ClusterIP)                       │    │
│  │ Port: 80 → Pod: 80                                 │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ backend-service (ClusterIP)                        │    │
│  │ Port: 8000 → Pod: 8000                             │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ mongodb-service (ClusterIP)                        │    │
│  │ Port: 27017 → Pod: 27017                           │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ chroma-service (ClusterIP)                         │    │
│  │ Port: 8000 → Pod: 8000                             │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Ingress Routing

```
incident-mgmt.example.com
│
├─ / → frontend-service:80
│
└─ /api → backend-service:8000
```

## Security Architecture

### Secrets Management
```
Kubernetes Secret: incident-secrets
├─ OPENAI_API_KEY (base64 encoded)
└─ (Future: DB credentials, API tokens)

ConfigMap: incident-config
├─ MONGODB_URI
├─ CHROMA_HOST
├─ OPENAI_MODEL
└─ (Non-sensitive config)
```

### Network Policies (Recommended)
```
Frontend → Backend: Allow
Backend → MongoDB: Allow
Backend → ChromaDB: Allow
Backend → OpenAI API: Allow (egress)
All other: Deny
```

## Scalability Design

### Horizontal Scaling
- **Backend**: HPA scales 2-10 pods based on CPU/memory
- **Frontend**: Fixed 2 replicas (stateless, low resource)
- **MongoDB**: Single instance (consider replica set for HA)
- **ChromaDB**: Single instance (consider sharding for scale)

### Vertical Scaling
- Resource limits allow pods to burst during high load
- PVCs can be expanded without downtime

### Performance Optimizations
- Async/await throughout backend
- Background tasks for AI processing
- Connection pooling for MongoDB
- Vector index optimization in ChromaDB
- Frontend code splitting and lazy loading

## Observability

### Health Checks
```
Backend:
├─ Liveness: GET /health (30s delay, 10s interval)
└─ Readiness: GET /health (10s delay, 5s interval)
```

### Metrics
- HPA metrics (CPU, memory)
- Pod resource usage
- Request latency (via ingress)
- AI processing time (application logs)

### Logging
- Structured JSON logs
- Log levels: INFO, WARNING, ERROR
- Centralized via Azure Monitor (if enabled)

## Disaster Recovery

### Backup Strategy
- **MongoDB**: Daily snapshots of PVC
- **ChromaDB**: Weekly snapshots of PVC
- **Code**: Git repository (GitHub)
- **Configs**: Kubernetes manifests in Git

### Recovery Procedures
1. Restore PVCs from snapshots
2. Redeploy from Git
3. Verify data integrity
4. Re-index KB if needed

## CI/CD Pipeline

```
Developer Push
      ↓
GitHub Repository
      ↓
GitHub Actions Trigger
      ↓
┌─────────────────┐
│  Test Stage     │
│  - Lint (ruff)  │
│  - Unit tests   │
└────────┬────────┘
         ↓
┌─────────────────┐
│  Build Stage    │
│  - Docker build │
│  - Tag images   │
└────────┬────────┘
         ↓
┌─────────────────┐
│  Push Stage     │
│  - GHCR push    │
└────────┬────────┘
         ↓
┌─────────────────┐
│  Deploy Stage   │
│  - kubectl apply│
│  - Rollout      │
└─────────────────┘
```

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend | React | 18.2 | UI framework |
| Frontend | TypeScript | 5.3 | Type safety |
| Frontend | Vite | 5.0 | Build tool |
| Backend | FastAPI | 0.109 | API framework |
| Backend | Python | 3.11 | Runtime |
| Backend | Motor | 3.3 | Async MongoDB driver |
| AI | LangChain | 0.1 | RAG orchestration |
| AI | OpenAI | 1.10 | LLM & embeddings |
| Vector DB | ChromaDB | 0.4 | Vector storage |
| Database | MongoDB | 7.0 | Document store |
| Container | Docker | 24+ | Containerization |
| Orchestration | Kubernetes | 1.28+ | Container orchestration |
| Cloud | Azure AKS | Latest | Managed Kubernetes |
| CI/CD | GitHub Actions | Latest | Automation |

## Design Decisions

### Why FastAPI?
- Native async/await support
- Automatic OpenAPI docs
- Pydantic validation
- High performance
- Modern Python features

### Why MongoDB?
- Flexible schema for incident metadata
- Good performance for document queries
- Easy to scale horizontally
- Native JSON support

### Why ChromaDB?
- Simple to deploy and manage
- Good performance for small-medium datasets
- Native Python integration
- Persistent storage support

### Why React?
- Component reusability
- Large ecosystem
- TypeScript support
- Good developer experience

### Why AKS?
- Managed Kubernetes service
- Azure integration
- Auto-scaling capabilities
- Enterprise support

## Future Architecture Considerations

### For Scale (>10K incidents/day)
- Add Redis for caching
- Implement message queue (RabbitMQ/Kafka)
- MongoDB replica set
- ChromaDB sharding
- CDN for frontend

### For High Availability
- Multi-region deployment
- Database replication
- Circuit breakers
- Rate limiting
- Chaos engineering

### For Advanced Features
- Real-time WebSocket updates
- GraphQL API
- Event sourcing
- CQRS pattern
- Microservices split
