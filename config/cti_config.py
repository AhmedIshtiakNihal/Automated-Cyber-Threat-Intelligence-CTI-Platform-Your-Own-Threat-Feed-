#!/usr/bin/env python3
"""
CTI Platform Configuration Module
Project A - Phase 1 Foundation

Manages connections to OpenCTI, MISP, and supporting services
"""

import os
from dataclasses import dataclass
from typing import Optional
import json

@dataclass
class DatabaseConfig:
    """PostgreSQL Configuration for CTI enrichment data"""
    host: str = os.getenv('POSTGRES_HOST', 'localhost')
    port: int = int(os.getenv('POSTGRES_PORT', 5432))
    user: str = os.getenv('POSTGRES_USER', 'postgres')
    password: str = os.getenv('POSTGRES_PASSWORD', 'postgres')
    database: str = os.getenv('POSTGRES_DB', 'cti_db')
    
    def get_connection_string(self) -> str:
        """Get PostgreSQL connection string"""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class OpenCTIConfig:
    """OpenCTI Platform Configuration"""
    base_url: str = os.getenv('OPENCTI_BASE_URL', 'http://localhost:4000')
    api_token: str = os.getenv('OPENCTI_ADMIN_TOKEN', 'MyAdminToken')
    admin_email: str = os.getenv('OPENCTI_ADMIN_EMAIL', 'admin@opencti.io')
    admin_password: str = os.getenv('OPENCTI_ADMIN_PASSWORD', 'admin')
    log_level: str = os.getenv('OPENCTI_LOG_LEVEL', 'info')
    
    @property
    def graphql_endpoint(self) -> str:
        """Get GraphQL endpoint URL"""
        return f"{self.base_url}/graphql"
    
    @property
    def api_headers(self) -> dict:
        """Get standard API headers for authentication"""
        return {
            'Authorization': f'Bearer {self.api_token}',
            'Content-Type': 'application/json'
        }


@dataclass
class MISPConfig:
    """MISP Platform Configuration"""
    base_url: str = os.getenv('MISP_URL', 'http://localhost')
    api_key: str = os.getenv('MISP_API_KEY', '')
    admin_email: str = os.getenv('MISP_ADMIN_EMAIL', 'admin@misp.local')
    admin_password: str = os.getenv('MISP_ADMIN_PASSWORD', 'admin')
    verify_ssl: bool = os.getenv('MISP_SSL_VERIFY', 'false').lower() == 'true'
    
    @property
    def api_headers(self) -> dict:
        """Get standard API headers for MISP authentication"""
        return {
            'Authorization': self.api_key,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }


@dataclass
class RedisConfig:
    """Redis Caching Configuration"""
    host: str = os.getenv('REDIS_HOST', 'localhost')
    port: int = int(os.getenv('REDIS_PORT', 6379))
    db: int = 0
    password: Optional[str] = os.getenv('REDIS_PASSWORD', None)
    
    def get_connection_string(self) -> str:
        """Get Redis connection string"""
        if self.password:
            return f"redis://:{self.password}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"


@dataclass
class ElasticsearchConfig:
    """Elasticsearch Configuration"""
    hosts: list = None
    verify_certs: bool = False
    
    def __post_init__(self):
        if self.hosts is None:
            self.hosts = [os.getenv('ELASTICSEARCH_URL', 'http://localhost:9200')]


@dataclass
class OSINTSourceConfig:
    """OSINT Data Source Configuration"""
    # AlienVault OTX
    ALIENVAULT_OTX_API_KEY: str = os.getenv('ALIENVAULT_OTX_API_KEY', '')
    ALIENVAULT_OTX_URL: str = 'https://otx.alienvault.com/api/v1'
    
    # AbuseIPDB
    ABUSEIPDB_API_KEY: str = os.getenv('ABUSEIPDB_API_KEY', '')
    ABUSEIPDB_URL: str = 'https://api.abuseipdb.com/api/v2'
    
    # Shodan
    SHODAN_API_KEY: str = os.getenv('SHODAN_API_KEY', '')
    SHODAN_URL: str = 'https://api.shodan.io'
    
    # URLhaus
    URLHAUS_URL: str = 'https://urlhaus-api.abuse.ch/v1'
    
    # Phishtank
    PHISHTANK_API_KEY: str = os.getenv('PHISHTANK_API_KEY', '')
    PHISHTANK_URL: str = 'https://api.phishtank.com/api/public'
    
    # CISA Known Exploited Vulnerabilities
    CISA_KEV_URL: str = 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'
    
    # abuse.ch Bazaar (malware)
    ABUSE_CH_BAZAAR_URL: str = 'https://urlhaus-api.abuse.ch/v1/urls/recent/'
    
    # Feodo Tracker
    FEODO_TRACKER_URL: str = 'https://feodotracker.abuse.ch/downloads'
    
    # ThreatFox
    THREATFOX_URL: str = 'https://threatfox-api.abuse.ch/api/v1/'
    
    # VirusTotal
    VIRUSTOTAL_API_KEY: str = os.getenv('VIRUSTOTAL_API_KEY', '')
    VIRUSTOTAL_URL: str = 'https://www.virustotal.com/api/v3'
    
    # IPinfo.io
    IPINFO_API_KEY: str = os.getenv('IPINFO_API_KEY', '')
    IPINFO_URL: str = 'https://ipinfo.io'
    
    # MaxMind GeoIP2 (optional)
    MAXMIND_ACCOUNT_ID: str = os.getenv('MAXMIND_ACCOUNT_ID', '')
    MAXMIND_LICENSE_KEY: str = os.getenv('MAXMIND_LICENSE_KEY', '')
    
    # Passive DNS
    PASSIVE_DNS_URL: str = 'https://api.passivedns.mnemonic.no'
    PASSIVE_DNS_API_KEY: str = os.getenv('PASSIVE_DNS_API_KEY', '')


