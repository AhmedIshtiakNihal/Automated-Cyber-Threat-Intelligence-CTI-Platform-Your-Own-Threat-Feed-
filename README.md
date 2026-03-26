# 🛡️ Automated Cyber Threat Intelligence (CTI) Platform

A fully automated, self-hosted threat intelligence platform that continuously collects Indicators of Compromise (IOCs) from multiple OSINT sources, enriches them with contextual data, deduplicates indicators, and exposes them through a REST API — all orchestrated via Docker containers with Prometheus/Grafana monitoring.

![Grafana Dashboard](screenshots/15_CTI_Platform_Dashboard.png)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Services & Ports](#services--ports)
- [Database Schema](#database-schema)
- [API Reference](#api-reference)
- [Collection Pipeline](#collection-pipeline)
- [Enrichment Engine](#enrichment-engine)
- [Threat Scoring](#threat-scoring)
- [Monitoring & Dashboards](#monitoring--dashboards)
- [Screenshots](#screenshots)
- [Testing](#testing)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements](#future-enhancements)
- [License](#license)

---

## Overview

This platform addresses the core challenge in threat intelligence operations: **aggregating, normalizing, and enriching IOCs from disparate sources into a single, queryable intelligence database.**

The system ingests threat data from 8+ OSINT feeds (AlienVault OTX, AbuseIPDB, Phishtank, CISA KEV, Shodan, URLhaus, Feodo Tracker, ThreatFox), runs it through a multi-stage enrichment pipeline (VirusTotal, IPInfo, WHOIS, Passive DNS, CVE linkage, malware classification), computes a confidence-based threat score, and stores everything in PostgreSQL with Elasticsearch indexing.

A Flask REST API with token-based authentication exposes the intelligence for SIEM/SOAR integration, while OpenCTI and MISP provide graph-based threat relationship visualization and event correlation.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    CTI PLATFORM - SYSTEM ARCHITECTURE                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                   COLLECTION LAYER (Python)                       │  │
│  │  AlienVault OTX │ AbuseIPDB │ Phishtank │ CISA KEV              │  │
│  │  Shodan │ URLhaus │ Feodo Tracker │ ThreatFox                    │  │
│  │  ► Scheduled via APScheduler (every 6 hours)                     │  │
│  │  ► Hash-based deduplication (SHA-256 of value+type)              │  │
│  └──────────────────────────┬────────────────────────────────────────┘  │
│                             ▼                                           │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                  ENRICHMENT LAYER (Python)                        │  │
│  │  VirusTotal │ IPInfo │ WHOIS │ Passive DNS │ CVE │ Malware       │  │
│  │  ► Threat scoring: VT ratio × 0.4 + source × 0.3 + ...          │  │
│  │  ► Confidence scoring per enrichment (0–1 scale)                 │  │
│  └──────────────────────────┬────────────────────────────────────────┘  │
│                             ▼                                           │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │              DATA STORAGE (PostgreSQL + Elasticsearch)            │  │
│  │  PostgreSQL: IOCs, enrichments, actors, API keys, logs           │  │
│  │  Elasticsearch: Full-text search, aggregations, time-series      │  │
│  │  Redis: Caching, rate-limit tracking, job queues                 │  │
│  └──────────────────────────┬────────────────────────────────────────┘  │
│                             ▼                                           │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                   API LAYER (Flask + Gunicorn)                    │  │
│  │  GET /api/iocs ─── GET /api/actors ─── GET /api/analytics        │  │
│  │  POST /api/iocs/lookup ─── GET /metrics (Prometheus)             │  │
│  │  ► Bearer token authentication (SHA-256 key hash)                │  │
│  └──────────────────────────┬────────────────────────────────────────┘  │
│                             ▼                                           │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │             MONITORING (Prometheus + Grafana)                     │  │
│  │  Scrape targets: API server, collection service, enrichment      │  │
│  │  Dashboard: Request rates, memory, uptime, GC activity           │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Features

- **Multi-source IOC collection** — 8 OSINT feeds with scheduled polling (APScheduler)
- **Intelligent deduplication** — SHA-256 hash-based, merges sources and updates `last_seen`
- **6-enricher pipeline** — VirusTotal, IPInfo, WHOIS, Passive DNS, CVE linkage, malware classification
- **Confidence-based threat scoring** — Weighted algorithm (0–10 scale) combining detection ratio, source reliability, recency, and enrichment depth
- **REST API with authentication** — Flask API with Bearer token auth, filterable queries, analytics endpoints
- **21 seeded threat actors** — APT1, APT28, APT29, Lazarus Group, Emotet, and more with MITRE ATT&CK TTPs
- **IOC–Actor correlation** — Automated linking of indicators to known threat groups
- **OpenCTI integration** — STIX 2.1 indicator creation and relationship mapping
- **MISP integration** — Event-based sharing and attribute correlation
- **Prometheus + Grafana monitoring** — Real-time API performance, memory usage, and service health dashboards
- **Full Docker orchestration** — 16 containerized services with health checks and dependency management
- **PostgreSQL + Elasticsearch** — Relational storage with full-text search indexing

![IOC-Actor Correlation](screenshots/16_ioc_actor_links.png)

---

## Tech Stack

| Component | Technology | Purpose |
|---|---|---|
| **Collection** | Python 3.11 + APScheduler | Multi-source IOC ingestion with cron scheduling |
| **Enrichment** | Python 3.11 | Parallel enrichment with confidence scoring |
| **Database** | PostgreSQL 14 | Relational IOC storage with JSONB enrichment data |
| **Search** | Elasticsearch 8 | Full-text IOC search and aggregation analytics |
| **Cache** | Redis 7 | Rate limiting, job queues, session caching |
| **API** | Flask 3.0 + Gunicorn | RESTful API with SQLAlchemy ORM |
| **Threat Intel** | OpenCTI + MISP | STIX 2.1 graph modeling + event correlation |
| **Monitoring** | Prometheus + Grafana | Metrics collection and real-time dashboards |
| **Storage** | MinIO | S3-compatible object storage for artifacts |
| **Messaging** | RabbitMQ | Message broker for OpenCTI workers |
| **Containers** | Docker + docker-compose | Full orchestration of 16 services |

---

## Project Structure

```
Project_A_CTI_Platform/
├── docker-compose.yml              # Full 16-service orchestration
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template (copy to .env)
│
├── src/
│   ├── collection_service/
│   │   ├── main.py                 # APScheduler orchestrator
│   │   ├── collectors/             # 8 source-specific collectors
│   │   │   ├── alienvault.py       # AlienVault OTX API
│   │   │   ├── abuseipdb.py        # AbuseIPDB API
│   │   │   ├── phishtank.py        # Phishtank RSS feed
│   │   │   ├── cisa.py             # CISA KEV feed
│   │   │   ├── shodan_collector.py # Shodan API
│   │   │   ├── urlhaus.py          # URLhaus abuse.ch
│   │   │   ├── feodo.py            # Feodo Tracker
│   │   │   └── threatfox.py        # ThreatFox abuse.ch
│   │   ├── deduplicator.py         # Hash-based IOC dedup
│   │   └── database.py             # PostgreSQL connection
│   │
│   ├── enrichment_service/
│   │   ├── main.py                 # Enrichment worker loop
│   │   ├── enrichers/              # 6 enrichment modules
│   │   │   ├── virustotal.py       # VT detection ratios
│   │   │   ├── ipinfo.py           # Geolocation & ASN
│   │   │   ├── whois_enricher.py   # Domain registration
│   │   │   ├── passive_dns.py      # Historical DNS records
│   │   │   ├── cve_linkage.py      # CVE association
│   │   │   └── malware_classifier.py
│   │   ├── scoring.py              # Threat score algorithm
│   │   └── database.py
│   │
│   ├── api_server/
│   │   ├── main.py                 # Flask app entry point
│   │   ├── routes/
│   │   │   ├── iocs.py             # IOC CRUD + lookup
│   │   │   ├── actors.py           # Threat actor queries
│   │   │   └── analytics.py        # Summary & top threats
│   │   ├── auth.py                 # Bearer token authentication
│   │   └── db.py                   # SQLAlchemy engine
│   │
│   ├── opencti_connector/          # STIX 2.1 integration
│   └── misp_connector/             # MISP event sync
│
├── database/
│   ├── schema.sql                  # 8 tables + 2 analytics views
│   ├── seed_data.sql               # 21 threat actors + API keys
│   └── seed_realistic_data.sql     # 1300+ IOCs with enrichments
│
├── docker/                         # Service Dockerfiles
│   ├── Dockerfile.api
│   ├── Dockerfile.collection
│   └── Dockerfile.enrichment
│
├── monitoring/
│   ├── prometheus_config.yml       # Scrape config
│   ├── grafana_datasource.yml      # Prometheus datasource
│   └── grafana_dashboards/         # Provisioned dashboards
│
├── config/
│   └── cti_config.py               # Centralized config
│
├── scripts/
│   ├── 01_phase1_init.sh           # Environment bootstrap
│   └── 02_elasticsearch_init.sh    # ES index setup
│
├── tests/
│   ├── test_api.py
│   ├── test_collectors.py
│   └── test_enrichers.py
│
├── docs/
│   ├── SETUP_GUIDE.md
│   ├── API_DOCUMENTATION.md
│   ├── SOURCE_INTEGRATION_GUIDE.md
│   └── TROUBLESHOOTING.md
│
└── screenshots/                    # 16 evidence screenshots
```

---

## Prerequisites

- **Docker** 24+ and **Docker Compose** v2
- **8 GB RAM** minimum (16 GB recommended for full stack with OpenCTI/MISP)
- **Python 3.11** (optional — for local development only)
- API keys for OSINT sources (see [Configuration](#configuration))

---

## Quick Start

**1. Clone and configure:**
```bash
git clone https://github.com/AhmedIshtiakNihal/Automated-Cyber-Threat-Intelligence-CTI-Platform-Your-Own-Threat-Feed-.git
cd Automated-Cyber-Threat-Intelligence-CTI-Platform-Your-Own-Threat-Feed-
cp .env.example .env
# Edit .env with your API keys
```

**2. Start core services:**
```bash
# Lightweight (core platform — ~2 GB RAM):
docker-compose up -d postgres_cti elasticsearch_cti redis_cti api_server prometheus grafana

# Full stack (includes OpenCTI + MISP — needs 8+ GB RAM):
docker-compose up -d
```

**3. Wait for initialization (30–60 seconds), then verify:**
```bash
# Check all containers are healthy
docker ps

# Test API
curl http://localhost:5000/api/health
# → {"status": "ok"}

# Query IOCs (authenticated)
curl -s "http://localhost:5000/api/iocs?limit=5" \
  -H "Authorization: Bearer cti_api_key_2026"
```

![Docker Containers Running](screenshots/01_docker_containers.png)

---

## Services & Ports

| Service | Port | Description |
|---|---|---|
| **API Server** | `5000` | Flask REST API + Prometheus metrics |
| **PostgreSQL** | `5432` | Primary IOC database |
| **Elasticsearch** | `9201` | Full-text search & analytics |
| **Redis** | `6380` | Caching & rate limiting |
| **Grafana** | `3000` | Monitoring dashboards (admin/admin) |
| **Prometheus** | `9090` | Metrics aggregation |
| **OpenCTI** | `4000` | Threat intel platform (admin@opencti.io) |
| **MISP** | `80` | Event-based intel sharing |
| **MinIO** | `9000` | S3-compatible object storage |
| **RabbitMQ** | `5672` | Message broker for OpenCTI |

![Elasticsearch Health](screenshots/11_elasticsearch_health.png)

---

## Database Schema

The platform uses **8 core tables** and **2 analytics views**:

| Table | Purpose | Key Columns |
|---|---|---|
| `iocs` | Indicators of Compromise | `ioc_value`, `ioc_type`, `threat_score`, `status` |
| `enrichments` | Enrichment data per IOC | `enricher_name`, `data` (JSONB), `confidence` |
| `sources` | OSINT feed metadata | `name`, `feed_url`, `reliability_score` |
| `threat_actors` | APT groups & threat actors | `name`, `aliases`, `ttps`, `known_malware` |
| `ioc_threat_actor_links` | IOC ↔ Actor correlations | `ioc_id`, `actor_id`, `confidence` |
| `api_keys` | API authentication tokens | `key_hash` (SHA-256), `rate_limit` |
| `collection_logs` | Collection run history | `iocs_collected`, `duration_seconds` |
| `enrichment_logs` | Enrichment run history | `iocs_processed`, `iocs_enriched` |

**Views:** `ioc_summary_by_type` and `enrichment_coverage_view` provide pre-computed analytics.

![Database Tables](screenshots/02_database_tables.png)

### IOC Distribution

The database supports 5 IOC types: `ip`, `domain`, `url`, `sha256`, and `md5`.

![IOC Distribution](screenshots/03_ioc_distribution.png)

### Threat Actors

21 seeded threat actor profiles with country of origin, known aliases, MITRE ATT&CK TTPs, and associated malware families:

![Threat Actors](screenshots/04_threat_actors.png)

---

## API Reference

All endpoints (except `/api/health`) require authentication:

```
Authorization: Bearer cti_api_key_2026
```

### Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check (no auth) |
| `GET` | `/api/iocs` | List IOCs (filterable) |
| `GET` | `/api/iocs/<id>` | IOC details + enrichments |
| `POST` | `/api/iocs/lookup` | Check if IOC exists |
| `GET` | `/api/actors` | List threat actors |
| `GET` | `/api/actors/<id>/indicators` | IOCs linked to actor |
| `GET` | `/api/actors/<id>/ttps` | MITRE ATT&CK techniques |
| `GET` | `/api/analytics/summary` | Platform summary stats |
| `GET` | `/api/analytics/threats` | Top threat actors by IOC count |
| `GET` | `/api/analytics/sources` | IOC contribution by source |
| `GET` | `/metrics` | Prometheus metrics (no auth) |

### Query Parameters (IOCs)

| Parameter | Type | Description |
|---|---|---|
| `type` | string | Filter by IOC type (`ip`, `domain`, `url`, `sha256`, `md5`) |
| `limit` | int | Max results (default: 100) |
| `score_min` | float | Minimum threat score (0–10) |

### Example Responses

**GET /api/iocs?limit=5:**

![API IOCs Response](screenshots/08_api_get_iocs.png)

**GET /api/actors:**

![API Actors Response](screenshots/09_api_actors.png)

**GET /api/analytics/summary:**

![API Analytics](screenshots/10_api_analytics_summary.png)

**GET /api/health:**

![API Health](screenshots/07_api_health.png)

---

## Collection Pipeline

The collection service runs on a 6-hour schedule via APScheduler, polling 8 OSINT sources:

1. **Fetch** — Each collector queries its source API/feed
2. **Parse** — Raw responses are normalized to a standard IOC format
3. **Deduplicate** — `SHA-256(ioc_value | ioc_type)` is checked against existing records
4. **Store** — New IOCs are inserted; existing ones have `occurrences_count` incremented and `last_seen` updated

```python
# Deduplication algorithm (simplified)
ioc_hash = hashlib.sha256(f"{ioc_value}|{ioc_type}".encode()).hexdigest()

# PostgreSQL upsert
INSERT INTO iocs (..., ioc_hash, ...)
VALUES (...)
ON CONFLICT (ioc_hash) DO UPDATE
    SET occurrences_count = iocs.occurrences_count + 1,
        last_seen = NOW()
```

### Collection Sources

| Source | Feed Type | IOC Types | Rate Limit |
|---|---|---|---|
| AlienVault OTX | REST API | IPs, domains, hashes, URLs | 1000/day |
| AbuseIPDB | REST API | IPs with abuse scores | 15/day (free) |
| Phishtank | RSS/CSV | Phishing URLs | Unlimited |
| CISA KEV | JSON feed | CVEs with exploits | Unlimited |
| Shodan | REST API | IPs, services, CVEs | 1/sec (free) |
| URLhaus | RSS/JSON | Malicious URLs | Unlimited |
| Feodo Tracker | CSV | C2 server IPs | Unlimited |
| ThreatFox | REST API | Mixed IOCs | Unlimited |

![Collection Service Logs](screenshots/12_collection_service_logs.png)

---

## Enrichment Engine

Every IOC passes through 6 enrichment modules:

| Enricher | Data Provided | Confidence |
|---|---|---|
| **VirusTotal** | Detection ratio, scan date, vendor list | 0.5 – 0.95 |
| **IPInfo** | Country, ISP, ASN, organization | 0.7 – 0.95 |
| **WHOIS** | Registrar, creation/expiration date | 0.6 – 0.90 |
| **Passive DNS** | Historical DNS resolutions | 0.5 – 0.85 |
| **CVE Linkage** | Associated CVE-IDs, CVSS scores | 0.6 – 0.90 |
| **Malware Classifier** | Malware family, confidence score | 0.3 – 0.95 |

Enrichment data is stored as JSONB in PostgreSQL, allowing flexible querying:

```sql
SELECT e.enricher_name, e.data->>'country' AS country, e.confidence
FROM enrichments e
JOIN iocs i ON i.id = e.ioc_id
WHERE i.ioc_value = '185.220.101.34';
```

![Enrichment Coverage](screenshots/05_enrichment_coverage.png)

![Enrichment Service Logs](screenshots/13_enrichment_service_logs.png)

---

## Threat Scoring

Each IOC receives a composite threat score (0–10) calculated from weighted factors:

```
threat_score = (vt_detection_ratio × 0.4)
             + (source_reliability  × 0.3)
             + (recency_factor      × 0.2)
             + (enrichment_depth    × 0.1)
```

| Factor | Weight | Calculation |
|---|---|---|
| VT Detection Ratio | 40% | `detected / total` from VirusTotal |
| Source Reliability | 30% | Pre-configured per source (0–1) |
| Recency | 20% | Decay function based on `last_seen` |
| Enrichment Depth | 10% | `count(enrichments) / max_enrichers` |

![Threat Score Distribution](screenshots/06_threat_score_distribution.png)

---

## Monitoring & Dashboards

### Prometheus

All services expose `/metrics` endpoints scraped by Prometheus every 15 seconds:

- **API Server** (`api_server:5000`) — Request counts, response codes, latency
- **Collection Service** (`collection_service:8000`) — IOCs fetched, collection duration
- **Enrichment Service** (`enrichment_service:8000`) — IOCs enriched, enrichment latency

![Prometheus Targets](screenshots/14_prometheus_metrics.png)

### Grafana Dashboard

The CTI Platform Dashboard provides real-time visibility into:

- **API Request Rate** — Requests per second by endpoint
- **Response Status Codes** — HTTP 200/400/500 distribution
- **Total API Requests** — Cumulative request counter
- **Process Memory** — Resident and virtual memory usage
- **Process Uptime** — Service availability tracking
- **GC Activity** — Python garbage collection by generation

Access at: `http://localhost:3000` (login: `admin` / `admin`)

![Grafana Dashboard](screenshots/15_CTI_Platform_Dashboard.png)

---

## Screenshots

<details>
<summary><b>Click to expand all 16 screenshots</b></summary>

| # | Screenshot | Description |
|---|---|---|
| 1 | ![Docker](screenshots/01_docker_containers.png) | Docker containers running |
| 2 | ![Schema](screenshots/02_database_tables.png) | Database tables |
| 3 | ![IOCs](screenshots/03_ioc_distribution.png) | IOC distribution by type |
| 4 | ![Actors](screenshots/04_threat_actors.png) | Threat actor profiles |
| 5 | ![Enrichment](screenshots/05_enrichment_coverage.png) | Enrichment coverage stats |
| 6 | ![Scores](screenshots/06_threat_score_distribution.png) | Threat score distribution |
| 7 | ![Health](screenshots/07_api_health.png) | API health check |
| 8 | ![IOCs API](screenshots/08_api_get_iocs.png) | GET /api/iocs response |
| 9 | ![Actors API](screenshots/09_api_actors.png) | GET /api/actors response |
| 10 | ![Analytics](screenshots/10_api_analytics_summary.png) | Analytics summary |
| 11 | ![ES](screenshots/11_elasticsearch_health.png) | Elasticsearch cluster |
| 12 | ![Collection](screenshots/12_collection_service_logs.png) | Collection pipeline logs |
| 13 | ![Enrichment](screenshots/13_enrichment_service_logs.png) | Enrichment pipeline logs |
| 14 | ![Prometheus](screenshots/14_prometheus_metrics.png) | Prometheus targets |
| 15 | ![Grafana](screenshots/15_CTI_Platform_Dashboard.png) | Grafana CTI dashboard |
| 16 | ![Correlation](screenshots/16_ioc_actor_links.png) | IOC-Actor correlation |

</details>

---

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install -r requirements.txt

# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_api.py -v
python -m pytest tests/test_collectors.py -v
python -m pytest tests/test_enrichers.py -v
```

Test coverage includes:
- **API tests** — Endpoint responses, authentication, error handling
- **Collector tests** — Source parsing, deduplication logic
- **Enricher tests** — Scoring algorithm, enrichment data validation

---

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

### Required Variables

| Variable | Description |
|---|---|
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | Database name |
| `OTX_API_KEY` | AlienVault OTX API key |
| `ABUSEIPDB_API_KEY` | AbuseIPDB API key |
| `VT_API_KEY` | VirusTotal API key |
| `SHODAN_API_KEY` | Shodan API key |
| `IPINFO_TOKEN` | IPInfo.io token |

### Getting API Keys

| Source | Registration | Free Tier |
|---|---|---|
| [AlienVault OTX](https://otx.alienvault.com/) | Free account | 1000 req/day |
| [AbuseIPDB](https://www.abuseipdb.com/) | Free account | 15 req/day |
| [VirusTotal](https://www.virustotal.com/) | Free account | 4 req/min |
| [Shodan](https://www.shodan.io/) | Free account | 1 req/sec |
| [IPInfo.io](https://ipinfo.io/) | Free account | 1000 req/month |

---

## Troubleshooting

### Containers not starting
```bash
docker-compose logs -f <service_name>
# Check if ports 5000/5432/9200 are already in use
sudo lsof -i :5000
```

### Elasticsearch index missing
```bash
bash scripts/02_elasticsearch_init.sh
```

### API authentication fails
- Ensure the API key exists in the `api_keys` table
- Keys are stored as SHA-256 hashes; the Bearer token is hashed before lookup

### OpenCTI/MISP not reachable
- These services take 60–90 seconds to fully initialize
- Verify URLs and credentials in `.env`

### Collection returning 0 IOCs
- Verify API keys are set in `.env`
- Check rate limits — some free tiers have daily caps
- Review logs: `docker-compose logs collection_service`

See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for more details.

---

## Future Enhancements

- [ ] YARA rule integration for hash-based malware classification
- [ ] Daily PDF/HTML intelligence digest generation
- [ ] Slack/email alerting for high-severity IOCs
- [ ] STIX/TAXII feed export for downstream consumers
- [ ] Role-based access control (RBAC) for multi-tenant deployments
- [ ] Elasticsearch-backed IOC search autocomplete
- [ ] Docker Swarm / Kubernetes deployment manifests
- [ ] CI/CD pipeline with automated testing

---

## License

This project is for educational and portfolio demonstration purposes. All OSINT data sources are used within their respective free-tier API terms of service.
