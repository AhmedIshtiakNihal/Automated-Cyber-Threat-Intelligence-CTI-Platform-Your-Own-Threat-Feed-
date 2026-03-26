# CTI Platform API Documentation

## Authentication
All endpoints (except `/api/health`) require `Authorization: Bearer <api_key>`.

## Endpoints

### GET /api/iocs
Query IOCs with optional filters:
- `type`: ioc type
- `limit`: max results
- `score_min`: minimum threat score

### GET /api/iocs/{id}
Fetch IOC details and enrichments.

### POST /api/iocs/lookup
Body:
```json
{"ioc_value": "example.com", "ioc_type": "domain"}
```

### GET /api/actors
List known threat actors.

### GET /api/actors/{id}/indicators
List indicators linked to actor.

### GET /api/actors/{id}/ttps
List MITRE ATT&CK techniques for actor.

### GET /api/analytics/summary
Summary metrics.

### GET /api/analytics/threats
Top actors by IOC count.

### GET /api/analytics/sources
IOC counts by source.

## Metrics
- `/metrics` exposes Prometheus metrics.
