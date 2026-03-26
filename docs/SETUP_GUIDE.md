# CTI Platform Setup Guide

## Prerequisites
- Docker + Docker Compose
- Python 3.11 (optional for local dev)

## Quick Start
1. Copy environment template:
   - `cp .env.example .env`
   - Fill API keys as needed.
2. Start services:
   - `docker-compose up -d`
3. Initialize Elasticsearch index:
   - `bash scripts/02_elasticsearch_init.sh`

## Verify
- OpenCTI: http://localhost:4000 (admin/admin)
- MISP: http://localhost (admin/admin)
- API health: http://localhost:5000/api/health

## Services
- PostgreSQL: 5432
- OpenCTI PostgreSQL: 5433
- Elasticsearch: 9201 (container 9200)
- Redis: 6380 (container 6379)
- MariaDB (MISP): 3306
- API: 5000
- Grafana: 3000
- Prometheus: 9090

## Optional
- Run collection service locally:
  - `python -m src.collection_service.main`
- Run enrichment service locally:
  - `python -m src.enrichment_service.main`
