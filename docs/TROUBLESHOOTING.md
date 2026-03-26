# Troubleshooting

## Containers not starting
- Check logs: `docker-compose logs -f <service>`
- Ensure ports 4000/5000/9200 are free

## Elasticsearch index missing
- Run `bash scripts/02_elasticsearch_init.sh`

## API auth fails
- Confirm API key exists in `api_keys` table
- Hashing uses SHA256; store hashed keys only

## OpenCTI/MISP not reachable
- Wait 60-90 seconds after docker start
- Verify service URLs in `.env`

## Collection services have 0 IOCs
- Verify API keys for OTX, AbuseIPDB, Shodan
- Check logs for rate limit errors
