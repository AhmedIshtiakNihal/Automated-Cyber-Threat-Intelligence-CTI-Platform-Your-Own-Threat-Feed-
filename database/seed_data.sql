-- Project A: CTI Platform Seed Data
-- Initial threat actors and APT group data

INSERT INTO sources (name, reliability_score, is_active) VALUES
('AlienVault OTX', 0.95, true),
('AbuseIPDB', 0.90, true),
('Phishtank', 0.85, true),
('CISA KEV', 0.98, true),
('Shodan', 0.80, true),
('URLhaus', 0.88, true),
('Feodo Tracker', 0.92, true),
('Threat Fox', 0.85, true),
('VirusTotal', 0.99, true),
('IPInfo.io', 0.90, true);

-- Known threat actors/APT groups
INSERT INTO threat_actors (name, aliases, country_origin, first_seen, description, ttps, known_malware) VALUES
('Lazarus Group', ARRAY['APT38', 'Hidden Cobra', 'ZINC', 'Guardians of Peace'], 'North Korea', '2009-01-01', 'Highly sophisticated North Korean threat actor known for financial thefts and destructive attacks', 
 ARRAY['T1566.002', 'T1203', 'T1566.001', 'T1583.001'],
 ARRAY['WannaCry', 'MATA', 'Destover']),

('APT28', ARRAY['Fancy Bear', 'Sofacy', 'Pawn Storm', 'Sednit'], 'Russia', '2007-01-01', 'Russian military intelligence agency (GRU) attribution with focus on espionage',
 ARRAY['T1566.002', 'T1598.003', 'T1105', 'T1071.001'],
 ARRAY['Sofacy', 'X-Agent', 'Carberp']),

('APT29', ARRAY['Cozy Bear', 'The Dukes', 'Midnight Blizzard'], 'Russia', '2008-01-01', 'Russian foreign intelligence service (SVR) with advanced campaign capabilities',
 ARRAY['T1566.001', 'T1566.002', 'T1566.004', 'T1566.003'],
 ARRAY['Dukes', 'X-Tunnel', 'CloudDuke']),

('APT1', ARRAY['Comment Crew', 'PLA Unit 61398'], 'China', '2004-01-01', 'Chinese military unit specialized in intellectual property theft',
 ARRAY['T1566.002', 'T1566.001', 'T1200', 'T1566.003'],
 ARRAY['Poison Ivy', 'Remote Access Trojan']),

('Carbanak', ARRAY['Anunak', 'FIN7'], 'Russia', '2013-01-01', 'Financially motivated group targeting banking and hospitality sectors',
 ARRAY['T1566.002', 'T1566.001', 'T1598.003', 'T1583.006'],
 ARRAY['Carbanak', 'Fin7 Backdoor']),

('Emotet', ARRAY['Heodo', 'OMG', 'Geodo'], 'Unknown', '2014-01-01', 'Modular banking trojan used as loader for other malware',
 ARRAY['T1566.001', 'T1566.002', 'T1566.003', 'T1598.003'],
 ARRAY['Emotet', 'TrickBot', 'Ransomware']),

('Fin7', ARRAY['Carbon Spider', 'Minotaur'], 'Unknown', '2013-01-01', 'Financially motivated group focusing on retail and hospitality',
 ARRAY['T1566.001', 'T1600.002', 'T1583.006', 'T1583.004'],
 ARRAY['CARBANAK', 'Spinner', 'BACKOFF']),

('Maze', ARRAY['Maze ransomware', 'ChaCha'], 'Unknown', '2019-01-01', 'Ransomware-as-a-service group with data exfiltration operations',
 ARRAY['T1486', 'T1567', 'T1570', 'T1021.004'],
 ARRAY['Maze', 'Egregor']),

('REvil', ARRAY['Sodinokibi', 'GOLD SOUTHFIELD'], 'Russia', '2019-01-01', 'Ransomware-as-a-service operator with high-value targets',
 ARRAY['T1486', 'T1567', 'T1021.001', 'T1105'],
 ARRAY['REvil', 'Sodinokibi']),

