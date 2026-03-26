#!/usr/bin/env python3
"""
OpenCTI Client Wrapper
Project A - Phase 1 Foundation

High-level interface to OpenCTI GraphQL API
Handles authentication, data ingestion, and queries
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from config.cti_config import get_config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OpenCTIClient:
    """
    Client for OpenCTI GraphQL API
    Handles authentication, queries, mutations, and data management
    """
    
    def __init__(self):
        """Initialize OpenCTI client with configuration"""
        self.config = get_config().opencti
        self.base_url = self.config.base_url
        self.graphql_url = self.config.graphql_endpoint
        self.api_token = self.config.api_token
        self.session = requests.Session()
        self.session.headers.update(self.config.api_headers)
        self._test_connection()
    
    def _test_connection(self) -> bool:
        """Test connection to OpenCTI"""
        try:
            query = """
            query {
              me {
                id
                name
              }
            }
            """
            response = self._graphql_query(query)
            if response:
                logger.info(f"✓ Connected to OpenCTI as {response.get('me', {}).get('name', 'Unknown')}")
                return True
        except Exception as e:
            logger.error(f"✗ Failed to connect to OpenCTI: {e}")
            return False
    
    def _graphql_query(self, query: str, variables: Optional[Dict] = None) -> Optional[Dict]:
        """
        Execute GraphQL query against OpenCTI
        
        Args:
            query: GraphQL query string
            variables: Query variables dictionary
            
        Returns:
            Query result or None if failed
        """
        try:
            payload = {
                'query': query,
                'variables': variables or {}
            }
            
            response = self.session.post(
                self.graphql_url,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                logger.error(f"GraphQL error: {response.status_code} - {response.text}")
                return None
            
            result = response.json()
            
            if 'errors' in result:
                logger.error(f"GraphQL errors: {result['errors']}")
                return None
            
            return result.get('data', {})
        
        except Exception as e:
            logger.error(f"GraphQL query failed: {e}")
            return None
    
    def create_malware(self, name: str, description: str = "", aliases: List[str] = None) -> Optional[str]:
        """
        Create malware entity in OpenCTI
        
        Args:
            name: Malware name
            description: Malware description
            aliases: List of aliases
            
        Returns:
            Malware ID or None
        """
        mutation = """
        mutation CreateMalware($input: MalwareAddInput!) {
          malwareAdd(input: $input) {
            id
            standard_id
            name
          }
        }
        """
        
        variables = {
            'input': {
                'name': name,
                'description': description,
                'aliases': aliases or [],
                'killChainPhases': []
            }
        }
        
        result = self._graphql_query(mutation, variables)
        if result:
            malware_id = result.get('malwareAdd', {}).get('id')
            logger.info(f"Created malware: {name} ({malware_id})")
            return malware_id
        return None
    
    def create_attack_pattern(self, name: str, description: str = "") -> Optional[str]:
        """
        Create MITRE ATT&CK technique in OpenCTI
        
        Args:
            name: Attack pattern name
            description: Description
            
        Returns:
            Attack pattern ID or None
        """
        mutation = """
        mutation CreateAttackPattern($input: AttackPatternAddInput!) {
          attackPatternAdd(input: $input) {
            id
            standard_id
            name
          }
        }
        """
        
        variables = {
            'input': {
                'name': name,
                'description': description
            }
        }
        
        result = self._graphql_query(mutation, variables)
        if result:
            pattern_id = result.get('attackPatternAdd', {}).get('id')
            logger.info(f"Created attack pattern: {name} ({pattern_id})")
            return pattern_id
        return None
    
    def create_indicator(self, pattern: str, pattern_type: str, description: str = "") -> Optional[str]:
        """
        Create IOC indicator in OpenCTI
        
        Args:
            pattern: STIX pattern (e.g., "[file:hashes.MD5 = '...']")
            pattern_type: Type (ipv4-addr, ipv6-addr, domain-name, etc)
            description: Description
            
        Returns:
            Indicator ID or None
        """
        mutation = """
        mutation CreateIndicator($input: IndicatorAddInput!) {
          indicatorAdd(input: $input) {
            id
            standard_id
            pattern
          }
        }
        """
        
        variables = {
            'input': {
                'pattern': pattern,
                'pattern_type': pattern_type,
                'description': description,
                'validFrom': datetime.utcnow().isoformat() + 'Z',
                'validUntil': None
            }
        }
        
        result = self._graphql_query(mutation, variables)
        if result:
            indicator_id = result.get('indicatorAdd', {}).get('id')
            logger.info(f"Created indicator: {pattern} ({indicator_id})")
            return indicator_id
        return None
    
    def create_threat_actor(self, name: str, description: str = "", aliases: List[str] = None) -> Optional[str]:
        """
        Create threat actor (APT group) in OpenCTI
        
        Args:
            name: Threat actor name
            description: Description
            aliases: List of aliases
            
        Returns:
            Threat actor ID or None
        """
        mutation = """
        mutation CreateThreatActor($input: ThreatActorAddInput!) {
          threatActorAdd(input: $input) {
            id
            standard_id
            name
          }
        }
        """
        
        variables = {
            'input': {
                'name': name,
                'description': description,
                'aliases': aliases or [],
                'sophistication': 'expert',
                'resourceLevel': 'government'
            }
        }
        
        result = self._graphql_query(mutation, variables)
        if result:
            actor_id = result.get('threatActorAdd', {}).get('id')
            logger.info(f"Created threat actor: {name} ({actor_id})")
            return actor_id
        return None
    
    def create_relationship(self, from_id: str, to_id: str, rel_type: str) -> Optional[str]:
        """
        Create relationship between objects
        
        Args:
            from_id: Source object ID
            to_id: Target object ID
            rel_type: Relationship type (uses, exploits, targets, etc)
            
        Returns:
            Relationship ID or None
        """
        mutation = """
        mutation CreateRelationship($input: RelationshipAddInput!) {
          relationshipAdd(input: $input) {
            id
            standard_id
            relationship_type
          }
        }
        """
        
        variables = {
            'input': {
                'fromId': from_id,
                'toId': to_id,
                'relationship_type': rel_type,
                'startTime': datetime.utcnow().isoformat() + 'Z',
                'stopTime': None
            }
        }
        
        result = self._graphql_query(mutation, variables)
        if result:
            rel_id = result.get('relationshipAdd', {}).get('id')
            logger.info(f"Created relationship: {rel_type} ({rel_id})")
            return rel_id
        return None
    
    def search_objects(self, query_str: str, limit: int = 10) -> List[Dict]:
        """
        Search for objects by name
        
        Args:
            query_str: Search query
            limit: Maximum results
            
        Returns:
            List of matching objects
        """
        query = """
        query Search($search: String, $first: Int) {
          search(search: $search, first: $first) {
            edges {
              node {
                id
                standard_id
                ... on Malware {
                  name
                  aliases
                }
                ... on ThreatActor {
                  name
                  aliases
                }
                ... on Indicator {
                  pattern
                  pattern_type
                }
              }
            }
          }
        }
        """
        
        variables = {
            'search': query_str,
            'first': limit
        }
        
        result = self._graphql_query(query, variables)
        if result:
            return [edge['node'] for edge in result.get('search', {}).get('edges', [])]
        return []
    
    def get_statistics(self) -> Optional[Dict]:
        """
        Get platform statistics
        
        Returns:
            Statistics dictionary
        """
        query = """
        query {
          settings {
            id
            namespaces
          }
          malwares(first: 0) {
            totalCount
          }
          threatActors(first: 0) {
            totalCount
          }
          indicators(first: 0) {
            totalCount
          }
        }
        """
        
        result = self._graphql_query(query)
        if result:
            stats = {
                'malwares': result.get('malwares', {}).get('totalCount', 0),
                'threatActors': result.get('threatActors', {}).get('totalCount', 0),
                'indicators': result.get('indicators', {}).get('totalCount', 0),
                'namespaces': len(result.get('settings', {}).get('namespaces', []))
            }
            return stats
        return None


def main():
    """Test OpenCTI client"""
    try:
        client = OpenCTIClient()
        
        # Get statistics
        stats = client.get_statistics()
        if stats:
            print("\nOpenCTI Statistics:")
            print(f"  Malwares: {stats['malwares']}")
            print(f"  Threat Actors: {stats['threatActors']}")
            print(f"  Indicators: {stats['indicators']}")
        
        print("\n✓ OpenCTI client initialized successfully")
        
    except Exception as e:
        logger.error(f"Error: {e}")
        exit(1)


if __name__ == '__main__':
    main()
