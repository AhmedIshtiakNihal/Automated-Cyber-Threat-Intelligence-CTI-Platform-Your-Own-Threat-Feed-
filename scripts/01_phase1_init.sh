#!/bin/bash

# ============================================
# Project A Phase 1: CTI Platform Foundation Setup
# ============================================
# This script deploys OpenCTI, MISP, and supporting infrastructure
# Takes ~15 minutes to complete

set -e

echo "=========================================="
echo "CTI Platform - Phase 1 Foundation Setup"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Step 1: Verify Docker & Docker Compose
echo -e "${BLUE}[*] Checking Docker installation...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}[!] Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}[!] Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

DOCKER_VERSION=$(docker --version)
COMPOSE_VERSION=$(docker-compose --version)
echo -e "${GREEN}[+] Docker found: $DOCKER_VERSION${NC}"
echo -e "${GREEN}[+] Docker Compose found: $COMPOSE_VERSION${NC}"
echo ""

# Step 2: Create .env file from template
echo -e "${BLUE}[*] Setting up environment variables...${NC}"
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}[+] Created .env file from template${NC}"
    echo -e "${YELLOW}[!] WARNING: Update .env with secure passwords before production use${NC}"
else
    echo -e "${YELLOW}[!] .env file already exists, skipping creation${NC}"
fi
echo ""

# Step 3: Create required directories and permissions
echo -e "${BLUE}[*] Creating data directories...${NC}"
mkdir -p data/{opencti,redis,elasticsearch,minio,rabbitmq,misp,postgres}
chmod -R 755 data/
echo -e "${GREEN}[+] Data directories created${NC}"
echo ""

# Step 4: Pull Docker images
echo -e "${BLUE}[*] Pulling Docker images (this may take a few minutes)...${NC}"
docker-compose -f docker/docker-compose.yml pull
echo -e "${GREEN}[+] Images pulled successfully${NC}"
echo ""

# Step 5: Start services
echo -e "${BLUE}[*] Starting containers...${NC}"
docker-compose -f docker/docker-compose.yml up -d
echo -e "${GREEN}[+] Containers started${NC}"
echo ""

# Step 6: Wait for services to be ready
echo -e "${BLUE}[*] Waiting for services to be healthy (this takes ~2-3 minutes)...${NC}"
echo -e "${YELLOW}    Initializing Redis...${NC}"
sleep 10

echo -e "${YELLOW}    Initializing Elasticsearch...${NC}"
for i in {1..30}; do
    if docker exec cti-postgres pg_isready -U cti_user &> /dev/null; then
        echo -e "${GREEN}[+] PostgreSQL ready${NC}"
        break
    fi
    echo -n "."
    sleep 2
done
echo ""

echo -e "${YELLOW}    Initializing OpenCTI platform...${NC}"
for i in {1..60}; do
    if curl -s http://localhost:8080/graphql &> /dev/null; then
        echo -e "${GREEN}[+] OpenCTI ready at http://localhost:8080${NC}"
        break
    fi
    echo -n "."
    sleep 2
done
echo ""

echo -e "${YELLOW}    Initializing MISP platform...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:8081 &> /dev/null; then
        echo -e "${GREEN}[+] MISP ready at http://localhost:8081${NC}"
        break
    fi
    echo -n "."
    sleep 2
done
echo ""

# Step 7: Display status
echo -e "${BLUE}[*] Checking service status...${NC}"
docker-compose -f docker/docker-compose.yml ps
echo ""

# Step 8: Display access information
echo -e "${GREEN}=========================================="
echo "CTI Platform - Phase 1 Complete!"
echo "==========================================${NC}"
echo ""
echo -e "${BLUE}ACCESS INFORMATION:${NC}"
echo -e "  OpenCTI:   ${GREEN}http://localhost:8080${NC}"
echo -e "  OpenCTI Email: admin@opencti.local"
echo -e "  MISP:      ${GREEN}http://localhost:8081${NC}"
echo -e "  MISP Email: admin@misp.local"
echo -e "  MinIO S3:  ${GREEN}http://localhost:9001${NC}"
echo -e "  PostgreSQL: ${GREEN}localhost:5432${NC}"
echo -e "  Redis:     ${GREEN}localhost:6379${NC}"
echo ""
echo -e "${YELLOW}NEXT STEPS:${NC}"
echo "  1. Check .env file and update passwords"
echo "  2. Log in to OpenCTI: http://localhost:8080"
echo "  3. Configure OpenCTI API token in config/cti_config.py"
echo "  4. Proceed to Phase 2: OSINT Collection Engine"
echo ""
echo -e "${BLUE}To view logs:${NC}"
echo "  docker-compose -f docker/docker-compose.yml logs -f opencti"
echo ""
echo -e "${BLUE}To stop services:${NC}"
echo "  docker-compose -f docker/docker-compose.yml down"
echo ""
