# 🚀 Quran Folder - Deployment Guide

**Production deployment instructions**

---

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 8GB RAM minimum
- 50GB disk space

---

## Quick Deploy (5 minutes)

### Step 1: Start All Services

```bash
cd /Users/mac/Desktop/quranfrontier/quran
docker-compose up -d
```

### Step 2: Verify Services

```bash
docker-compose ps
```

Expected output:
```
NAME                    STATUS          PORTS
quran-api              Up (healthy)    0.0.0.0:8000->8000/tcp
quran-db               Up (healthy)    0.0.0.0:5432->5432/tcp
quran-neo4j            Up (healthy)    0.0.0.0:7474->7474/tcp, 0.0.0.0:7687->7687/tcp
quran-redis            Up (healthy)    0.0.0.0:6379->6379/tcp
```

### Step 3: Access Services

- **API:** http://localhost:8000
- **Neo4j Browser:** http://localhost:7474
- **Health Check:** http://localhost:8000/health

---

## Production Deployment

### Step 1: Configure Environment

Create `.env` file:

```bash
# Database
POSTGRES_USER=your_user
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=quran

# Neo4j
NEO4J_AUTH=neo4j/your_secure_password

# API
API_KEY=your_api_key
SECRET_KEY=your_secret_key
```

### Step 2: Build Production Image

```bash
docker-compose -f docker-compose.prod.yml build
```

### Step 3: Deploy to Production

```bash
# Using docker-compose
docker-compose -f docker-compose.prod.yml up -d

# Or using Kubernetes
kubectl apply -f kubernetes/
```

---

## Kubernetes Deployment

### Step 1: Configure Cluster

```bash
kubectl config use-context your-production-context
```

### Step 2: Apply Manifests

```bash
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/secrets.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/ingress.yaml
```

### Step 3: Verify Deployment

```bash
kubectl get pods -n quran
kubectl get services -n quran
kubectl get ingress -n quran
```

---

## Monitoring

### Prometheus Metrics

Access metrics at: http://localhost:8000/metrics

### Health Checks

- **API:** http://localhost:8000/health
- **Database:** docker-compose exec db pg_isready
- **Neo4j:** docker-compose exec neo4j neo4j status
- **Redis:** docker-compose exec redis redis-cli ping

### Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f quran-api
```

---

## Backup & Restore

### Backup Database

```bash
# PostgreSQL
docker-compose exec db pg_dump -U user quran > backup.sql

# Neo4j
docker-compose exec neo4j neo4j-admin dump --to=/backups/neo4j.dump
```

### Restore Database

```bash
# PostgreSQL
docker-compose exec -T db psql -U user quran < backup.sql

# Neo4j
docker-compose exec neo4j neo4j-admin load --from=/backups/neo4j.dump
```

---

## Scaling

### Horizontal Scaling

```bash
# Scale API service
docker-compose up -d --scale quran-api=3

# Or with Kubernetes
kubectl scale deployment quran-api --replicas=3
```

### Vertical Scaling

Edit `docker-compose.yml`:

```yaml
services:
  quran-api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

---

## Troubleshooting

### Service Won't Start

```bash
# Check logs
docker-compose logs quran-api

# Restart service
docker-compose restart quran-api

# Rebuild image
docker-compose build quran-api
```

### Database Connection Issues

```bash
# Check database status
docker-compose exec db pg_isready

# Restart database
docker-compose restart db
```

### Neo4j Issues

```bash
# Check Neo4j status
docker-compose exec neo4j neo4j status

# Restart Neo4j
docker-compose restart neo4j
```

---

## Security

### Update Default Passwords

```bash
# Change Neo4j password
docker-compose exec neo4j neo4j-admin set-initial-password new_password

# Change PostgreSQL password
docker-compose exec db psql -U postgres -c "ALTER USER user WITH PASSWORD 'new_password';"
```

### Enable HTTPS

Configure ingress with TLS:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: quran-ingress
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - quran.example.com
    secretName: quran-tls
```

---

*Deployment Guide - March 17, 2026*