('FIN12', ARRAY['Wizard Spider', 'UNC1878'], 'Unknown', '2018-01-01', 'Financially motivated group targeting healthcare sector',
 ARRAY['T1486', 'T1566.001', 'T1566.002', 'T1021.004'],
 ARRAY['Ryuk', 'TrickBot', 'Cobalt Strike']),

('Ryuk', ARRAY['UNC1878'], 'Unknown', '2018-08-15', 'Ransomware primarily distributed by TrickBot operators',
 ARRAY['T1486', 'T1490', 'T1561.001', 'T1529'],
 ARRAY['Ryuk', 'TrickBot']),

('Wannacry', ARRAY['WannaCry', 'WannaCrypt'], 'North Korea', '2017-05-12', 'Global ransomware outbreak attributed to Lazarus Group',
 ARRAY['T1486', 'T1570', 'T1562.001', 'T1499'],
 ARRAY['WannaCry', 'EternalBlue']),

('NotPetya', ARRAY['Petya', 'Nyetya'], 'Russia', '2017-06-27', 'Destructive malware attributed to Russian military intelligence',
 ARRAY['T1486', 'T1490', 'T1561.001', 'T1529'],
 ARRAY['NotPetya', 'Petya']),

('Trickbot', ARRAY['TrickBot', 'Group1061'], 'Unknown', '2016-09-01', 'Banking malware with advanced modular capabilities',
 ARRAY['T1566.001', 'T1566.002', 'T1598.003', 'T1583.006'],
 ARRAY['TrickBot', 'Emotet', 'Ryuk']),

('Mirai', ARRAY['Mirai IoT'], 'Unknown', '2016-08-28', 'Famous IoT botnet source code released publicly',
 ARRAY['T1595.002', 'T1018', 'T1021.001', 'T1140'],
 ARRAY['Mirai', 'Botnet']),

('DarkSide', ARRAY['[REDACTED]'], 'Russia', '2020-08-01', 'Ransomware-as-a-service affecting critical infrastructure',
 ARRAY['T1486', 'T1567', 'T1021.001', 'T1055'],
 ARRAY['DarkSide', 'BlackMatter']),

('Wizard Spider', ARRAY['FIN12', 'UNC1878'], 'Unknown', '2015-01-01', 'Advanced cyber threat group focused on financial crime',
 ARRAY['T1566.001', 'T1566.002', 'T1021.002', 'T1021.004'],
 ARRAY['TrickBot', 'Emotet', 'Ryuk']),

('Scattered Spider', ARRAY['UNC3944', 'Starfraud'], 'Unknown', '2023-01-01', 'Emerging threat group using social engineering, stolen credentials',
 ARRAY['T1621', 'T1566.002', 'T1598.004', 'T1110.004'],
 ARRAY['Scattered Spider']),

('Lockbit', ARRAY['LockBit 2.0', 'LockBit 3.0'], 'Russia', '2019-09-01', 'Ransomware-as-a-service leader with rapid development cycle',
 ARRAY['T1486', 'T1567.001', 'T1021.001', 'T1021.002'],
 ARRAY['LockBit', 'LockBit 2.0', 'LockBit 3.0']),

('ClockWork Orange', ARRAY['Transparent Tribe', 'APT36'], 'Pakistan', '2013-01-01', 'Espionage-focused APT targeting South Asian entities',
 ARRAY['T1566.001', 'T1566.002', 'T1587.001', 'T1583.001'],
 ARRAY['PoetRAT', 'Crimson TAR', 'ObliqueRAT']),

('Kimsuky', ARRAY['APT43', 'Velvet Chollima'], 'North Korea', '2013-01-01', 'North Korean intelligence agency NADA threat actor',
 ARRAY['T1566.001', 'T1566.002', 'T1598.003', 'T1583.001'],
 ARRAY['Kimsuky', 'BabyShark', 'CustomShellcode']);

-- Create a default API key for testing
-- API key: "cti_api_key_2026" → SHA-256 hash stored below
INSERT INTO api_keys (key_hash, name, is_active, rate_limit) VALUES
('65d9d0961cd1880a2f85541f03dddd1f76c1a9412e7674159879445b32da8237', 'Development Testing Key', true, 1000);
