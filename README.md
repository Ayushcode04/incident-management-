# GenAI-Driven Incident Management System

A production-grade incident management platform powered by GenAI, RAG (Retrieval-Augmented Generation), and modern cloud-native technologies.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         INGRESS (NGINX)                          │
│                    incident-mgmt.example.com                     │
└────────────┬────────────────────────────────────┬────────────────┘
             │                                    │
             ▼                                    ▼
    ┌────────────────┐                  ┌────────────────┐
    │   Frontend     │                  │   Backend      │
    │   (React)      │◄─────────────────│   (FastAPI)    │
    └────────────────┘                  └────┬───────┬───┘
                                             │       │
                    ┌────────────────────────┘       └──────────────┐
                    ▼                                               ▼
           ┌─────────────────┐                            ┌─────────────────┐
           │    MongoDB      │                            │   ChromaDB      │
           │  (Incidents)    │                            │  (Vectors)      │
           └─────────────────┘                            └─────────────────┘
```

### Key Components

- **Backend**: FastAPI-based REST API with async support
- **Frontend**: React + TypeScript SPA
- **Database**: MongoDB for incident storage
- **Vector Store**: ChromaDB for RAG embeddings
- **LLM**: OpenAI GPT-4 for classification and summarization
- **Embeddings**: OpenAI text-embedding-3-small
- **Orchestration**: Kubernetes (AKS)
- **CI/CD**: GitHub Actions

## 🚀 Features

### Core Functionality
- **Incident Ingestion**: REST API for creating and managing incidents
- **AI Classification**: Automatic severity (P0-P4) and category classification
- **RAG-Powered Insights**: Retrieves similar incidents and runbooks for context
- **Smart Summarization**: Generates concise summaries and recommended actions
- **Human Feedback Loop**: Override AI classifications and provide feedback
- **Real-time Updates**: Frontend polls for AI processing results

### Technical Features
- Async/await throughout for high performance
- Background task processing for AI operations
- Vector similarity search for incident retrieval
- Structured LLM prompts with JSON output
- Comprehensive error handling and logging
- Health checks and metrics endpoints
- Horizontal Pod Autoscaling (HPA)
- Persistent storage for data and vectors

## 📋 Prerequisites

### Local Development
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- OpenAI API key

### Production Deployment
- Azure account with AKS cluster
- kubectl configured for your cluster
- GitHub account for CI/CD
- Container registry access (GitHub Container Registry)

## 🛠️ Local Development Setup

### 1. Clone and Configure

```bash
git clone <your-repo>
cd incident-management

# Copy environment template
cp .env.example backend/.env

# Edit backend/.env and add your OpenAI API key
# OPENAI_API_KEY=sk-...
```

### 2. Run with Docker Compose

```bash
cd infra
docker-compose up --build
```

This starts:
- MongoDB on `localhost:27017`
- Backend API on `http://localhost:8000`
- Frontend UI on `http://localhost:3000`

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### 4. Create Your First Incident

1. Navigate to http://localhost:3000
2. Click "Create New"
3. Fill in incident details:
   - Title: "Database connection timeout"
   - Description: "Production database not responding to queries"
   - Service: "user-service"
   - Reporter: your-email@example.com
4. Submit and wait for AI processing (3-5 seconds)
5. View AI-generated classification and recommendations

## 🧪 Running Tests

### Backend Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

### Linting

```bash
cd backend
ruff check app/
```

## ☁️ Azure Kubernetes Service (AKS) Deployment

### 1. Provision AKS Cluster

```bash
# Create resource group
az group create --name incident-mgmt-rg --location eastus

# Create AKS cluster
az aks create \
  --resource-group incident-mgmt-rg \
  --name incident-mgmt-cluster \
  --node-count 3 \
  --node-vm-size Standard_D2s_v3 \
  --enable-addons monitoring \
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group incident-mgmt-rg --name incident-mgmt-cluster
```

### 2. Install NGINX Ingress Controller

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.2/deploy/static/provider/cloud/deploy.yaml
```

### 3. Configure Secrets

```bash
# Create namespace
kubectl create namespace incident-management

# Create OpenAI API key secret
kubectl create secret generic incident-secrets \
  --from-literal=OPENAI_API_KEY=your-openai-key \
  --namespace=incident-management
```

### 4. Update Kubernetes Manifests

Edit the following files with your values:

**infra/k8s/backend-deployment.yaml**:
```yaml
image: ghcr.io/<YOUR_GITHUB_USERNAME>/incident-backend:latest
```

**infra/k8s/frontend-deployment.yaml**:
```yaml
image: ghcr.io/<YOUR_GITHUB_USERNAME>/incident-frontend:latest
```

**infra/k8s/ingress.yaml**:
```yaml
host: your-domain.com  # Replace with your domain
```

### 5. Deploy to AKS

```bash
kubectl apply -f infra/k8s/
```

### 6. Verify Deployment

```bash
# Check pods
kubectl get pods -n incident-management

# Check services
kubectl get svc -n incident-management

# Check ingress
kubectl get ingress -n incident-management

