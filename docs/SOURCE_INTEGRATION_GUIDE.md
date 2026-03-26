# Source Integration Guide

## Add a New Collector
1. Create a file under `src/collection_service/collectors/`.
2. Inherit from `BaseCollector`.
3. Implement `fetch()` and `parse()`.
4. Normalize IOCs with `normalize_ioc()`.
5. Register in `src/collection_service/collectors/__init__.py`.

## Example
```python
class MyCollector(BaseCollector):
    source_name = "My Source"

    def fetch(self):
        ...

    def parse(self, raw_data):
        return [self.normalize_ioc("example.com", "domain")]
```
