#!/usr/bin/env bash
set -euo pipefail

ES_URL="${ELASTICSEARCH_URL:-http://localhost:9200}"

curl -s -X PUT "$ES_URL/iocs" -H 'Content-Type: application/json' -d @- <<'EOF'
{
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 0
  },
  "mappings": {
    "properties": {
      "ioc_value": {"type": "text"},
      "ioc_type": {"type": "keyword"},
      "threat_score": {"type": "float"},
      "first_seen": {"type": "date"},
      "last_seen": {"type": "date"},
      "source": {"type": "keyword"}
    }
  }
}
EOF

echo "Elasticsearch index initialized: iocs"
