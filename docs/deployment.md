# Deployment Notes

## Docker (API mode)
Build image:
```bash
docker build -t node-hierarchy-prototype .
```

Run API service:
```bash
docker run --rm -p 8000:8000 node-hierarchy-prototype
```

Health check:
```bash
curl -s http://localhost:8000/health
```

Analyze request:
```bash
curl -s http://localhost:8000/analyze \
  -H "content-type: application/json" \
  -d '{"title":"Demo","text":"Glycolysis causes ATP production."}'
```

## Local API
```bash
pip install -e .[api]
node-hierarchy-api
```
