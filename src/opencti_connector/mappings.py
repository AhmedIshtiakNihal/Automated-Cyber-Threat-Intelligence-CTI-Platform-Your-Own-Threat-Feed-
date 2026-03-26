"""IOC type to STIX pattern mappings."""

IOC_TO_PATTERN = {
    "domain": "[domain-name:value = '{value}']",
    "ip": "[ipv4-addr:value = '{value}']",
    "ipv4": "[ipv4-addr:value = '{value}']",
    "ipv6": "[ipv6-addr:value = '{value}']",
    "url": "[url:value = '{value}']",
    "md5": "[file:hashes.MD5 = '{value}']",
    "sha256": "[file:hashes.SHA-256 = '{value}']",
    "sha1": "[file:hashes.SHA-1 = '{value}']",
    "cve": "[vulnerability:name = '{value}']",
}
