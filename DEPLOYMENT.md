# Quick Deployment Guide

## Local Development (5 minutes)

```bash
# 1. Set up environment
cp .env.example backend/.env
# Edit backend/.env and add OPENAI_API_KEY

# 2. Start services
cd infra
docker-compose up --build

# 3. Access
# Frontend: http://localhost:3000
# API: http://localhost:8000/docs
```

## AKS Production Deployment (30 minutes)

### Prerequisites Checklist
- [ ] Azure CLI installed and logged in
- [ ] kubectl installed
- [ ] GitHub account with repo access
- [ ] OpenAI API key

### Step 1: Create AKS Cluster (10 min)

```bash
# Set variables
RESOURCE_GROUP="incident-mgmt-rg"
CLUSTER_NAME="incident-mgmt-cluster"
LOCATION="eastus"

# Create resource group
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create AKS cluster
az aks create \
  --resource-group $RESOURCE_GROUP \
  --name $CLUSTER_NAME \
  --node-count 3 \
  --node-vm-size Standard_D2s_v3 \
  --enable-addons monitoring \
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group $RESOURCE_GROUP --name $CLUSTER_NAME
```

### Step 2: Install NGINX Ingress (2 min)

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.2/deploy/static/provider/cloud/deploy.yaml

# Wait for external IP
kubectl get svc -n ingress-nginx -w
```

### Step 3: Configure GitHub Secrets (5 min)

Create Azure Service Principal:
```bash
az ad sp create-for-rbac \
  --name "github-actions-incident-mgmt" \
  --role contributor \
  --scopes /subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP \
  --sdk-auth
```

Add to GitHub Secrets (Settings → Secrets → Actions):
- `AZURE_CREDENTIALS`: Output from above command
- `AKS_RESOURCE_GROUP`: incident-mgmt-rg
- `AKS_CLUSTER_NAME`: incident-mgmt-cluster
- `OPENAI_API_KEY`: Your OpenAI key

### Step 4: Update Manifests (3 min)

Edit these files:

**infra/k8s/backend-deployment.yaml** (line 14):
```yaml
image: ghcr.io/YOUR_GITHUB_USERNAME/incident-backend:latest
```

**infra/k8s/frontend-deployment.yaml** (line 14):
```yaml
image: ghcr.io/YOUR_GITHUB_USERNAME/incident-frontend:latest
```

**infra/k8s/ingress.yaml** (line 11):
```yaml
host: your-domain.com  # Or use the NGINX external IP
```

### Step 5: Manual Deploy (5 min)

```bash
# Create namespace and secrets
kubectl create namespace incident-management
kubectl create secret generic incident-secrets \
  --from-literal=OPENAI_API_KEY=your-key \
  --namespace=incident-management

# Deploy all resources
kubectl apply -f infra/k8s/

# Wait for pods
kubectl get pods -n incident-management -w
```

### Step 6: Verify (5 min)

```bash
# Check all resources
kubectl get all -n incident-management

# Get ingress IP
kubectl get ingress -n incident-management

# Test backend
curl http://<INGRESS_IP>/api/v1/health

# View logs
kubectl logs -f deployment/backend -n incident-management
```

## CI/CD Setup

After manual deployment works:

1. Push code to GitHub
2. GitHub Actions will automatically:
   - Run tests on PRs
   - Build and deploy on push to main

## Troubleshooting

### Pods not starting
```bash
kubectl describe pod <pod-name> -n incident-management
kubectl logs <pod-name> -n incident-management
```

### Can't access services
```bash
# Check services
kubectl get svc -n incident-management

# Check ingress
kubectl describe ingress incident-ingress -n incident-management

# Port forward for testing
kubectl port-forward svc/backend-service 8000:8000 -n incident-management
```

### HPA not working
```bash
# Install metrics server if needed
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# Check HPA
kubectl get hpa -n incident-management
kubectl describe hpa backend-hpa -n incident-management
```

## Cleanup

```bash
# Delete Kubernetes resources
kubectl delete namespace incident-management

# Delete AKS cluster
az aks delete --resource-group $RESOURCE_GROUP --name $CLUSTER_NAME --yes --no-wait

# Delete resource group
az group delete --name $RESOURCE_GROUP --yes --no-wait
```

## Cost Optimization

- Use spot instances for non-production
- Enable cluster autoscaler
- Set appropriate resource limits
- Use Azure Dev/Test pricing
- Monitor with Azure Cost Management

Estimated monthly cost (3 Standard_D2s_v3 nodes): ~$200-300 USD