@dataclass
class CollectorConfig:
    """OSINT Collector Configuration"""
    # Collection intervals (in minutes)
    INTERVAL_ALIENVAULT: int = 60
    INTERVAL_ABUSEIPDB: int = 120
    INTERVAL_SHODAN: int = 240
    INTERVAL_URLHAUS: int = 60
    INTERVAL_PHISHTANK: int = 120
    INTERVAL_CISA_KEV: int = 240
    INTERVAL_ABUSE_CH: int = 60
    INTERVAL_FEODO: int = 120
    INTERVAL_THREATFOX: int = 120
    
    # Batch processing
    BATCH_SIZE: int = 100
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 5  # seconds
    TIMEOUT: int = 30  # seconds
    
    # Storage
    ENABLE_CACHING: bool = True
    CACHE_TTL: int = 3600  # 1 hour
    
    # Logging
    LOG_LEVEL: str = 'INFO'
    LOG_FILE: str = '/var/log/cti_collectors.log'


@dataclass
class EnrichmentConfig:
    """IOC Enrichment Configuration"""
    # Enrichment modules to enable
    ENABLE_VIRUSTOTAL: bool = True
    ENABLE_IPINFO: bool = True
    ENABLE_PASSIVE_DNS: bool = True
    ENABLE_JA3_FINGERPRINT: bool = True
    ENABLE_CVE_LOOKUP: bool = True
    ENABLE_GEOLOCATION: bool = True
    ENABLE_WHOIS_LOOKUP: bool = True
    
    # Enrichment thresholds
    VIRUSTOTAL_DETECTION_THRESHOLD: int = 3  # Flag if detected by >3 vendors
    ABUSE_SCORE_THRESHOLD: int = 50  # AbuseIPDB threshold
    
    # Caching
    ENRICHMENT_CACHE_TTL: int = 604800  # 7 days


class CTIPlatformConfig:
    """Main CTI Platform Configuration Manager"""
    
    def __init__(self):
        """Initialize all configuration modules"""
        self.database = DatabaseConfig()
        self.opencti = OpenCTIConfig()
        self.misp = MISPConfig()
        self.redis = RedisConfig()
        self.elasticsearch = ElasticsearchConfig()
        self.osint_sources = OSINTSourceConfig()
        self.collector = CollectorConfig()
        self.enrichment = EnrichmentConfig()
    
    def to_dict(self) -> dict:
        """Convert configuration to dictionary"""
        return {
            'database': self.database.__dict__,
            'opencti': self.opencti.__dict__,
            'misp': self.misp.__dict__,
            'redis': self.redis.__dict__,
            'elasticsearch': self.elasticsearch.__dict__,
            'osint_sources': self.osint_sources.__dict__,
            'collector': self.collector.__dict__,
            'enrichment': self.enrichment.__dict__,
        }
    
    def to_json(self) -> str:
        """Convert configuration to JSON string"""
        return json.dumps(self.to_dict(), indent=2, default=str)
    
    def validate(self) -> bool:
        """Validate critical configuration values"""
        errors = []
        
        # Check OpenCTI
        if not self.opencti.api_token:
            errors.append("OpenCTI API token is not set")
        
        # Check database
        if not self.database.user or not self.database.password:
            errors.append("Database credentials are not set")
        
        if errors:
            print("Configuration Errors:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        return True
    
    def print_config(self) -> None:
        """Print configuration summary (safe version - no passwords)"""
        print("\n" + "="*50)
        print("CTI Platform Configuration Summary")
        print("="*50)
        print(f"\nOpenCTI:")
        print(f"  URL: {self.opencti.base_url}")
        print(f"  Email: {self.opencti.admin_email}")
        print(f"\nMISP:")
        print(f"  URL: {self.misp.base_url}")
        print(f"  Email: {self.misp.admin_email}")
        print(f"\nDatabase:")
        print(f"  Host: {self.database.host}:{self.database.port}")
        print(f"  Database: {self.database.database}")
        print(f"\nRedis:")
        print(f"  URL: {self.redis.get_connection_string()}")
        print(f"\nOSINT Sources Configured:")
        sources = [k for k, v in self.osint_sources.__dict__.items() if 'URL' in k]
        for source in sources:
            print(f"  - {source}")
        print("\n" + "="*50)


# Global config instance
_config = None

def get_config() -> CTIPlatformConfig:
    """Get or create global configuration instance"""
    global _config
    if _config is None:
        _config = CTIPlatformConfig()
    return _config


if __name__ == '__main__':
    # Test configuration
    config = get_config()
    if config.validate():
        config.print_config()
        print("\n✓ Configuration validation successful")
    else:
        print("\n✗ Configuration validation failed")
        exit(1)
