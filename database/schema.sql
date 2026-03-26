-- Project A: CTI Platform PostgreSQL Schema
-- DDL for all core tables

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ==================== SOURCES TABLE ====================
CREATE TABLE sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    feed_url VARCHAR(500),
    api_key VARCHAR(255),
    reliability_score FLOAT DEFAULT 0.5,
    last_fetched TIMESTAMP,
    total_iocs_provided INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_sources_active ON sources(is_active);
CREATE INDEX idx_sources_reliability ON sources(reliability_score);

-- ==================== IOCS (INDICATORS OF COMPROMISE) TABLE ====================
CREATE TABLE iocs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ioc_value VARCHAR(1024) NOT NULL,
    ioc_type VARCHAR(50) NOT NULL,
    ioc_hash CHAR(64) NOT NULL,
    source_id UUID REFERENCES sources(id),
    first_seen TIMESTAMP DEFAULT NOW(),
    last_seen TIMESTAMP DEFAULT NOW(),
    occurrences_count INT DEFAULT 1,
    threat_score FLOAT DEFAULT 0.0,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(ioc_value, ioc_type),
    UNIQUE(ioc_hash)
);

CREATE INDEX idx_iocs_type ON iocs(ioc_type);
CREATE INDEX idx_iocs_threat_score ON iocs(threat_score DESC);
CREATE INDEX idx_iocs_status ON iocs(status);
CREATE INDEX idx_iocs_value ON iocs(ioc_value);
CREATE INDEX idx_iocs_hash ON iocs(ioc_hash);
CREATE INDEX idx_iocs_last_seen ON iocs(last_seen DESC);

-- ==================== ENRICHMENTS TABLE ====================
CREATE TABLE enrichments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ioc_id UUID NOT NULL REFERENCES iocs(id) ON DELETE CASCADE,
    enricher_name VARCHAR(100),
    data JSONB NOT NULL,
    confidence FLOAT DEFAULT 0.5,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(ioc_id, enricher_name)
);

CREATE INDEX idx_enrichments_ioc ON enrichments(ioc_id);
CREATE INDEX idx_enrichments_enricher ON enrichments(enricher_name);

-- ==================== THREAT ACTORS TABLE ====================
CREATE TABLE threat_actors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) UNIQUE NOT NULL,
    aliases TEXT[],
    country_origin VARCHAR(100),
    first_seen DATE,
    description TEXT,
    ttps TEXT[],
    known_malware TEXT[],
    known_infrastructure TEXT[],
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_threat_actors_name ON threat_actors(name);

-- ==================== IOC-THREAT ACTOR LINKS ====================
CREATE TABLE ioc_threat_actor_links (
    ioc_id UUID REFERENCES iocs(id) ON DELETE CASCADE,
    actor_id UUID REFERENCES threat_actors(id) ON DELETE CASCADE,
    confidence FLOAT DEFAULT 0.5,
    source VARCHAR(255),
    PRIMARY KEY (ioc_id, actor_id),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_ioc_actor_actor ON ioc_threat_actor_links(actor_id);

-- ==================== API KEYS TABLE ====================
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    rate_limit INT DEFAULT 100,
    created_at TIMESTAMP DEFAULT NOW(),
    last_used TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE INDEX idx_api_keys_active ON api_keys(is_active);

-- ==================== COLLECTION LOG ====================
CREATE TABLE collection_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID REFERENCES sources(id),
    status VARCHAR(20),
    iocs_collected INT DEFAULT 0,
    iocs_new INT DEFAULT 0,
    iocs_updated INT DEFAULT 0,
    error_message TEXT,
    duration_seconds FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_collection_logs_source ON collection_logs(source_id);
CREATE INDEX idx_collection_logs_created ON collection_logs(created_at DESC);

-- ==================== ENRICHMENT LOG ====================
CREATE TABLE enrichment_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    enricher_name VARCHAR(100),
    status VARCHAR(20),
    iocs_processed INT DEFAULT 0,
    iocs_enriched INT DEFAULT 0,
    error_message TEXT,
    duration_seconds FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_enrichment_logs_enricher ON enrichment_logs(enricher_name);
CREATE INDEX idx_enrichment_logs_created ON enrichment_logs(created_at DESC);

-- ==================== VIEWS FOR ANALYTICS ====================

-- IOC count by type
CREATE VIEW ioc_stats AS
SELECT 
    ioc_type,
    COUNT(*) as total_count,
    COUNT(DISTINCT ioc_value) as unique_count,
    AVG(threat_score) as avg_threat_score,
    MAX(threat_score) as max_threat_score,
    MAX(last_seen) as last_updated
FROM iocs
WHERE status = 'active'
GROUP BY ioc_type;

-- Threat actor IOC count
CREATE VIEW actor_stats AS
SELECT 
    ta.id,
    ta.name,
    COUNT(DISTINCT ital.ioc_id) as associated_iocs,
    AVG(i.threat_score) as avg_threat_score
FROM threat_actors ta
LEFT JOIN ioc_threat_actor_links ital ON ta.id = ital.actor_id
LEFT JOIN iocs i ON ital.ioc_id = i.id
GROUP BY ta.id, ta.name;

-- ==================== SAMPLE DATA COMMENTS ====================
-- Initial seed data will be loaded from seed_data.sql
-- This includes 20+ known threat actors and APT groups