# View logs
kubectl logs -f deployment/backend -n incident-management
```

## 🔄 CI/CD with GitHub Actions

### Required GitHub Secrets

Configure these in your GitHub repository settings (Settings → Secrets and variables → Actions):

| Secret Name | Description | Example |
|-------------|-------------|---------|
| `AZURE_CREDENTIALS` | Azure service principal JSON | `{"clientId": "...", "clientSecret": "...", ...}` |
| `AKS_RESOURCE_GROUP` | Azure resource group name | `incident-mgmt-rg` |
| `AKS_CLUSTER_NAME` | AKS cluster name | `incident-mgmt-cluster` |
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |

### Create Azure Service Principal

```bash
az ad sp create-for-rbac \
  --name "github-actions-incident-mgmt" \
  --role contributor \
  --scopes /subscriptions/<SUBSCRIPTION_ID>/resourceGroups/incident-mgmt-rg \
  --sdk-auth
```

Copy the JSON output to `AZURE_CREDENTIALS` secret.

### Workflow Triggers

- **Pull Requests**: Runs tests and linting
- **Push to main**: Runs tests, builds Docker images, pushes to registry, deploys to AKS

### Manual Deployment

```bash
# Trigger workflow manually
gh workflow run ci-cd.yaml
```

## 📊 Monitoring and Observability

### Health Checks

- **Backend Health**: `GET /health`
- **Metrics**: `GET /metrics`

### Kubernetes Monitoring

```bash
# View HPA status
kubectl get hpa -n incident-management

# View resource usage
kubectl top pods -n incident-management

# View events
kubectl get events -n incident-management --sort-by='.lastTimestamp'
```

### Logs

```bash
# Backend logs
kubectl logs -f deployment/backend -n incident-management

# Frontend logs
kubectl logs -f deployment/frontend -n incident-management

# MongoDB logs
kubectl logs -f deployment/mongodb -n incident-management
```

## 🔧 Configuration

### Environment Variables

See `.env.example` for all available configuration options.

### Key Configuration Points

- **Severity Levels**: P0 (critical) to P4 (informational)
- **Categories**: infrastructure, application, network, database, security, other
- **RAG Retrieval**: Top-K similar documents (default: 5)
- **LLM Model**: gpt-4-turbo-preview (configurable)
- **Embeddings**: text-embedding-3-small

### Scaling Configuration

**HPA Settings** (infra/k8s/backend-hpa.yaml):
- Min replicas: 2
- Max replicas: 10
- CPU threshold: 70%
- Memory threshold: 80%

## 📚 API Documentation

### Endpoints

#### Create Incident
```http
POST /api/v1/incidents
Content-Type: application/json

{
  "title": "Database outage",
  "description": "Production DB not responding",
  "service": "user-service",
  "reporter": "user@example.com",
  "tags": ["database", "production"]
}
```

#### Get Incident
```http
GET /api/v1/incidents/{incident_id}
```

#### List Incidents
```http
GET /api/v1/incidents?severity=P1&status=open&limit=50
```

#### Add Feedback
```http
POST /api/v1/incidents/{incident_id}/feedback
Content-Type: application/json

{
  "severity": "P0",
  "category": "infrastructure",
  "feedback_notes": "Actually more critical than AI suggested"
}
```

Full API documentation available at: `http://localhost:8000/docs`

## 🗂️ Project Structure

```
incident-management/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── models/       # Pydantic models
│   │   ├── services/     # Business logic
│   │   ├── db/           # Database connections
│   │   ├── rag/          # RAG pipeline
│   │   ├── config.py     # Configuration
│   │   └── main.py       # FastAPI app
│   ├── tests/            # Unit tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── services/     # API client
│   │   └── types/        # TypeScript types
│   ├── Dockerfile
│   └── package.json
├── kb/                   # Knowledge base (runbooks)
├── infra/
│   ├── k8s/             # Kubernetes manifests
│   └── docker-compose.yaml
├── .github/
│   └── workflows/       # CI/CD pipelines
└── README.md
```

## 🔐 Security Considerations

- Store secrets in Kubernetes Secrets, never in code
- Use RBAC for AKS access control
- Enable network policies for pod-to-pod communication
- Rotate OpenAI API keys regularly
- Use TLS/SSL for ingress (configure cert-manager)
- Implement rate limiting on API endpoints
- Sanitize user inputs to prevent injection attacks

## 🐛 Troubleshooting

### Backend won't start
- Check OpenAI API key is set correctly
- Verify MongoDB connection string
- Check logs: `kubectl logs deployment/backend -n incident-management`

### AI processing not working
- Verify OpenAI API key has credits
- Check ChromaDB is running and accessible
- Review RAG service logs for errors

### Frontend can't reach backend
- Verify ingress is configured correctly
- Check service endpoints: `kubectl get endpoints -n incident-management`
- Ensure CORS origins are configured

### HPA not scaling
- Verify metrics-server is installed: `kubectl get deployment metrics-server -n kube-system`
- Check resource requests/limits are set on pods
- Review HPA status: `kubectl describe hpa backend-hpa -n incident-management`

## 📈 Future Enhancements

- [ ] Fine-tune LLM on historical incident data
- [ ] Implement real-time notifications (Slack, PagerDuty)
- [ ] Add incident timeline and collaboration features
- [ ] Implement advanced analytics and dashboards
- [ ] Add multi-tenancy support
- [ ] Integrate with ITSM tools (ServiceNow, Jira)
- [ ] Implement automated remediation workflows
- [ ] Add support for incident templates
- [ ] Implement role-based access control (RBAC)
- [ ] Add audit logging and compliance features

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Documentation: See `/docs` folder
- API Docs: http://your-domain.com/docs
